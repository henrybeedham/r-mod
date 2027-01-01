"""The card program on a Mac, with a pretend Mac and card (no Canon code, no card)."""
import io
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pretend_mac
import cardprep_images as images
import mod_card
import mod_card_write as boot
from cardprep import devices, layout

IMAGE = b"a mod" * 1000


class MacCard(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home, self.folder = Path(tmp.name) / "home", str(Path(tmp.name) / "EOS_DIGITAL")
        (Path(self.folder) / "DCIM").mkdir(parents=True)
        self.insert(images.fat32_card())

    def insert(self, card):
        self.state = types.SimpleNamespace(**dict(zip(("mbr", "area", "size"), card)))
        self.clean = self.state.area
        self.cards = pretend_mac.cards(self.state, self.folder)
        self.ops = self.cards.ops

    def refused(self, text, fn, *args):
        with self.assertRaisesRegex(SystemExit, text):
            fn(*args)

    def install(self):
        return self.cards.install(self.folder, IMAGE, self.home, True)

    def mod(self):
        path = Path(self.folder) / "AUTOEXEC.BIN"
        return path.read_bytes() if path.exists() else None

    def test_new_card_and_update(self):
        for card in (images.fat32_card(), images.exfat_card()):
            self.insert(card)
            backup = self.install()
            self.assertEqual(((backup / "mbr.bin").read_bytes(), (backup / "boot-area.bin").read_bytes()), card[:2])
            self.assertTrue(layout.inspect(self.state.mbr, self.state.area, disk_bytes=self.state.size).markers_present)
            self.assertEqual((self.mod(), self.ops.mounted, self.ops.log.count("password")), (IMAGE, True, 2))
            done, self.ops.log = self.state.area, []
            self.assertIsNone(self.install())  # an update: one password window, nothing written to the boot area
            self.assertEqual((self.mod(), self.state.area, self.ops.log.count("password")), (IMAGE, done, 1))
            (Path(self.folder) / "AUTOEXEC.BIN").unlink()

    def test_script_marker_only_on_a_small_card(self):
        self.cards.mark(self.folder, boot.plan_script, self.home)
        self.assertTrue(layout.inspect(self.state.mbr, self.state.area, disk_bytes=self.state.size).script_present)
        self.refused("script marker", self.install)
        self.insert(images.exfat_card())
        self.refused("4 to 32 GB", self.cards.look, self.folder, boot.plan_script)
        self.assertEqual((self.state.area, self.ops.mounted, self.mod()), (self.clean, True, None))

    def test_usb_reader_but_no_usb_disk(self):
        self.ops.whole = {"BusProtocol": "USB"}
        self.assertEqual(self.cards.removable(), [self.folder])
        self.assertIn("not an SD card slot", str(devices.classify_macos(images.mac_whole(BusProtocol="USB"), [images.mac_part()], {"disk0"}).refusals))
        for wrong in ({"RemovableMedia": False}, {"Content": "GUID_partition_scheme"}, {"DeviceIdentifier": "disk0"}, {"WritableMedia": False},
                      {"BusProtocol": "Apple Fabric"}, {"VirtualOrPhysical": "Virtual"}):
            self.ops.whole = {"BusProtocol": "USB", **wrong}
            self.assertEqual(self.cards.removable(), [], wrong)
            self.assertEqual("can't be used" in self.cards.why, "BusProtocol" not in wrong)
            self.refused("no longer there", self.install)
        self.assertEqual((self.state.area, self.mod()), (self.clean, None))

    def test_another_card(self):
        self.ops.whole = {"Size": self.state.size - 512}
        self.refused("changed", self.install)
        self.ops.whole = {}
        self.ops.folder = self.folder + " 1"
        self.refused("changed", self.install)
        self.assertEqual((self.state.area, self.mod()), (self.clean, None))

    def test_password_cancelled(self):
        def cancel():
            raise devices.Cancelled("The password window was cancelled.")
        self.ops.at_open = cancel
        self.refused("cancelled", self.install)
        self.refused("cancelled", self.cards.mark, self.folder, boot.make_plan, self.home)
        self.assertEqual((self.state.area, self.mod(), self.ops.mounted), (self.clean, None, True))

    def test_stopped_while_writing(self):
        self.ops.stop = []
        self.refused("Nothing was written to the boot area", self.install)
        self.ops.stop = [0]
        self.refused("Do not use the card", self.install)
        self.assertTrue(self.ops.mounted)

    def test_card_not_opened_again(self):
        self.ops.back = False
        self.refused("Nothing was written", self.install)
        self.assertEqual((self.state.area, self.mod()), (self.clean, None))

    def test_undo(self):
        for card in (images.fat32_card(), images.exfat_card()):
            self.insert(card)
            undo = lambda: self.cards.mark(self.folder, boot.plan_undo(self.home), self.home)
            self.refused("no backup of this card", undo)
            self.install()
            self.assertNotEqual(self.state.area, self.clean)
            self.assertTrue(undo())
            self.assertEqual((self.state.area, self.mod()), (self.clean, IMAGE))
            self.assertIsNone(undo())
            (Path(self.folder) / "AUTOEXEC.BIN").unlink()

    def test_undo_after_a_stopped_write(self):
        self.insert(images.exfat_card())
        self.install()
        half = self.clean[:12 * 512] + self.state.area[12 * 512:]  # the backup region is marked, the main one not yet
        self.state.area = half
        self.assertTrue(self.cards.mark(self.folder, boot.plan_undo(self.home), self.home))
        self.assertEqual(self.state.area, self.clean)

    def test_undo_refuses_another_card_and_a_damaged_backup(self):
        backup = self.install()
        undo = lambda: self.cards.mark(self.folder, boot.plan_undo(self.home), self.home)
        marked = self.state.area
        self.state.area = marked[:67] + b"\x99" + marked[68:]  # the volume's serial number: formatted again, or another card
        self.refused("no backup of this card", undo)
        self.state.area = marked
        area = (backup / "boot-area.bin").read_bytes()
        (backup / "boot-area.bin").write_bytes(area[:-1] + bytes([area[-1] ^ 1]))
        self.refused("no backup of this card", undo)
        self.assertEqual(self.state.area, marked)

    def test_backup_that_does_not_read_back_stops_the_write(self):
        with mock.patch.object(boot.Path, "read_bytes", lambda path: b"something else"):
            self.refused("does not read back", self.cards.mark, self.folder, boot.make_plan, self.home)
        self.assertEqual((self.state.area, self.ops.mounted), (self.clean, True))

    def test_the_replaced_program_is_kept(self):
        target = Path(self.folder) / "AUTOEXEC.BIN"
        target.write_bytes(b"older")
        self.install()
        self.assertEqual([p.read_bytes() for p in self.home.rglob("AUTOEXEC.BIN")], [b"older"])
        self.install()
        self.assertEqual(len(list(self.home.rglob("AUTOEXEC.BIN"))), 1)


class WindowsCard(unittest.TestCase):
    """mark() of mod_card_write.py with a card in memory in place of the Windows calls."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.mbr, self.clean, self.size = images.exfat_card()
        self.disk = bytearray(self.clean)
        start = images.LAB_EXFAT
        self.card = {"disk": 4, "size": self.size, "offset": start["start_lba"] * 512, "psize": start["sectors"] * 512}
        self.at_lock, self.same = (lambda: None), True
        test = self

        class Volume(io.BytesIO):
            def __enter__(self):
                return self

            def __exit__(self, *args):
                pass

            def fileno(self):
                return 0

            def read(self, n=-1):
                return bytes(test.disk[self.tell():self.tell() + n])

            def write(self, data):
                test.disk[self.tell():self.tell() + len(data)] = data
                return len(data)

        def control(volume, code):
            if code == boot.LOCK:
                self.at_lock()
            return True
        real = open
        pretend = lambda path, *args, **kwargs: (io.BytesIO(self.mbr) if "PhysicalDrive" in str(path) else
                                                 Volume() if str(path).startswith("\\\\") else real(path, *args, **kwargs))
        for name, value in (("identify", lambda letter: self.card), ("identify_disk", lambda letter, card: self.same),
                            ("control", control), ("open", pretend)):
            patch = mock.patch.object(boot, name, value, create=True)
            patch.start()
            self.addCleanup(patch.stop)
        patch = mock.patch.object(boot.os, "fsync", lambda fd: None)
        patch.start()
        self.addCleanup(patch.stop)

    def test_mark_and_undo(self):
        backup = boot.mark("E", boot.make_plan, self.home)
        self.assertEqual((backup / "boot-area.bin").read_bytes(), self.clean)
        self.assertTrue(layout.inspect(self.mbr, bytes(self.disk), disk_bytes=self.size).markers_present)
        self.assertIsNone(boot.mark("E", boot.make_plan, self.home))
        self.assertTrue(boot.mark("E", boot.plan_undo(self.home), self.home))
        self.assertEqual(bytes(self.disk), self.clean)

    def test_backup_is_of_the_card_as_it_was_when_locked(self):
        def dirty():
            self.disk[106] ^= 2  # exFAT VolumeFlags: changes when the volume is used
        self.at_lock = dirty
        backup = boot.mark("E", boot.make_plan, self.home)
        self.assertEqual((backup / "boot-area.bin").read_bytes()[106], self.clean[106] ^ 2)

    def test_another_card_is_refused(self):
        self.same = False
        with self.assertRaisesRegex(SystemExit, "the card changed"):
            boot.mark("E", boot.make_plan, self.home)
        self.assertEqual((bytes(self.disk), list(self.home.iterdir())), (self.clean, []))


class SetupScripts(unittest.TestCase):
    def test_both_camera_steps_make_a_firmware_copy(self):
        """do() waits for a new gang1NN.bin after each of them."""
        for task in ("dump", "enable_bootdisk"):
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp) / "card"
                (root / "DCIM").mkdir(parents=True)
                done = []
                cards = types.SimpleNamespace(look=lambda *a: None, mark=lambda *a: done.append(a))
                with mock.patch.object(mod_card.cbasic.shutil, "disk_usage", lambda p: types.SimpleNamespace(free=10**10, total=10**10)):
                    mod_card.Guide(Path(tmp) / "home", {"version": 1}, cards).stage(root, str(root), task)
                script = (root / "extend.m").read_bytes()
                self.assertIn(b"SaveAllRomImageToFile()", script)
                self.assertEqual(b"EnableBootDisk()" in script, task == "enable_bootdisk")
                self.assertEqual(len(done), 1)


class PowerShell(unittest.TestCase):
    def test_full_path_only(self):
        for name in ("mod_card.py", "mod_card_write.py", "cardprep/devices.py"):
            self.assertNotIn('["powershell"', (boot.ROOT / "tools" / name).read_text(encoding="utf-8"), name)

    @unittest.skipUnless(sys.platform == "win32", "Windows only")
    def test_it_is_there(self):
        self.assertTrue(Path(devices.powershell()).is_file())


class Key(unittest.TestCase):
    @unittest.skipIf(sys.platform == "win32", "file modes")
    def test_only_this_user_can_read_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "key.txt"
            path.write_text("old")
            path.chmod(0o644)
            guide = mod_card.Guide(Path(tmp), {"version": 1}, object())
            guide.keep_key("0f" * 16)
            self.assertEqual((guide.key(), path.stat().st_mode & 0o777), ("0f" * 16, 0o600))


if __name__ == "__main__":
    unittest.main()
