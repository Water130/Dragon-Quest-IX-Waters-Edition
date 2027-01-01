"""Build 168: the Spells page in Attributes has the same names as battle, in all five languages.

The page has its own list of names, by the spell's number. The mod's own spells took numbers that the base game doesn't use,
so the Priest's Zap and Zapple had the base game's leftovers there, "DUMMY KOIRURA" and "Tick-tock", and the Luminary's new
Kaswooshle had nothing. The page finds its icons by the name, so they come with it. Two more are mistakes of the base game:
Blunt in German and Thwack in Italian."""
import struct

from difficulties import repack
from formats import archive, tagged

MENU, MOVES = "data/bin/menu/str_sta.gp2", ("data/prm/actdt_a.gp2", "data/prm/actdt_b.gp2")
FIRST = 63      # The first spell's name is number 64
ACTIONS = {25: 955, 61: 946, 62: 947, 65: 948, 66: 949, 67: 950, 68: 951, 69: 952, 70: 953, 71: 954}    # The mod's own spells


def _battle(parts, language):
    """What battle calls every move, {number: name}"""
    names = {}
    for part, data in parts.items():
        if part.endswith(f"_{language}.nat"):
            count = struct.unpack_from("<I", data)[0] & 0xFFF
            texts = 4 + 60 * count
            for at in range(4, texts, 60):
                name, number = struct.unpack_from("<2I", data, at)
                if name != 0xFFFFFFFF:
                    names[number & 0xFFF] = bytes(data[texts + name:data.index(0, texts + name)])
    return names


def _renamed(data, names):
    """The list again with other names, {number: name}"""
    _, start, size, strings = struct.unpack_from("<4I", data)
    head, records = bytearray(data[:start]), tagged(data)["records"]
    old = {record["values"][0]: record for record in records if record["tag"] == 103}
    while head[-4:] == b"\xff" * 4:
        del head[-4:]
    texts, new, added = bytearray(data[start:start + size]), 0, 0
    for number, name in sorted(names.items()):
        if number in old:
            at = old[number]["offset"]
            text, = struct.unpack_from("<I", head, at + 8)
            if texts[text:texts.index(0, text)] == name:
                continue
        else:
            at, added = len(head), added + 1
            head += head[old[FIRST + 1]["offset"]:][:4] + struct.pack("<2I", number, 0)
        struct.pack_into("<I", head, at + 8, len(texts))
        texts += name + b"\0"
        new += 1
    count, = (record for record in records if record["tag"] == 102)
    struct.pack_into("<I", head, count["offset"] + 4, count["values"][0] + added)
    head += b"\xff" * (-len(head) % 16 or 16)
    struct.pack_into("<4I", head, 0, len(records) + added, len(head), len(texts), strings + new)
    result = bytes(head + texts)
    return result + b"\xff" * (-len(result) % 16)


def apply(source, mod):
    rom = mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    moves = {part: data for name in MOVES for part, data in archive(rom.getFileByName(name))[1]}
    actions = {record["values"][0]: record["values"][1] for record in tagged(rom.getFileByName("data/prm/spelltable.bin"))["records"]
               if record["tag"] == 102} | ACTIONS
    menu, parts = rom.getFileByName(MENU), {}
    for part, data in archive(menu)[1]:
        battle = _battle(moves, part[-6:-4])
        parts[part] = _renamed(data, {FIRST + spell: battle[action] for spell, action in actions.items() if action in battle})
        tagged(parts[part])     # Checks the records
    assert len(parts) == 5
    rom.setFileByName(MENU, repack(menu, parts))
    rom.saveToFile(str(source))
