"""Build 149: the blue numbers of spell and ability descriptions, in plain words and centred on the
fourth and last line.

They used to follow the description on the same line, so they broke over two lines or sat somewhere
else in every description."""
import re
import struct

import formats

FILE, LANGUAGES = "data/prm/actexp.gp2", ("en", "fr")
LINE, WIDEST, LAST = 116, 114, 4    # A line breaks at 116 pixels, blue text can fill 114, and the window has four
BLUE = re.compile(r"(?s)(.*?)[ \n]+(<PLTT=7>.*<PLTT=15>)$")

# How far every letter of the menu font moves the next one. All the others move it by 5 pixels.
WIDTHS = {letter: width for width, letters in (
    (2, "l ! . <1> i"), (3, "<,> j ( )"), (4, "- 1 <:i> <^i> I f r t"),
    (6, "+ B D G M O T U W Y m w"), (7, "Q"), (8, "<oe>"), (9, "<%>")) for letter in letters.split()}
WIDTHS[" "] = 3

# The middle of the window, counted from where its text starts. In the field menu it's 2.5 pixels
# further along, so what both menus show goes halfway: Heal, Midheal, Moreheal, Multiheal, Zing, Omniheal.
MIDDLE, MIDDLE_BOTH, BOTH = 56, 57, (30, 31, 32, 34, 38, 784)

# Lowest and highest chance of the spells and abilities that said "Rate", from their action records
CHANCES = {number: chance for chance, numbers in (
    ("50-75", (38, 62, 84, 155)), ("50-100", (24, 25, 51, 53, 159)),
    ("75-100", (26, 43, 44, 47, 48, 50, 52, 54, 58, 59, 81))) for number in numbers}
HEAL, GIVE_HP, GIVE_MP = (30, 31, 32, 34), 183, 184
COUPS_DE_GRACE = range(505, 531)    # Not in these lists

# Magical Might and Magical Mending, "Mag." is too wide for more than half of them. The French game
# calls them "Puiss. magique" and "Soins magiques".
STATS = {"en": {"MMig": "M. Might", "MMend": "M. Mend", "Str": "Strength", "Deft": "Deftness",
                "MMig+MMend": "M. Might+M. Mend", "Deft+MMig": "Deft+M. Might", "Str+MMig": "Str+M. Might",
                "Str+Agi+Def": "Str+Agi+Deft"},
         "fr": {"PMag": "Puiss. mag.", "PSoin": "Soins mag.", "PMag+PSoin": "Puiss.+Soins",
                "Adr+PMag": "Adr+Puiss.", "Force+PMag": "For+Puiss.", "Force+Agi": "For+Agi", "Force+Adr": "For+Adr"}}

# The old words and the new ones. {0}, {1} are the parts in brackets, {stat} is the second one by its name in STATS
NEW = {"en": (
    (r"Rate (.+)", "{chance}<%> chance ({stat})"),
    (r"(\d+) pct Target HP", "Takes {0}<%> of HP left"),
    (r"MP <x>1\.5", "1.5 dmg per MP left"),
    (r"Atk crit", "Critical hit or miss"),
    (r"(Atk <x>1\.0) (1-2) vs metals", "{0}<,> metals {1} dmg"),
    (r"(Atk <x>[\d.-]+) <x>([\d-]+)", "{1} hits<,> {0}"),
    (r"Fixed (75|85)", "Heals about {0} HP"),
    (r"Fixed (999)", "Heals {0} HP"),
), "fr": (
    (r"Taux (.+)", "R<'e>ussite {chance}<%> ({stat})"),
    (r"(\d+) pct PV cible", "-{0}<%> des PV restants"),
    (r"PM <x>1\.5", "1.5 d<'e>g. par PM restant"),
    (r"Atq crit", "Coup critique ou rat<'e>"),
    (r"(Atq <x>1\.0) (1-2) vs m<'e>taux", "{0}<,> m<'e>taux {1} d<'e>g."),
    (r"(Atq <x>[\d.-]+) <x>([\d-]+)", "{1} coups<,> {0}"),
    (r"Fixe (75|85)", "Redonne environ {0} PV"),
    (r"Fixe (999)", "Redonne {0} PV"),
)}
RANGE = re.compile(r"([A-Za-z+]+) (\d+-\d+)")
AMOUNTS = {"en": ("{1} dmg ({stat})", "Heals {1} HP ({stat})", "Gives {1} HP ({stat})", "Gives {1} MP ({stat})"),
           "fr": ("{1} d<'e>g. ({stat})", "Redonne {1} PV ({stat})", "Donne {1} PV ({stat})", "Donne {1} PM ({stat})")}
# Propeller Blade's gust does (level + 5) x 0.8 to 1.0, up to 100. Crosscutter Throw hits for 0.8, then the
# crossing adds 0.1 for every enemy. Miracle Moon divides 4 by the number of enemies plus 1. Have a Ball
# takes Attack or 7/8 Charm + 2/8 Deftness, whichever is higher.
PROPELLER_BLADE, CROSSCUTTER_THROW, NEEDLE_SHOT, MIRACLE_MOON, HAVE_A_BALL = 97, 121, 130, 145, 804
OWN = {"en": {
    PROPELLER_BLADE: "Atk <x>1.0 + 5-100 dmg (Lv)",
    CROSSCUTTER_THROW: "Atk <x>0.8 + <x>0.1 per enemy",
    NEEDLE_SHOT: "1 dmg<,> 13<%> insta-kill",
    MIRACLE_MOON: "Atk <x>2.0-0.5 (1-7 enemies)",
    HAVE_A_BALL: "Atk or Charm <x>0.38 <x>6-8",
}, "fr": {
    PROPELLER_BLADE: "Atq <x>1.0 + 5-100 d<'e>g. (Niv)",
    CROSSCUTTER_THROW: "Atq <x>0.8 + <x>0.1 par ennemi",
    NEEDLE_SHOT: "1 d<'e>g.<,> 13<%> mort instant.",
    MIRACLE_MOON: "Atq <x>2.0-0.5 (1-7 ennemis)",
    HAVE_A_BALL: "Atq ou Charme <x>0.38 <x>6-8",
}}

LETTER = re.compile(r"<PLTT=\d+>|<[^>]*>|.", re.S)


def width(text):
    return sum(0 if letter.startswith("<PLTT") else WIDTHS.get(letter, 5) for letter in LETTER.findall(text))


def lines(text):
    """The lines the game breaks this into, between words or after a hyphen."""
    done = []
    for paragraph in text.split("\n"):
        line = ""
        for part in re.findall(r" ?[^ -]*-| ?[^ -]+", paragraph):
            if line and width(line + part) >= LINE:
                done.append(line)
                line = part.lstrip(" ")
            else:
                line += part
        done.append(line)
    return done


def full_lines(text):
    """With a real line break after every full line. The game counts the space there too, and makes the
    whole window wider when a list opens with a description like that."""
    for line in lines(text):
        if width(line) == LINE - 1:
            text = text.replace(line + " ", line + "\n")
    return text


def space(pixels):
    """Room before the blue text. A space is 3 pixels, a full stop in the see-through colour is 2."""
    stops = pixels * 2 % 3
    if pixels < 2 * stops:
        return ""
    return " " * ((pixels - 2 * stops) // 3) + ("<PLTT=0>" + "." * stops if stops else "")


def reworded(number, text, lang):
    """The blue text in plain words. What was clear already stays."""
    if number in OWN[lang]:
        return OWN[lang][number]
    stats, found = STATS[lang], RANGE.fullmatch(text)
    if found:
        new = AMOUNTS[lang][1 if number in HEAL else 2 if number == GIVE_HP else 3 if number == GIVE_MP else 0]
        if text.startswith(("Str+Agi+Def ", "MMig+MMend ", "Deft+MMig ")):    # No room for more
            new = "{1} ({stat})"
        return new.format(*found.groups(), stat=stats.get(found[1], found[1]))
    for old, new in NEW[lang]:
        found = re.fullmatch(old, text)
        if found:
            stat = found[1] if found.groups() else ""
            return new.format(*found.groups(), stat=stats.get(stat, stat), chance=CHANCES.get(number))
    return text


def last_line(number, text, lang):
    found = BLUE.match(text)
    if not found:
        return text if number in COUPS_DE_GRACE else full_lines(text)
    words, numbers = found.groups()
    numbers = f"<PLTT=7>{reworded(number, numbers[8:-9], lang)}<PLTT=15>"
    if width(numbers) - 1 > WIDEST:
        numbers = numbers.replace(" mag.", "")
    above, wide = len(lines(words)), width(numbers) - 1    # Without the gap after the last letter
    assert above < LAST and wide <= WIDEST and "None" not in numbers, text
    indent = round((MIDDLE_BOTH if number in BOTH else MIDDLE) - (wide - 1) / 2)
    return full_lines(words) + "\n" * (LAST - above) + space(indent) + numbers


def change(data, rewrite):
    """The table of one language: number and place of every description, then the text. rewrite gets the number and the old text."""
    header = formats.u32(data)
    count = header & 4095
    start = 4 + 8 * count
    assert header >> 12 == len(data) - start
    index, text, places = bytearray(), bytearray(), {}
    for at in range(4, start, 8):
        number, place = struct.unpack_from("<II", data, at)
        old = data[start + place:data.index(0, start + place)]
        new = rewrite(number, old.decode("ascii")).encode("ascii") + b"\0"
        if new not in places:
            places[new] = len(text)
            text += new
        index += struct.pack("<II", number, places[new])
    text += bytes(-len(text) % 4)
    return struct.pack("<I", count | len(text) << 12) + bytes(index) + bytes(text)


def repack(archive, files):
    """The archive with these files changed. All of them are stored without compression already."""
    count, = struct.unpack_from("<H", archive, 4)
    count &= 4095
    names, start = (4 * at for at in struct.unpack_from("<HH", archive, 8))
    index, area = bytearray(), bytearray()
    for i, (name, _) in enumerate(formats.archive(archive)[1]):
        check, place, size = struct.unpack_from("<III", archive, 24 + 12 * i)
        at = start + 4 * (place & 0xFFFFFF)
        part = archive[at:at + (size & 0xFFFFFF)]
        if name in files:
            assert not part[0] & 7, name
            part = struct.pack("<I", len(files[name]) << 3) + files[name]
        index += struct.pack("<III", check, len(area) // 4 | place & 0xFF000000, len(part) | size & 0xFF000000)
        area += part + bytes(-len(part) % 4)
    header = bytearray(archive[:24])
    flags = formats.u32(archive, 16) & 0xF0000000
    struct.pack_into("<I", header, 16, flags | len(area) // 4)
    return bytes(header) + bytes(index) + archive[names:start] + bytes(area)


def without_stops(number, text):
    """In battle, what's behind the window shows through the full stops from space(). One space instead of them moves the
    blue text by a pixel at most."""
    return re.sub(r"<PLTT=0>\.\.?(?=<PLTT=7>)", " ", text)


def write(source, mod, rewrites):
    """rewrites has a function for change() for every language"""
    rom = mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    archive = rom.getFileByName(FILE)
    tables = dict(formats.archive(archive)[1])
    files = {f"actexp_{lang}.nat": change(bytes(tables[f"actexp_{lang}.nat"]), rewrite) for lang, rewrite in rewrites.items()}
    new = repack(archive, files)
    after = dict(formats.archive(new)[1])
    assert after == tables | files
    rom.setFileByName(FILE, new)
    rom.saveToFile(str(source))


def apply(source, mod):
    write(source, mod, {lang: lambda number, text, lang=lang: last_line(number, text, lang) for lang in LANGUAGES})


def apply161(source, mod):
    write(source, mod, dict.fromkeys(("en", "fr", "de", "it", "es"), without_stops))
