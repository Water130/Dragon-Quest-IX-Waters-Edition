"""Build 149: fourteen new pictures in the spell lists, redrawn pixel by pixel.

The lists find a picture by the spell's name (history/actions67.py). There were 27 pictures. Seven of
the new ones take the place of an old one. The other seven are for spells that shared one, and go after
them in the same free space. The rest stay as they are (history/glyphs67.py)."""
import struct

PICTURES, LAST = 0x027AF400, 0x027AFFFC    # 50 bytes each, two pixels a byte
NAMES = 0x02791200    # The names' checksums in order, then a byte for each: the number of its picture
COUNT = 275
START = 0x02780000    # Where water/qmark.bin is in memory
OLD = range(12, 39)   # 0 to 11 are the vocations' abilities, 39 is Egg On
NEW = range(40, 47)

# Black, dark grey, grey, green, blue, light grey, red, orange, purple, yellow and white: the colours
# of the menu text, which the pictures share.
COLOURS = dict(k=1, d=2, m=4, g=5, b=7, l=8, r=9, o=11, p=12, y=13, w=15)
INDEX = {".": 0} | COLOURS

SPELLS = (    # The picture's number, the spells in English and French as the game writes them, and the picture
    (40, "Sizz, Sizzle, Inferno, Crame, Supercrame, Fournaise",
     "....k..... ...krk..k. .kkrrkkrk. krkrorkrrk krrrorrrok "
     "krooyoroyk kroywyoywk kroywwyywk .koywwwyk. ..kkkkkk.."),
    (46, "Crackle, Kacrack, Kacrackle, Superglace, M<'e>gaglace, Gigaglace",
     "kkkkkkkkk. kwbkwbbkwk kwbkwbbkbk kwbkwbbkbk .kbkwbbkwk "
     ".kwkwbbkk. ..kkwbbk.. ...kwbk... ....kwk... .....k...."),
    (17, "Whack, Thwack, Kathwack, Kill, Superkill, M<'e>gakill",
     "..kkkkkk.. .kwwwwwwk. kwwwwwwwwk kwkkwwkkwk kwkkwwkkwk "
     "kwwwkkwwwk .kwwwwwwk. ..kwkwkk.. ..kwkwkk.. ...kkkk..."),
    (20, "Squelch, Antipoison",
     "...kk..... ...kpk.... ..kpppk... .kpwpppk.. .kpwppppk. "
     "kpwpppkkk. kppppkkgkk kppppkgggk .kpppkkgkk ..kkkkkkk."),
    (41, "Tingle, Stimulation",
     "..kk...kk. .kyykkkyyk ..kyykyyk. ...kyyyk.. kkkyyyyyk. "
     "kyyyyykkk. .kkkykkgkk ..kykkgggk .kyk.kkgkk ..k...kkk."),
    (42, "Cock-a-doodle-doo, Cocorico",
     "...krkrk.. ..krrrrk.. ..kwwwwk.. ..kwkwwyyk k.kwwwwyk. "
     "wkkwwwrk.. wwkwwwrk.. kwwwwwwk.. .kwwwwk... ..kykyk..."),
    (21, "Zing, Kazing, Rappel, R<'e>surrection",
     "...kkkk... ..kyyyyk.. ...kkkk... kkk....kkk kwwkkkkwwk "
     "kwwwkkwwwk kwwwwwwwwk .kwwwwwwk. ..kwkkwk.. ...k..k..."),
    (43, "Kerplunk, Conjuration",
     "..kkkkkk.. .kyyyyyyk. ..kkkkkk.. ..krkkrk.. kkrrrrrrkk "
     "kwrwrrrrwk kwrrrrrrwk .kkrrrrkk. ...krrk... ....kk...."),
    (44, "Blunt, Ramollo",
     ".......kkk ......kllk .....kllwk ....kllwk. ...kllwk.. "
     "kkkkkkkkkk kykkoooook .kyykoook. kokykkok.. kkk.kkk..."),
    (27, "Fuddle, Kafuddle, Confusion, Superconfusion",
     "..kkkkkk.. .kppppppk. kppkkkkppk kpkppppkpk kpkpkkpkpk "
     "kpkpkppkpk kpkpkkkkpk .kkppppppk ...kkkkkk. .........."),
    (28, "Snooze, Kasnooze, Torpeur, M<'e>gatorpeur",
     "kkkkkk.... kwwwwk.... kkkwkk.... .kwkkkkk.. kwwwwkbbkk "
     "kkkkkkkbk. .....kbbk. .....kkkkk ......kbbk ......kkkk"),
    (31, "Fizzle, Antimagie",
     ".kkkkkkkk. kwwwwwwwwk kwrwwwwrwk kwwrwwrwwk kwwwrrwwwk "
     "kwwrwwrwwk kwrwwwwrwk kwwwwwwwwk .kkkwkkkk. ...kk....."),
    (32, "Dazzle, Illusion",
     ".......... ..kkkkkk.. .kwwwwwwk. kwwppppwwk kwpwkkpwpk "
     "kwpwkkpwpk kwwppppwwk .kwwwwwwk. ..kkkkkk.. .........."),
    (45, "Divine Intervention, Intervention divine",
     ".kkkkkk... kryyyyrk.. kywwwwgk.. kywkkwgk.. kpwkkwgk.. "
     "kpwkkkkkkk kppkoooook .kkkkoook. .....kok.. ......k..."),
)


def pack(picture):
    pixels = [INDEX[letter] for row in picture.split() for letter in row]
    assert len(pixels) == 100, picture
    return bytes(a | b << 4 for a, b in zip(pixels[::2], pixels[1::2]))


def checksum(name):
    value = 2166136261
    for letter in name.lower().encode("ascii"):
        value = (value ^ letter) * 16777619 & 0xFFFFFFFF
    return value


def apply(source, mod):
    rom = mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    data = bytearray(rom.getFileByName("water/qmark.bin"))
    at = NAMES - START
    names = struct.unpack_from(f"<{COUNT}I", data, at)
    assert list(names) == sorted(names)
    at += 4 * COUNT
    old = {name: number for name, number in zip(names, data[at:at + COUNT]) if number in OLD}
    assert PICTURES + 50 * NEW.stop <= LAST
    for number, spells, picture in SPELLS:
        place = PICTURES - START + 50 * number
        assert number in OLD or number in NEW and not any(data[place:place + 50]), number
        data[place:place + 50] = pack(picture)
        for spell in map(checksum, spells.split(", ")):
            assert spell in old, spells
            data[at + names.index(spell)] = number
            old[spell] = number
    # No other spell may still have one of the pictures that changed
    changed = {checksum(spell): number for number, spells, _ in SPELLS for spell in spells.split(", ")}
    assert changed == {name: number for name, number in old.items() if number in changed.values()}
    rom.setFileByName("water/qmark.bin", bytes(data))
    rom.saveToFile(str(source))
