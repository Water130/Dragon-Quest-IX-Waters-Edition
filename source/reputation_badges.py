"""Build 159: bigger badges with their own colours in the Reputation box, in the place of Build 118's.

The pictures are in reputation_badge_art.py. native/reputation_box158.c loads the colours of the one for the rank and
draws it. Code and pictures take the same place in overlay 2 as before, with the old medals' place after it.
"""
import re
import struct
import zlib

from reputation_badge_art import RANKS, SHAPES
from reputation_box import BASE, HOOKS, MEDALS, MENU, START, words
from reputation_shop import build

END = 0x02183E40            # The Modifiers menu's texts, see modifiers.py
OLD_MEDALS = 0x8D49E9AE     # The checksum of Build 118's
WIDE, HIGH, KEEP = 24, 20, 15
# The Misc. menu gives the box one set of colours for all its tiles, in each frame. Now each tile has its own (0xffff).
ONE_SET = 0x0216625C


def pictures():
    """The shapes one after the other. Each byte is an ink and how often it comes, less one, from the top left. Ink 15 is
    the same dot as in the shape before."""
    data, before = bytearray(), ""
    for shape in SHAPES:
        dots = "".join(shape.split()).replace(".", "0")
        assert re.fullmatch(r"[0-9a-e]{%d}" % (WIDE * HIGH), dots)
        at = 0
        while at < len(dots):
            run = re.match(r"(.)\1{0,15}", dots[at:]).end()
            same = 0
            while before and same < 16 and at + same < len(dots) and dots[at + same] == before[at + same]:
                same += 1
            data.append(max(run, same) - 1 << 4 | (KEEP if same > run else int(dots[at], 16)))
            at += max(run, same)
        before = dots
    return bytes(data)


def colours():
    """The shape of each rank, and its 14 colours in the DS's 32 steps, the nearest ones"""
    sets = b""
    for _, colours in RANKS:
        steps = [sum(round((int(ink, 16) >> shift & 255) * 31 / 255) << 5 * i for i, shift in enumerate((16, 8, 0)))
                 for ink in colours.split()]
        sets += struct.pack("<14H", *steps, *[0] * (14 - len(steps)))
    return bytes(shape for shape, _ in RANKS) + sets


def apply(source, zig, work, mod, language):
    rom = mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    ovs = rom.loadArm9Overlays()
    menu = bytearray(ovs[MENU].data)
    old = struct.unpack_from("<2I", menu, START - BASE)
    assert zlib.crc32(menu[MEDALS - BASE:END - BASE]) == OLD_MEDALS

    # The colours and the pictures are at the end.
    art = colours() + pictures()
    at = END - len(art) & ~3
    code, new = build(zig, work, mod.NATIVE / "reputation_box158.c", START, words(language), 2,
                      f"shapes = {at:#x}; colours = {at + 12:#x}; runs = {at + 12 + 12 * 28:#x}; ", 159)
    assert START + len(code) <= at, START + len(code) - at
    menu[START - BASE:END - BASE] = (code.ljust(at - START, b"\0") + art).ljust(END - START, b"\0")
    for hook, before, after in zip(HOOKS, old, new):
        mod._patch_buf142(menu, BASE, hook, mod.asm(f"bl {before}", hook), mod.asm(f"bl {after}", hook), "Reputation box")
    mod._patch_buf142(menu, BASE, ONE_SET, mod.asm("movne r1, 0", ONE_SET), mod.asm("mvnne r1, 0", ONE_SET), "Misc. menu")

    ovs[MENU].data = bytes(menu)
    rom.files[ovs[MENU].fileID] = ovs[MENU].save(compress=ovs[MENU].compressed)
    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(ovs)
    rom.saveToFile(str(source))
    return len(code), len(art), at - START - len(code)
