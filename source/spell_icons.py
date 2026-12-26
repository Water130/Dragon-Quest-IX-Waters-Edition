"""Build 149: a picture for each spell effect in the spell lists, redrawn pixel by pixel.

The lists find a picture by the spell's name (history/actions67.py). There were 27 pictures. The new
ones take their places and nine more after them, in the same free space."""
import struct

PICTURES, LAST = 0x027AF400, 0x027AFFFC    # 50 bytes each, two pixels a byte
NAMES = 0x02791200    # The names' checksums in order, then a byte for each: the number of its picture
COUNT = 275
START = 0x02780000    # Where water/qmark.bin is in memory
OLD = range(12, 39)   # 0 to 11 are the vocations' abilities, 39 is Egg On
PLACES = (*OLD, *range(40, 49))

# Black, dark grey, grey, green, blue, light grey, red, orange, purple, yellow and white: the colours
# of the menu text, which the pictures share.
COLOURS = dict(k=1, d=2, m=4, g=5, b=7, l=8, r=9, o=11, p=12, y=13, w=15)
INDEX = {".": 0} | COLOURS

SPELLS = (    # The spells in English and French, as the game writes them, and their picture
    ("Frizz, Frizzle, Kafrizz, Kafrizzle, Flamme, Superflamme, M<'e>gaflamme, Gigaflamme",
     "......kk.. ....kkrk.. ..kkrrok.. .krroook.. krrooyyok. "
     "krooywyok. krooywyok. krrooyyok. .krroook.. ..kkkkk..."),
    ("Sizz, Sizzle, Inferno, Crame, Supercrame, Fournaise",
     "....k..... ...krk..k. .kkrrkkrk. krkrorkrrk krrrorrrok "
     "krooyoroyk kroywyoywk kroywwyywk .koywwwyk. ..kkkkkk.."),
    ("Crack, Crackle, Kacrack, Kacrackle, Glace, Superglace, M<'e>gaglace, Gigaglace",
     "kkkkkkkkk. kwbkwbbkwk kwbkwbbkbk kwbkwbbkbk .kbkwbbkwk "
     ".kwkwbbkk. ..kkwbbk.. ...kwbk... ....kwk... .....k...."),
    ("Zap, Zapple, Kazap, <'E>clair, Super<'e>clair, M<'e>ga<'e>clair",
     "....kkkkk. ...kyyyyk. ..kyywyk.. .kyywykkk. .kyyyyyyk. "
     "..kkkywk.. ...kywk... ..kywk.... ..kyk..... ..kk......"),
    ("Zam, Zammle, Kazam, <'E>lec, Super<'e>lec, M<'e>ga<'e>lec",
     "...kkkk... .kkppppkk. .kppkkppk. kppkpwkppk kpkpkkpkpk "
     "kpkpkppkpk kppkkkkppk .kpppppkk. .kkppppk.. ...kkkk..."),
    ("Kazammle, Giga<'e>lec",
     "...kkkkkk. .kkpppkwk. .kppkkwwk. kppkkwwkkk kpkpwwwwwk "
     "kpkpkkwwkk kppkkwwkpk .kppkwkkk. .kkpwkpk.. ...kkkk..."),
    ("Woosh, Swoosh, Kaswoosh, Kaswooshle, Bazoom, Emerald Gale, "
     "Tornade, Supertornade, M<'e>gatornade, Gigatornade, Propulsort, Ultratornade, Vent <'e>meraude",
     ".kkkkkkkk. kgwwwwwwgk kwggggggwk .kkwwwwkk. ..kggggwk. "
     "...kwwgk.. ..kgggk... ...kwgk... ....kgk... .....k...."),
    ("Bang, Boom, Kaboom, Kaboomle, Superbang, M<'e>gabang, Gigabang",
     "k...kk...k kokkookkok .kooyyook. .koywwyok. kooywwyyok "
     "kooywwyyok .koywwyok. .kooyyook. kokkookkok k...kk...k"),
    ("Meteor Shower, Meteor, Pluie de m<'e>t<'e>orites, M<'e>t<'e>ore",
     ".......kkk .....kkook ....koyork ...koyork. .kkkoork.. "
     "kloookk... klmloork.. kmlmlok... kmmlmk.... .kkkk....."),
    ("Whack, Thwack, Kathwack, Kill, Superkill, M<'e>gakill",
     "..kkkkkk.. .kwwwwwwk. kwwwwwwwwk kwkkwwkkwk kwkkwwkkwk "
     "kwwwkkwwwk .kwwwwwwk. ..kwkwkk.. ..kwkwkk.. ...kkkk..."),
    ("Kamikazee, Kamikaze",
     "......kkk. .....kywyk ....kk.yk. ..kkmkk... .kmmmmmk.. "
     "kmwwmmmmk. kmwmmmmmk. kmmmmmmmk. .kmmmmmk.. ..kkkkk..."),
    ("Magic Burst, Explosion magique",
     "....kk.... k..kbbk..k kbkbwwbkbk .kbwwwwbk. kbwwwwwwbk "
     "kbwwwwwwbk .kbwwwwbk. kbkbwwbkbk k..kbbk..k ....kk...."),
    ("Heal, Midheal, Moreheal, Fullheal, Multiheal, Omniheal, "
     "Premiers secours, Soins partiels, Soins avanc<'e>s, Soins complets, Multisoin, Omnisoin",
     "...kkkk... ...kggk... ...kwgk... kkkkwgkkkk kgwwwggggk "
     "kggggggggk kkkkggkkkk ...kggk... ...kggk... ...kkkk..."),
    ("Squelch, Antipoison",
     "...kk..... ...kpk.... ..kpppk... .kpwpppk.. .kpwppppk. "
     "kpwpppkkk. kppppkkgkk kppppkgggk .kpppkkgkk ..kkkkkkk."),
    ("Tingle, Stimulation",
     "..kk...kk. .kyykkkyyk ..kyykyyk. ...kyyyk.. kkkyyyyyk. "
     "kyyyyykkk. .kkkykkgkk ..kykkgggk .kyk.kkgkk ..k...kkk."),
    ("Cock-a-doodle-doo, Cocorico",
     "...krkrk.. ..krrrrk.. ..kwwwwk.. ..kwkwwyyk k.kwwwwyk. "
     "wkkwwwrk.. wwkwwwrk.. kwwwwwwk.. .kwwwwk... ..kykyk..."),
    ("Zing, Kazing, Rappel, R<'e>surrection",
     "...kkkk... ..kyyyyk.. ...kkkk... kkk....kkk kwwkkkkwwk "
     "kwwwkkwwwk kwwwwwwwwk .kwwwwwwk. ..kwkkwk.. ...k..k..."),
    ("Kerplunk, Conjuration",
     "..kkkkkk.. .kyyyyyyk. ..kkkkkk.. ..krkkrk.. kkrrrrrrkk "
     "kwrwrrrrwk kwrrrrrrwk .kkrrrrkk. ...krrk... ....kk...."),
    ("Buff, Kabuff, Protection, M<'e>gaprotection",
     "kkkkkkkkk. klwwllllk. klooooomk. klooyyomk. klooyyomk. "
     "klooookmk. .klookbk.. .kllkbbbk. ..kkbbbbbk ...kkkkkkk"),
    ("Accelerate, Acceleratle, Acc<'e>l<'e>ro, Superacc<'e>l<'e>ro",
     "......kkk. ..kkkkwwwk .kwwwwwwlk kwwwwwwlk. .kkkwwwlk. "
     ".kwwwwkk.. ..kkwkbk.. ..kwkbbbk. ...kbbbbbk ...kkkkkkk"),
    ("Oomph, D<'e>cuplo",
     ".......kkk ......kllk .....kllwk ....kllwk. ...kllwk.. "
     "kkkllwk... kykwwkbk.. .kyykbbbk. kokkbbbbbk kkkkkkkkkk"),
    ("Sap, Kasap, Alt<'e>ration, M<'e>galt<'e>ration",
     "kkkkkkkkk. klwwllllk. klooooomk. klooyyomk. klooyyomk. "
     "klokkkkkkk .klkoooook .kllkoook. ..kllkok.. ...kkkk..."),
    ("Decelerate, Deceleratle, D<'e>c<'e>l<'e>ro, Superd<'e>c<'e>l<'e>ro",
     "......kkk. ..kkkkwwwk .kwwwwwwlk kwwwwwwlk. .kkkwwwlk. "
     ".kwkkkkkkk ..kkoooook ..kwkoook. ...kkkok.. ......k..."),
    ("Blunt, Ramollo",
     ".......kkk ......kllk .....kllwk ....kllwk. ...kllwk.. "
     "kkkkkkkkkk kykkoooook .kyykoook. kokykkok.. kkk.kkk..."),
    ("Fuddle, Kafuddle, Confusion, Superconfusion",
     "..kkkkkk.. .kppppppk. kppkkkkppk kpkppppkpk kpkpkkpkpk "
     "kpkpkppkpk kpkpkkkkpk .kkppppppk ...kkkkkk. .........."),
    ("Snooze, Kasnooze, Torpeur, M<'e>gatorpeur",
     "kkkkkk.... kwwwwk.... kkkwkk.... .kwkkkkk.. kwwwwkbbkk "
     "kkkkkkkbk. .....kbbk. .....kkkkk ......kbbk ......kkkk"),
    ("Fizzle, Antimagie",
     ".kkkkkkkk. kwwwwwwwwk kwrwwwwrwk kwwrwwrwwk kwwwrrwwwk "
     "kwwrwwrwwk kwrwwwwrwk kwwwwwwwwk .kkkwkkkk. ...kk....."),
    ("Dazzle, Illusion",
     ".......... ..kkkkkk.. .kwwwwwwk. kwwppppwwk kwpwkkpwpk "
     "kwpwkkpwpk kwwppppwwk .kwwwwwwk. ..kkkkkk.. .........."),
    ("Bounce, R<'e>flexion",
     "...kkkk... ..kbbbbk.. .kbkkkkbk. kbkwwkkkbk kbkwkkkkbk "
     "kbkkkkkkbk kbkkkkwkbk .kbkkkkbk. ..kbbbbk.. ...kkkk..."),
    ("Magic Barrier, Spell Checker, Barri<`e>re magique, Sortall<`e>ge",
     ".kkkkkkkk. kbbbbbbbbk kbbryygbbk kbrkwwkgbk kbpwkkwgbk "
     "kbpkwwkgbk .kbppbbbk. .kbbbbbbk. ..kbbbbk.. ...kkkk..."),
    ("Insulate, Insulatle, Isolation, Superisolation",
     ".kkkkkkkk. kbbbbbbbbk kbbwwwwbbk kbwkkkkwbk kbwkwwkwbk "
     "kbwkkwkwbk .kbwwkwbk. .kbbbbbbk. ..kbbbbk.. ...kkkk..."),
    ("Divine Intervention, Intervention divine",
     ".kkkkkk... kryyyyrk.. kywwwwgk.. kywkkwgk.. kpwkkwgk.. "
     "kpwkkkkkkk kppkoooook .kkkkoook. .....kok.. ......k..."),
    ("Zoom, T<'e>l<'e>portation",
     ".......kk. .......kyk ......kyyk .....kyylk ..k.kyllwk "
     ".kykylwllk kyykyllwlk kbyykwllk. kyykkkkk.. .kk......."),
    ("Evac, <'E>vac<1>",
     ".kkkkkk... .kooookk.. .kokkkgkk. .kokkkggk. .koggggggk "
     ".kokkkggk. .kokkkgkk. .kooookk.. .kkkkkk... .........."),
    ("Safe Passage, Passage s<^u>r",
     ".kkkkk.... .koyok.... .koook.... .koook.... .koookkkk. "
     ".kooooook. .kooooook. .kkkkkkkk. .kyykkyyk. .kkkkkkkk."),
    ("Tick-tock, Tic-tac",
     "...kkkk... .kkyyyykk. .kywwkwyk. kywwwkwwyk kywwwkwwyk "
     "kywwwkkkyk kywwwwwwyk .kywwwwyk. .kkyyyykk. ...kkkk..."),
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
    assert len(PLACES) == len(SPELLS) and PICTURES + 50 * (PLACES[-1] + 1) <= LAST
    done = set()
    for number, (spells, picture) in zip(PLACES, SPELLS):
        place = PICTURES - START + 50 * number
        assert any(data[place:place + 50]) == (number in OLD), number
        data[place:place + 50] = pack(picture)
        for spell in spells.split(", "):
            name = checksum(spell)
            assert name in old and name not in done, spell
            done.add(name)
            data[at + names.index(name)] = number
    assert done == set(old)
    rom.setFileByName("water/qmark.bin", bytes(data))
    rom.saveToFile(str(source))
