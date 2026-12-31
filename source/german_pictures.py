"""Build 158: German items that can be split at the end of a line have their picture in the lists too.

A list finds the picture by the item's name, with a table of names. 72 German names have a mark where the word can be
split, "Schmetterlings[-]flügel". The table had the mark, but the lists show and look up the name without it.
"""
import re
import struct

from euro152 import archive
from spell_icons import checksum

FILE, TABLE, ROWS = "water/qmark.bin", 0x11800, 5841    # A name's checksum, the picture's number and the name's length
SPLIT = "[-]"


def apply(source, mod, language):
    if language != "de":
        return
    rom = mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    data = bytearray(rom.getFileByName(FILE))
    rows = {row[0]: row[1:] for row in struct.iter_unpack("<IHH", data[TABLE:TABLE + 8 * ROWS])}
    names = dict(archive(rom.getFileByName("data/prm/itemname.gp2"))[1])["itemname_de.nat"]
    moved = 0
    for name in {name.decode("ascii") for name in names.split(b"\0") if SPLIT.encode() in name}:
        name = re.sub(r"\[[a-z]+\]", "", name)          # The grammar at the end isn't in the table
        new = name.replace(SPLIT, "")
        picture, length = rows.pop(checksum(name), (0, 0))
        if not length:
            continue                                    # Plurals aren't in it
        assert length == len(name) and checksum(new) not in rows, name
        rows[checksum(new)] = picture, len(new)
        moved += 1
    assert (moved, len(rows)) == (72, ROWS), moved
    data[TABLE:TABLE + 8 * ROWS] = b"".join(struct.pack("<IHH", key, *rows[key]) for key in sorted(rows))
    rom.setFileByName(FILE, bytes(data))
    rom.saveToFile(str(source))
    return moved
