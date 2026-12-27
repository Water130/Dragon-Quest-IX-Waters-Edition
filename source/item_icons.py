"""Build 149: item pictures in the item lists, redrawn pixel by pixel.

The lists have room for 10x10 pixels, and build_v64.py shrank the 24x24 pictures of the item screen to
that. These are drawn at 10x10 instead, after the same pictures."""
PICTURES = 0x0279CE88    # 50 bytes each, two pixels a byte
START = 0x02780000       # Where water/qmark.bin is in memory

# Black, dark grey, grey, green, blue, light grey, red, orange, purple, yellow and white: the colours
# of the menu text, which the pictures share.
COLOURS = dict(k=1, d=2, m=4, g=5, b=7, l=8, r=9, o=11, p=12, y=13, w=15)
INDEX = {".": 0} | COLOURS

ITEMS = {    # By the number of the picture
    # Medicinal herb
    777: (".kk...kk.. kggk.kggk. kgggkgggk. .kggkggkk. kgkgggkggk "
          "kggkgkgggk .kkkkkkggk .kyooykkk. .kooook... ..kkkk...."),
    # Strong medicine
    778: (".kk.kkk... kggkgggkk. .kgggkgggk kkggkgggk. kykgggkggk "
          "kyykyyykgk .kyyooyyk. krkoyyook. kyrkkkkk.. .kk......."),
    # Special medicine
    779: ("...kk.kk.. .kkggkggk. kggkgggkgk .kggkggggk kkgggkggkk "
          "kwwwwwwwwk klyllkmymk kllylkymmk klyllkmymk .kkkkkkkk."),
    # Antidotal herb
    781: ("..kk.kkk.. .kggkgggk. kgggggkggk .kwggggwk. ..kooookk. "
          ".kllllook. klwwllkook klwlllkok. kllllmmkok .kkkkkkkk."),
    # Moonwort bulb
    784: ("......kk.. ....kkgkgk ...kggkggk ...kgggkgk ...kkgggk. "
          "..kkggkggk .kllkkkkk. klwwlk.... klwllk.... .kkkk....."),
    # Yggdrasil leaf
    790: ("........kk ...kkkkkok .kkggggok. kggggkggk. .kkkggkggk "
          "..kgggkggk .kgggkkggk .kggk..kgk kggk....k. .kk......."),
    # Yggdrasil dew
    791: ("........kk .......kyk ......kyok ....kkyok. ...kwbkk.. "
          "..kwbbbk.. .kwbbbk... kwbbbk.... kwwbk..... .kkk......"),
    # Magic water
    792: ("....kk.... ...kbbk... ....kk.... ...kwwk... ..kbbbbk.. "
          ".kwwbbbbk. .kbbbbbbk. .klwwwwlk. ..kbbbbk.. ...kkkk..."),
    # Holy water
    795: ("........kk .......kbk ......kbk. ....kkbk.. ..kkbbbk.. "
          "kkbwwbbk.. kbwwbbk... .kbbbbk... ..kbbk.... ...kk....."),
    # Chimaera wing
    796: (".......kk. .......kyk ......kyyk .....kyylk ..k.kyllwk "
          ".kykylwllk kyykyllwlk kbyykwllk. kyykkkkk.. .kk......."),
    # Seed of life
    821: (".....kkkk. ...kkoooyk ..kookkyok .kokkkyook .kokykyook "
          "kokkkyoook kokkyoook. kokyooook. kyoooook.. .kkkkkk..."),
    # Mini medal
    816: ("...kkkk... ..kyyyyk.. .kyywwyyk. kyyywwyyok kwwwwwwwwk "
          "kyywwwwyok kyywwwwyok .kwwyywwk. ..kyyook.. ...kkkk..."),
}


def pack(picture):
    pixels = [INDEX[letter] for row in picture.split() for letter in row]
    assert len(pixels) == 100, picture
    return bytes(a | b << 4 for a, b in zip(pixels[::2], pixels[1::2]))


def apply(source, mod):
    rom = mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    data = bytearray(rom.getFileByName("water/qmark.bin"))
    for number, picture in ITEMS.items():
        at = PICTURES - START + 50 * number
        new = pack(picture)
        assert any(data[at:at + 50]) and data[at:at + 50] != new, number
        data[at:at + 50] = new
    rom.setFileByName("water/qmark.bin", bytes(data))
    rom.saveToFile(str(source))
