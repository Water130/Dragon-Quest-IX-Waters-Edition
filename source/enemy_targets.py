"""Build 155: smarter enemies choose between all six party members.

Most enemies check a rule before they use a move, like "is there somebody who isn't asleep yet?". Each rule gets a
list of the party, and in 78 of them that list has four places. So Build 142 gave them the four with the least HP,
and the enemy never attacked the others. Here the lists have room for six. With up to four members nothing changes.

The rules look almost the same, so they are changed by what is in them, and only if the whole part of the overlay is
the one this was made for. No new code and no more memory, only the stack grows by 8 or 16 bytes during a rule."""
import struct
import zlib

import modifiers

AI, RULES, RULES_END, ORIGINAL = 24, 0x021EDB00, 0x021F66C0, 0x9AD18CFE
PARTY, CLEAR, COPY = 0x0215E9FC, 0x0200F374, 0x02001A40     # Fill the list, empty one, and copy it for the enemy's turn
PUSH, SUB_SP, ADD_SP, LDR_SP = 0xE92D4000, 0xE24DD000, 0x028DD000, 0x059D0000
ONLY_LIST, TWO_LISTS = 76, 2


def apply(source, mod):
    rom = mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    ovs = rom.loadArm9Overlays()
    ai, base = ovs[AI], ovs[AI].ramAddress
    data = bytearray(ai.data)
    part = data[RULES - base:RULES_END - base]
    assert zlib.crc32(part) == ORIGINAL, hex(zlib.crc32(part))
    words = list(struct.unpack(f"<{len(part) // 4}I", part))

    def calls(at, routine):
        return words[at] >> 24 == 0xEB and modifiers._target(words[at], RULES + 4 * at) == routine

    def value(at, register, old, new):
        """The number that goes into a register right before a call"""
        while words[at] & 0xFFFFF000 != 0xE3A00000 | register << 12:
            at -= 1
        assert words[at] & 0xFFF == old
        words[at] += new - old

    starts = [at for at, word in enumerate(words) if word & 0xFFFFF000 == PUSH] + [len(words)]
    changed = [0, 0]
    for start, end in zip(starts, starts[1:]):
        rule = range(start, end)
        party = [at for at in rule if calls(at, PARTY)]
        if not party:
            continue
        value(party[0], 2, 4, 6)
        frame = next((words[at] & 0xFFF for at in rule if words[at] & 0xFFFFF000 == SUB_SP), 0)
        place = [words[at] & 0xFFF for at in range(start, party[0]) if words[at] & 0xFFFFF000 == 0xE28D1000]
        empty = [at for at in rule if calls(at, CLEAR)]
        two = bool(empty and place[-1])             # A second list in front of it, of those the rule applies to
        changed[two] += 1
        if not place or frame - place[-1] == 16:    # The list is somewhere else, or has eight places
            continue
        assert frame - place[-1] == 8 and len(party) == 1
        more = 16 if two else 8
        for at in rule:
            word = words[at]
            if word & 0xFFFFF000 == SUB_SP or word & 0x0FFFF000 == ADD_SP:
                words[at] += more
            elif word & 0x0FFF0000 == LDR_SP and word & 0xFFF >= frame:     # What the rule was called with
                words[at] += more
            elif two and word & 0xFFFF0FFF == 0xE28D0008:                   # The list, behind the other one
                words[at] += 8
            elif calls(at, COPY):
                value(at, 2, 8, 16)
        if empty:
            value(empty[0], 1, 8, 16)
    assert changed == [ONLY_LIST, TWO_LISTS], changed
    data[RULES - base:RULES_END - base] = struct.pack(f"<{len(words)}I", *words)
    ai.data = bytes(data)
    rom.files[ai.fileID] = ai.save(compress=ai.compressed)
    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(ovs)
    rom.saveToFile(str(source))
