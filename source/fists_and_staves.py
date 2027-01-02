"""Rebal.+ and Reimagined: bare hands get 1 more Attack for each level of the current vocation, and each of Crushed Ice's four hits
does 50% of an Attack instead of 30%.

The game has one function for what someone learned for a kind of weapon, with its own number for bare hands. Its two callers work out
Attack and the numbers now and then on the Equip screen and in shops, so the level is added in there and everything else follows. A
Paladin's shield in the weapon's place has a kind too, so two shields aren't bare hands.

Crushed Ice has the formula of Multifists now, half of an Attack. Only the tables of these two difficulties are changed. The file with
the descriptions is the same for all four, so the new one is behind the game's own, like in thief.py."""
import struct

import damage_colours
from descriptions import repack
from formats import archive, u32
from rebalance import expand
from thief import LONGER, MOVES, TEXTS

CODE, END = 0x026F9400, damage_colours.END      # What damage_colours.py leaves of its part
BARE_HANDS, VOCATION, LEVELS = 0x21, 0x950, 0x16C       # The game's number for no weapon, and where someone's data has these
CRUSHED_ICE, MULTIFISTS = 95, 143
FORMULA = 511 << 18


def _formula(data):
    """An archive of moves, with the formula of Multifists for Crushed Ice"""
    new = bytearray(data)
    for name, table in archive(data)[1]:
        if "actdt" not in name:
            continue
        start = data.index(table) + 4
        places = {u32(data, at + 4) & 4095: at + 24 for at in range(start, start + 60 * (u32(table) & 4095), 60)}
        at, (old, like) = places[CRUSHED_ICE], (u32(data, places[move]) for move in (CRUSHED_ICE, MULTIFISTS))
        assert old & ~FORMULA | like & FORMULA != old, name
        struct.pack_into("<I", new, at, old & ~FORMULA | like & FORMULA)
    return bytes(new)


def _description(table, numbers):
    """One language's table with the new description behind the others. The game looks for a number by halves, so they stay in order.
    Only the language of the build, English and French have the line with the numbers."""
    count, size = u32(table) & 4095, u32(table) >> 12
    start, number = 4 + 8 * count, CRUSHED_ICE + LONGER
    assert len(table) == start + size
    index = [struct.unpack_from("<2I", table, at) for at in range(4, start, 8)]
    text = bytes(table[start:])
    old = text[dict(index)[CRUSHED_ICE]:].split(b"\0")[0]
    assert number not in dict(index) and (old.count(b"0.3") == 1 or not numbers), old
    index = sorted(index + [(number, size)])
    text += old.replace(b"0.3", b"0.5") + b"\0"
    text += bytes(-len(text) % 4)
    return struct.pack("<I", count + 1 | len(text) << 12) + b"".join(struct.pack("<2I", *one) for one in index) + text


def apply(source, mod, asks, language):
    asm, rom = mod.asm, mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    arm9, code = bytearray(rom.arm9), b""

    def step(at, old, text):
        nonlocal code
        here = CODE + len(code)
        code += asm(text, here)
        mod._patch_buf142(arm9, 0x02000000, at, asm(old, at), asm(f"bl {here}", at), "fists and staves")

    # What someone learned for the kind in r5. r6 is their data, r8 counts and r9 is the place in the list.
    step(0x02085ED0, "mov r9,r8", f"""mov r9,#0; cmp r5,#{BARE_HANDS}; bxne lr; push {{r3,lr}}; bl {asks['is_rebalanced']}; cmp r0,#0
        popeq {{r3,pc}}; ldr r0,[r6,#{VOCATION}]; sub r1,r0,#1; cmp r1,#12; addlo r0,r6,r0,lsl #1; addlo r0,r0,#{LEVELS & ~255}
        ldrhlo r8,[r0,#{LEVELS & 255}]; pop {{r3,pc}}""")
    # A description, with r0 as the move and r1 as the place for the text
    step(0x020DD058, "mov r7,r0", f"""mov r7,r0; cmp r0,#{CRUSHED_ICE}; bxne lr; push {{r1,lr}}; bl {asks['is_rebalanced']}; cmp r0,#0
        addne r7,r7,#{LONGER}; pop {{r1,pc}}""")
    assert len(code) <= END - CODE, len(code)
    expand(arm9, CODE, code, 0)
    rom.arm9 = bytes(arm9)

    for name in MOVES:
        rom.setFileByName(name, _formula(bytes(rom.getFileByName(name))))
    data = rom.getFileByName(TEXTS)
    rom.setFileByName(TEXTS, repack(data, {name: _description(bytes(table), name[7:9] in ("en", "fr", language))
                                           for name, table in archive(data)[1]}))
    rom.saveToFile(str(source))
    return len(code), END - CODE
