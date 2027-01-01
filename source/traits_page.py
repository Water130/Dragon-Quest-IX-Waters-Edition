"""Build 160: the Traits page of Attributes has the margins of the Abilities page.

The game's menu script places the names of both pages. Traits had them right against the frame and the middle line.
There's less room with the new margins, so long names have a shorter form here. Only this page and Abilities use
sta_skl.gp2, the skill page and the messages have the full names in other files.

Build 161 puts a trait's plus at the number, after a space, and adds how much the critical rates go up. That makes
names longer than they were, so each file's block of names is written new.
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


# A few names are too wide with the space of Build 161, so their word is short too
SHORT161 = {"en": ((r"Mag\. Mending", "Mag. Mend."),),
            "fr": ((r"Tx (\w)(\w+ critiques)", capital("{}")),),
            "es": ((r"Terapeucidad natural", "Terapeucidad nat."),
                   (r"PV m<'a>ximos naturales", "PV m<'a>x. naturales"),
                   (r"Tasa de (\w)(\w+) cr<'i>t\.", capital("{} cr<'i>ticos")))}
CRITICAL = 3, 17         # What a skill raises: critical hits or spells. Its number is in percentage points
PERCENT = {"fr": "<%>"}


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


def spaced(text, language):
    for old, new in SHORT161.get(language, ()):
        text = re.sub(old, new, text)
    return re.sub(r" ?\+ ?(?=\d)", " +", text)


def names161(data, table):
    """The traits get a space before the plus, critical rates their percentage. The other names stay as they are."""
    traits, parts = {values[0] for values in _records(table, 102) if values[4] != 1}, {}
    for part, old in archive(data)[1]:
        language = part[-6:-4]
        if language not in SHORT:
            continue
        start, size, count = struct.unpack_from("<3I", old, 4)
        records = tagged(old)["records"]
        # Every value of type 0 is a place in the block: the names, and the file's date and number
        places = [(record["offset"] + 4 + 4 * i, value) for record in records
                  for i, value in enumerate(record["values"]) if not int(record["types"], 16) >> 2 * i & 3]
        used = {value for _, value in places}
        rows = {values[0]: values[1] for values in _records(old, 103)}
        others = {rows[skill] for skill in rows.keys() - traits}
        ours = {rows[skill] for skill in rows.keys() & traits}
        # Skills that share a name can have different rates, so each rate gets its own one
        rates = {values[0]: values[5] for values in _records(table, 102) if values[4] in CRITICAL}
        rated = {}
        for skill, rate in rates.items():
            rated.setdefault(rows[skill], set()).add(rate)
        names_at = {record["offset"] + 8: rates[record["values"][0]] for record in records
                    if record["tag"] == 103 and record["values"][0] in rates}
        block, moved, at, kept, added = bytearray(), {}, 0, 0, 0
        for string in old[start:start + size].split(b"\0")[:-1]:
            # Build 160 left zeros behind the names it made shorter
            if string or at in used:
                text = string.decode("ascii")
                name = spaced(text, language) if at in ours else text
                versions = {None: name}
                if at in rated and "<u_arrow>" in name:     # Not Critical Crazy
                    versions = {rate: f"{name} ({rate}{PERCENT.get(language, '%')})" for rate in sorted(rated[at])}
                for rate, name in versions.items():
                    assert at not in ours or width(name) <= ROOM, name
                    assert name == text or at not in others, name
                    moved[at, rate] = len(block)
                    block += name.encode("ascii") + b"\0"
                kept += 1
                added += len(versions) - 1
            at += len(string) + 1
        assert kept == count
        head = bytearray(old[:start])
        struct.pack_into("<2I", head, 8, len(block), count + added)
        for place, value in places:
            rate = names_at.get(place)
            struct.pack_into("<I", head, place, moved[value, rate if (value, rate) in moved else None])
        new = head + block
        parts[part] = bytes(new + b"\xff" * (-len(new) % 16))
    assert len(parts) == len(SHORT)
    return repack(data, parts)


def apply161(path, mod):
    rom = mod.ndspy.rom.NintendoDSRom.fromFile(str(path))
    rom.setFileByName(NAMES, names161(bytes(rom.getFileByName(NAMES)), bytes(rom.getFileByName(SKILLS))))
    rom.saveToFile(str(path))


def apply(path, mod):
    rom = mod.ndspy.rom.NintendoDSRom.fromFile(str(path))
    rom.setFileByName(SCRIPT, margins(bytes(rom.getFileByName(SCRIPT))))
    rom.setFileByName(NAMES, names(bytes(rom.getFileByName(NAMES)), bytes(rom.getFileByName(SKILLS))))
    rom.saveToFile(str(path))


def others(path, mod):
    """Build 162: the same for the names of Original and Rebal., which are in files of their own, see difficulties.py"""
    rom = mod.ndspy.rom.NintendoDSRom.fromFile(str(path))
    for folder in ("water/o/", "water/r/"):
        name = folder + NAMES.rsplit("/", 1)[1]
        table = bytes(rom.getFileByName(folder + SKILLS.rsplit("/", 1)[1]))
        rom.setFileByName(name, names161(names(bytes(rom.getFileByName(name)), table), table))
    rom.saveToFile(str(path))
