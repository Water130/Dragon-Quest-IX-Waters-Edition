"""Build 160: the Traits page of Attributes has the margins of the Abilities page.

The game's menu script places the names of both pages. Traits had them right against the frame and the middle line.
There's less room with the new margins, so long names have a shorter form here. Only this page and Abilities use
sta_skl.gp2, the skill page and the messages have the full names in other files.
"""
import re
import struct

from descriptions import width
from euro152 import repack
from formats import archive, tagged

SCRIPT, NAMES, SKILLS = "data/menu/status.stb", "data/bin/menu/sta_skl.gp2", "data/prm/skilltable.bin"
# Where the script has the first name's x and y and the height of a row, for the left and the right column
ABILITIES = (0x2B10, 0x2B1C, 0x2B7C), (0x2D08, 0x2D14, 0x2D74)
TRAITS = (0x3718, 0x3724, 0x3784), (0x3910, 0x391C, 0x397C)
MARGINS = (18, 40, 17), (145, 40, 17)
ROOM = 108              # From the right column to the frame


def capital(form):
    return lambda found: form.format(found[1].upper() + found[2])


# A word that's too long somewhere is short in all of a language's traits. The game always breaks the line in "+ 100".
SHORT = {
    "en": ((r"Magical ", "Mag. "), (r"Omnivocational ", "Omnivoc. ")),
    "fr": ((r"magiques? ", "mag. "), (r"contre coups", "coups"), (r"absolue (de la |de l<1>|du )", "abs. "),
           (r"\+ 100", "+100")),
    "de": ((r"Magische ", "Mag. "), (r" mit (dem |der |Pfeil und )", ": ")),
    "it": ((r"magica ", "mag. "), (r"Probabilit<`a> ", "Prob. "), (r"Trasferimento di ", "Trasferimento "),
           (r"Maestria con \w+ (\w)(\w+)\. Ogni vocazione\.", capital("{}: ogni vocaz."))),
    "es": ((r"m<'a>gica ", "m<'a>g. "), (r"Probabilidad ", "Prob. "), (r"(Tasa de \w+) cr<'i>ticos", r"\1 cr<'i>t."),
           (r"Protecci<'o>n frente a impactos cr<'i>ticos", "Prot. impactos cr<'i>t."),
           (r"Terapeucidad natural\+100", "Terapeucidad nat.+100"),
           (r"Dominio (?:de la|del) (\w)(.+ omnivocacional)", capital("{}"))),
}


def margins(script):
    """An instruction that puts a number on the stack is 3, 1 and the number."""
    script = bytearray(script)
    for places, old in ((ABILITIES, MARGINS), (TRAITS, ((5, 32, 18), (131, 32, 18)))):
        for at, number, new in zip(sum(places, ()), sum(old, ()), sum(MARGINS, ())):
            assert struct.unpack_from("<3I", script, at) == (3, 1, number), hex(at)
            struct.pack_into("<I", script, at + 8, new)
    return bytes(script)


def shorter(text, language):
    for old, new in SHORT[language]:
        text = re.sub(old, new, text)
    return text


def _records(data, tag):
    """The numbers of every record with this tag"""
    return [record["values"] for record in tagged(data)["records"] if record["tag"] == tag]


def names(data, table):
    """Which ones are traits is in the table of skills. The names keep their places in the file."""
    traits, parts = {values[0] for values in _records(table, 102) if values[4] != 1}, {}
    for part, old in archive(data)[1]:
        language = part[-6:-4]
        if language not in SHORT:
            continue
        start, size = struct.unpack_from("<2I", old, 4)
        rows = {values[0]: start + values[1] for values in _records(old, 103)}
        text = {skill: old[at:old.index(b"\0", at)].decode("ascii") for skill, at in rows.items()}
        moves, new = {rows[skill] for skill in rows.keys() - traits}, bytearray(old)
        for skill in rows.keys() & traits:
            name = shorter(text[skill], language)
            assert width(name) <= ROOM, name
            if name != text[skill]:
                at, length = rows[skill], len(text[skill])
                assert len(name) < length and at not in moves and at + length < start + size
                new[at:at + length] = name.encode("ascii").ljust(length, b"\0")
        parts[part] = bytes(new)
    assert len(parts) == len(SHORT)
    return repack(data, parts)


def apply(path, mod):
    rom = mod.ndspy.rom.NintendoDSRom.fromFile(str(path))
    rom.setFileByName(SCRIPT, margins(bytes(rom.getFileByName(SCRIPT))))
    rom.setFileByName(NAMES, names(bytes(rom.getFileByName(NAMES)), bytes(rom.getFileByName(SKILLS))))
    rom.saveToFile(str(path))


def others(path, mod):
    """Build 161: the same for the names of Original and Rebal., which are in files of their own, see difficulties.py"""
    rom = mod.ndspy.rom.NintendoDSRom.fromFile(str(path))
    for folder in ("water/o/", "water/r/"):
        name = folder + NAMES.rsplit("/", 1)[1]
        rom.setFileByName(name, names(bytes(rom.getFileByName(name)), bytes(rom.getFileByName(folder + SKILLS.rsplit("/", 1)[1]))))
    rom.saveToFile(str(path))
