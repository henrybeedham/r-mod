"""tools/check_build.py: whole, changed, unknown and mixed-up mod files, with made-up images."""
import contextlib
import hashlib
import io
import json
from pathlib import Path
import struct
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import check_build as cb  # noqa: E402
import features  # noqa: E402
import image_format  # noqa: E402

SOURCE = "ab" * 32


def image(rom="0" * 64, source=SOURCE, text=None):
    body = f"ROM_SHA256={rom}\nSOURCE_SHA256={source}\n" if text is None else text
    data = body.encode().ljust(504, b"\x11")
    return image_format.finalize_image(data + struct.pack("<II", image_format.FOOTER_MAGIC, image_format.PLACEHOLDER))


class CheckBuild(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.builds = self.tmp / "build"
        self.out = self.builds / "mine"

    def build(self, data=None, *, rom=None, left=907256):
        data = image() if data is None else data
        self.out.mkdir(parents=True)
        (self.out / "autoexec.bin").write_bytes(data)
        (self.out / "build.json").write_text(json.dumps({
            "profile": "crop-only", "build_profile": "xpan-crop", "format": {"sha256": hashlib.sha256(data).hexdigest()},
            "record_indicator": {"cue": "ding"}, "screenshot": {"trigger": "rate"},
            "reservation": {"remaining_user_bytes": left}, "witness": {"source_manifest_sha256": SOURCE},
            "caller_input_hashes": {"rom": rom, "toolchain": {"gcc_version": "15.2.1"}}}))
        return data

    def card(self, data):
        card = self.tmp / "card"
        (card / "DCIM").mkdir(parents=True)
        (card / "AUTOEXEC.BIN").write_bytes(data)
        return card

    def check(self, path):
        return cb.check(path, self.builds)

    def test_a_good_build_folder(self):
        self.build()
        report = self.check(self.out)
        self.assertEqual((report.code, report.problems), (cb.GOOD, []))
        text = cb.text_of(report, features.load())
        for part in ("XPan", "Ding", "Not in it: ", "Made without a firmware copy", "Nothing wrong was found"):
            self.assertIn(part, text)

    def test_a_card_is_found_by_its_bytes_and_the_missing_folder_is_named(self):
        card = self.card(self.build())
        report = self.check(card)
        self.assertEqual(report.code, cb.GOOD)
        self.assertIn("R5SHOTS", report.notes[0])
        (card / "DCIM" / "R5SHOTS").mkdir()
        self.assertEqual(self.check(card).notes, [])

    def test_a_whole_file_that_nobody_knows(self):
        report = self.check(self.card(image()))
        self.assertEqual(report.code, cb.UNKNOWN)
        self.assertIn("unknown", cb.text_of(report, features.load()))

    def test_one_changed_bit_is_found(self):
        data = bytearray(self.build())
        data[100] ^= 1
        for path in (self.card(bytes(data)),):
            self.assertEqual(self.check(path).code, cb.BAD)
        (self.out / "autoexec.bin").write_bytes(data)
        self.assertEqual(self.check(self.out).code, cb.BAD)

    def test_another_whole_file_beside_the_record_is_found(self):
        self.build()
        (self.out / "autoexec.bin").write_bytes(image(source="cd" * 32))
        report = self.check(self.out)
        self.assertEqual(report.code, cb.BAD)
        self.assertIn("swapped", report.problems[0])

    def test_the_text_inside_has_to_belong_to_the_record(self):
        for number, (data, rom) in enumerate(((image(source="cd" * 32), None), (image(), {"sha256": "ef" * 32}),
                                              (image(rom="ef" * 32), None), (image(text="something else"), None))):
            with self.subTest(number=number):
                self.out = self.builds / str(number)
                self.build(data, rom=rom)
                self.assertEqual(self.check(self.out).code, cb.BAD)

    def test_too_little_memory_left_is_a_problem(self):
        self.build(left=1000)
        self.assertIn("memory", self.check(self.out).problems[0])

    def test_nothing_there_too_large_and_an_unreadable_record(self):
        self.assertEqual(self.check(self.tmp).code, cb.BAD)
        self.build()
        (self.out / "build.json").write_text("{}")
        self.assertIn("can't be read", self.check(self.out).problems[0])
        (self.out / "autoexec.bin").write_bytes(bytes(cb.MAX_BYTES + 32))
        self.assertIn("too large", self.check(self.out).problems[0])

    def test_the_command_writes_nothing(self):
        self.build()
        before = {p: p.read_bytes() for p in self.tmp.rglob("*") if p.is_file()}
        with contextlib.redirect_stdout(io.StringIO()) as said:
            self.assertEqual(cb.main([str(self.out), "--builds", str(self.builds)]), cb.GOOD)
        self.assertIn("Nothing wrong", said.getvalue())
        self.assertEqual(before, {p: p.read_bytes() for p in self.tmp.rglob("*") if p.is_file()})


if __name__ == "__main__":
    unittest.main()
