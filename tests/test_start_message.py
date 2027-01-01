"""The text on the camera's screen when R Mod does not start (src/r5_221/start_message.c), on an invented boot loader."""
import ctypes
import json
from pathlib import Path
import random
import re
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src" / "r5_221"
XPAN = ROOT / "src" / "experimental" / "xpan"
sys.path.insert(0, str(XPAN / "tools"))

from host_cc import find_host_cc  # noqa: E402

FIRMWARE = json.loads((ROOT / "config" / "firmware.json").read_text())
LOADER_BYTES = FIRMWARE["main_start"] - FIRMWARE["rom_base"]
ROM = random.Random(7).randbytes(LOADER_BYTES)
WANTED, FOUND = 0x22C94093, 0x1234ABCD
HEADER, SOURCE = (SRC / "start_message.h").read_text(), (SRC / "start_message.c").read_text()
VALUES = {name: int(value, 16 if value.startswith("0x") else 10)
          for name, value in re.findall(r"#define (S\w+) (0x[0-9A-F]+|\d+)u\b", HEADER)}
PIECES = [(int(a, 16), int(b, 16)) for a, b in re.findall(r"\{(0x\w+)u, (0x\w+)u\}, /\*", SOURCE)]
PART, PART_BYTES = 0x7A94, VALUES["SCREEN_PART_BYTES"]
WIDTH, HEIGHT = VALUES["SCREEN_WIDTH"], VALUES["SCREEN_HEIGHT"]
AS_USUAL, LATE, HERE = range(3)
WHITE, BLACK = 0xFF80, 0x0080

SHIM = r"""
#include <string.h>
#include "start_message.h"
#define PICTURE_WORDS (SCREEN_WIDTH * SCREEN_HEIGHT)
static struct screen_memory memory;
struct screen_memory *screen_test_memory = &memory;
static unsigned short picture[PICTURE_WORDS];
static unsigned units[16], steps_done[64], count, broken, late, reads;
enum { CLEAN = 1, RENEW, PICTURE, READ_SIDE, SET_SIDE, ON, OFF, WAIT };
static void step(unsigned what) { if (count < 64u) steps_done[count++] = what; }
/* +4 serial state, +0x18 its data, controller command, data, state */
volatile unsigned *screen_test_unit(unsigned address)
{
    static unsigned dummy;
    switch (address) {
    case SCREEN_UNIT + 4u: reads++; if (!broken) units[0] &= ~1u; else units[0] |= 1u; return &units[0];
    case SCREEN_UNIT + 0x18u: units[5]++; return &units[1];
    case SCREEN_CONTROLLER + 0x6Cu: units[6]++; return &units[2];
    case SCREEN_CONTROLLER + 0x70u: units[7]++; return &units[3];
    case SCREEN_CONTROLLER + 0x74u: reads++; units[4] = broken == 1u ? 10u : late ? (late--, 0u) : broken ? 0u : 5u; return &units[4];
    default: dummy = 0xBADu; units[8]++; return &dummy;
    }
}
static void wait_us(unsigned us) { step(WAIT); steps_done[63] = us; }
static void picture_set(unsigned where, unsigned one) { step(where == SCREEN_PICTURE && one == 1u ? PICTURE : 99u); }
static unsigned side_read(void) { step(READ_SIDE); return 7u; }
static void side_set(unsigned side) { step(side == 7u ? SET_SIDE : 99u); }
static void on(void) { step(ON); (void)screen_command_send(0x29u); }
static void off(void) { step(OFF); }
static void clean(const volatile void *from, unsigned bytes)
{
    step(from == picture && bytes == sizeof picture ? CLEAN : from == &memory && bytes == sizeof memory ? CLEAN + 100u : 99u);
}
static void renew(void) { step(RENEW); }
static void bind(struct screen_steps *steps, struct screen_memory *m)
{
    m->wait = wait_us;
    *steps = (struct screen_steps){picture_set, side_read, side_set, on, off};
}
static const struct screen_machine machine = {picture, &memory, clean, renew, bind};
void reset(unsigned how_broken, unsigned how_late)
{
    memset(&memory, 0xA5, sizeof memory); memset(picture, 0x33, sizeof picture); memset(units, 0, sizeof units);
    memset(steps_done, 0, sizeof steps_done); count = 0u; broken = how_broken; late = how_late; reads = 0u; memory.wait = wait_us;
}
void show(unsigned ending, unsigned wanted, unsigned found, const unsigned *rom)
{
    struct start_message m;
    m.ending = (enum start_message_ending)ending; m.wanted = wanted; m.found = found;
    m.part = screen_part_find((const volatile unsigned char *)rom, %du);
    start_message_show(&m, &machine, rom);
}
const unsigned short *the_picture(void) { return picture; }
const unsigned *the_steps(void) { return steps_done; }
const unsigned *the_units(void) { return units; }
unsigned the_reads(void) { return reads; }
struct screen_memory *the_memory(void) { return &memory; }
void ready(void) { memory.stuck = 0u; }
unsigned stuck(void) { return memory.stuck; }
const volatile unsigned *the_part(void) { return memory.part; }
""".replace("%du", f"{LOADER_BYTES}u")
CLEAN, RENEW, PICTURE, READ_SIDE, SET_SIDE, ON, OFF, WAIT = range(1, 9)
SHOWN = [CLEAN, CLEAN + 100, RENEW, PICTURE, READ_SIDE, SET_SIDE, ON]


def forged(data: bytes, wanted: int) -> bytes:
    """The four bytes that have to follow so that the CRC-32 of all is the wanted one"""
    table = [zlib.crc32(bytes([n]), 0xFFFFFFFF) ^ 0xFFFFFFFF for n in range(256)]
    state = wanted ^ 0xFFFFFFFF
    for _ in range(4):
        n = next(n for n in range(256) if table[n] >> 24 == state >> 24)
        state = (state ^ table[n]) << 8 & 0xFFFFFFFF | n
    return struct.pack("<I", state ^ zlib.crc32(data) ^ 0xFFFFFFFF)


def with_screen_steps(rom: bytes, at: int = PART, wrong: int | None = None) -> bytes:
    """An invented boot loader in which our code finds the steps: random bytes with the right checksum"""
    rom = bytearray(rom)
    struct.pack_into("<I", rom, VALUES["SCREEN_UNIT_ENTRY"], VALUES["SCREEN_UNIT"])
    struct.pack_into("<2I", rom, at + VALUES["SCREEN_ON"], VALUES["SCREEN_ENTRY"], VALUES["SCREEN_ENTRY_NEXT"])
    end = at + sum(PIECES[-1])
    pieces = b"".join(rom[at + start : at + start + size] for start, size in PIECES)
    rom[end - 4 : end] = forged(pieces[:-4], VALUES["SCREEN_PART_CRC32"])
    if wrong is not None:
        rom[at + wrong] ^= 1
    return bytes(rom)


STEPS_ROM = with_screen_steps(ROM)
LETTERS = [tuple(int(v, 16) for v in m) for m in re.findall(
    r"\{(0x\w\w), (0x\w\w), (0x\w\w), (0x\w\w), (0x\w\w)\}", SOURCE)]
SIGNS = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789. ", LETTERS))


class Screen(unittest.TestCase):
    """start_message.c, compiled for the PC with invented units and an invented boot loader."""

    @classmethod
    def setUpClass(cls):
        """Compiles it with the invented units."""
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        shim = Path(tmp.name) / "shim.c"
        shim.write_text(SHIM)
        lib = Path(tmp.name) / "start_message.so"
        subprocess.run([find_host_cc(), "-std=c11", "-O1", "-shared", "-fPIC", "-Wall", "-Wextra", "-Werror",
                        "-Wno-pointer-to-int-cast", "-I", str(SRC), str(SRC / "start_message.c"), str(shim), "-o", str(lib)], check=True)
        cls.c = c = ctypes.CDLL(str(lib))
        c.the_picture.restype = ctypes.POINTER(ctypes.c_ushort * (WIDTH * HEIGHT))
        c.the_steps.restype = ctypes.POINTER(ctypes.c_uint * 64)
        c.the_units.restype = ctypes.POINTER(ctypes.c_uint * 16)
        c.the_part.restype = ctypes.POINTER(ctypes.c_ubyte * PART_BYTES)
        c.the_memory.restype = ctypes.c_void_p
        c.screen_part_copy.argtypes = [ctypes.c_void_p] * 2
        c.screen_part_find.argtypes = [ctypes.c_char_p, ctypes.c_uint]
        c.show.argtypes = [ctypes.c_uint] * 3 + [ctypes.c_char_p]

    def show(self, ending=AS_USUAL, rom=STEPS_ROM, broken=0, found=FOUND):
        """(the steps, the lines on the screen)"""
        self.c.reset(broken, 0)
        self.c.show(ending, WANTED, found, rom)
        steps = list(self.c.the_steps().contents)
        self.wait = steps[63]
        return [s for s in steps[:63] if s], self.read()

    def read(self):
        """Reads the picture as a person does: rows of points that are signs of the letter table"""
        points = bytes(self.c.the_picture().contents)
        points = struct.unpack(f"<{WIDTH * HEIGHT}H", points)
        if set(points) == {0x3333}:
            return None
        self.assertLessEqual(set(points), {WHITE, BLACK})
        rows = [points[y * WIDTH : (y + 1) * WIDTH] for y in range(HEIGHT)]
        for y, row in enumerate(rows):
            self.assertNotIn(WHITE, row[:36] + row[-24:], f"row {y}: into the border")
        self.assertNotIn(WHITE, [p for row in rows[:40] + rows[-10:] for p in row])
        lines, y = [], 0
        while y < HEIGHT:
            if WHITE not in rows[y]:
                y += 1
                continue
            for size in (6, 5, 4):
                text = ""
                for x in range(36, WIDTH - 6 * size, 6 * size):
                    if y + 7 * size > HEIGHT:
                        break
                    sign = tuple(sum((rows[y + r * size][x + c * size] == WHITE) << r for r in range(7)) for c in range(5))
                    text += next((s for s, bits in SIGNS.items() if bits == sign), "?")
                if text and "?" not in text:
                    lines.append(text.rstrip())
                    y += 7 * size
                    break
            else:
                self.fail(f"row {y}: no letters")
        return lines


class Text(Screen):
    """What stands on the screen, read back from the drawn picture."""
    TEXT = ["THIS FILE IS ONLY FOR THE", "EOS R5 WITH FIRMWARE 2.2.1.", "TAKE THE CARD OUT TO USE", "THE CAMERA WITHOUT THE MOD."]
    ENDINGS = (["CAMERA STARTS NOW AS USUAL."], ["IF THE SCREEN STAYS DARK", "TAKE OUT BATTERY AND CARD."],
               ["THE CAMERA CANNOT START.", "TAKE OUT BATTERY AND CARD."])

    def test_the_whole_text(self):
        for ending, text in enumerate(self.ENDINGS):
            self.assertEqual(self.show(ending)[1], ["R MOD NOT STARTED", *self.TEXT, *text,
                                                    f"FIRMWARE CHECK {FOUND:08X} NEEDS {WANTED:08X}"])

    def test_other_code_on_the_right_firmware_has_its_own_text(self):
        lines = self.show(found=WANTED)[1]
        self.assertEqual(lines[1:3], ["CANONS CODE IN THIS CAMERA", "IS NOT THE ONE EXPECTED."])
        self.assertEqual(lines[3:5], self.TEXT[2:])

    def test_it_is_explained_in_the_docs(self):
        self.assertIn("R MOD NOT STARTED", (ROOT / "docs" / "usage.md").read_text(encoding="utf-8"))

    def test_lines_fit_and_every_sign_exists(self):
        for line in [*self.TEXT, *sum(self.ENDINGS, [])]:
            self.assertLessEqual(len(line), 32, line)
            self.assertLessEqual(set(line), set(SIGNS), line)
        self.assertEqual((len(LETTERS), len(SIGNS), len(set(LETTERS))), (38, 38, 38))


class Showing(Screen):
    """The order of the steps, and what happens when something is missing or does not answer."""

    def test_the_order_and_the_time(self):
        self.assertEqual(self.show()[0], [*SHOWN, WAIT, WAIT, OFF])
        self.assertEqual(self.wait, 4000000)
        self.assertEqual(self.show(LATE)[0], [*SHOWN, WAIT, WAIT, OFF])
        self.assertEqual(self.show(HERE)[0], SHOWN, "the text stays when the camera cannot start")

    def test_a_unit_that_never_answers(self):
        for ending in (AS_USUAL, HERE):
            self.assertEqual(self.show(ending, broken=1)[0], [*SHOWN, OFF])

    def test_nothing_is_done_when_the_steps_are_not_there_as_known(self):
        wrong = [ROM, *(with_screen_steps(ROM, wrong=start + n) for start, size in PIECES for n in (0, size - 1))]
        for n, rom in enumerate(wrong):
            with self.subTest(n=n):
                self.assertEqual(self.show(rom=rom), ([], None))
                self.assertEqual(set(self.c.the_part().contents), {0xA5})
                self.assertEqual(set(self.c.the_units().contents), {0})

    def test_where_the_steps_lie(self):
        size = LOADER_BYTES
        find = lambda rom, size=size: self.c.screen_part_find(rom[:LOADER_BYTES], size)
        for at in (4, PART - 4, PART, 0x60000, size - PART_BYTES):
            self.assertEqual(find(with_screen_steps(ROM, at)), at)
        self.assertEqual(find(with_screen_steps(ROM, PART + 2)), 0, "it loads words")
        self.assertEqual(find(with_screen_steps(with_screen_steps(ROM), 0x20000)), 0, "twice")
        self.assertEqual(find(STEPS_ROM, VALUES["SCREEN_UNIT_ENTRY"] + 3), 0)
        unit = bytearray(STEPS_ROM)
        unit[VALUES["SCREEN_UNIT_ENTRY"]] ^= 1
        self.assertEqual(find(bytes(unit)), 0, "another serial unit")

    def test_the_copy_with_our_four_functions(self):
        part = STEPS_ROM[PART : PART + PART_BYTES]
        self.c.reset(0, 0)
        self.c.screen_part_copy(self.c.the_memory(), ctypes.create_string_buffer(part, len(part)))
        copy, changed = bytes(self.c.the_part().contents), set()
        for name, ours in (("SERIAL_SEND", "screen_serial_send"), ("COMMAND_SEND", "screen_command_send"),
                           ("COMMAND_SEND_2", "screen_command_send"), ("DATA_SEND", "screen_data_send")):
            at = VALUES["SCREEN_" + name]
            jump, distance = struct.unpack_from("<2H", copy, at)
            self.assertEqual((jump, distance & 0xF000), (0xF8DF, 0xF000))  # ldr.w pc, [pc, #distance]
            word = (at + 4 & ~3) + (distance & 0xFFF)
            address = ctypes.cast(getattr(self.c, ours), ctypes.c_void_p).value & 0xFFFFFFFF
            self.assertEqual(struct.unpack_from("<I", copy, word)[0], address, name)
            changed |= {*range(at, at + 4), *range(word, word + 4)}
        self.assertEqual([n for n in range(PART_BYTES) if copy[n] != part[n] and n not in changed], [])

    def test_the_memory_areas_do_not_touch(self):
        base, memory = FIRMWARE["autoexec_base"], VALUES["START_MESSAGE_MEMORY"]
        picture = range(VALUES["SCREEN_PICTURE"], VALUES["SCREEN_PICTURE"] + WIDTH * HEIGHT * 2)
        self.assertLess(picture.stop, base)
        self.assertEqual(memory, base + 0x200000)
        self.assertIn(f"<= {memory:#x},".upper().replace("0X", "0x"), (XPAN / "resident" / "handoff.ld").read_text())  # the file is shorter
        self.assertEqual(memory % 32, 0)


class Units(Screen):
    """Our four functions: a unit gets a limited time, and after that nothing any more"""
    def ready(self, broken=0, late=0):
        """Starts again. broken: a unit never answers; late: it answers after this many looks."""
        self.c.reset(broken, late)
        self.c.ready()

    def units(self):
        """The registers as they are now."""
        return list(self.c.the_units().contents)

    def test_words_on_the_serial_line(self):
        self.ready()
        self.c.screen_serial_send(0, (ctypes.c_uint * 3)(5, 6, 7), 3)
        self.assertEqual((self.units()[1], self.units()[5], self.c.stuck()), (7, 3, 0))
        self.ready(broken=1)
        self.c.screen_serial_send(0, (ctypes.c_uint * 3)(5, 6, 7), 3)
        self.assertEqual((self.units()[5], self.c.stuck()), (0, 1))

    def test_a_command_and_data_for_the_panel(self):
        self.ready(late=9)
        self.assertEqual(self.c.screen_command_send(0x29), 0)
        self.c.screen_data_send(0x55)
        self.assertEqual((self.units()[2:4], self.c.stuck()), ([0x29, 0x55], 0))
        self.ready(broken=2)  # room, but never sent
        self.c.screen_command_send(0x29)
        self.assertEqual((self.units()[6], self.c.stuck()), (1, 1))

    def test_after_the_first_failure_every_unit_is_left_alone(self):
        self.ready(broken=1)
        self.c.screen_command_send(0x29)
        reads = self.c.the_reads()
        self.assertEqual((self.units()[6], self.c.stuck()), (0, 1))
        self.c.screen_command_send(0x29)
        self.c.screen_data_send(1)
        self.c.screen_serial_send(0, (ctypes.c_uint * 1)(5), 1)
        self.assertEqual((self.units()[5:9], self.c.the_reads()), ([0] * 4, reads))


if __name__ == "__main__":
    unittest.main()
