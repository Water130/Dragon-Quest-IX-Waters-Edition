"""Builds 149 and 150: item pictures in the item lists, redrawn pixel by pixel. Build 149 has the first
twelve, Build 150 all the others.

The lists have room for 10x10 pixels, and build_v64.py shrank the 24x24 pictures of the item screen to
that. These are drawn at 10x10 instead, after the same pictures."""
PICTURES = 0x0279CE88    # 50 bytes each, two pixels a byte
START = 0x02780000       # Where water/qmark.bin is in memory

# Black, dark grey, grey, green, blue, light grey, red, orange, purple, yellow and white: the colours
# of the menu text, which the pictures share.
COLOURS = dict(k=1, d=2, m=4, g=5, b=7, l=8, r=9, o=11, p=12, y=13, w=15)
INDEX = {".": 0} | COLOURS

FIRST = {    # Build 149, by the number of the picture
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



# Build 150. Things that only differ in colour share one drawing here, so they take up the same space.
# Each capital letter stands for one of the colours after the number.
SHARED = [
    (("...kkkk... ..kAAABk.. .kAACCABk. kACAAACAAk "
      "kACAAACAAk kAAACCAAAk kAACAAACAk .kAACCAAk. ..kAAABk.. ...kkkk..."), {
        813: "oyr",    # Gleeban groat
        814: "lwm",    # Gleeban guinea
        815: "ywo",    # Gleeban gold piece
    }),
    (("..kk.kk... .kAAkAAkk. .kAkAkABBk ..kAAABCBk "
      ".kBCBABBBk kBBCBBABk. kDBBCBAk.. kEDBBBk... .kDBkk.... ..kk......"), {
        937: "rgylm",    # Bonzer Boomeranging
        938: "rpylm",    # Better Boomeranging
        939: "roylm",    # Basic Boomeranging
    }),
    (("...kkkkk.. ..kAAAAAk. .kAAAAkBBk .kCACAkBBk "
      ".kCCCAkBBk kAACAAkBBk kAAAAkBBk. kAAAAkCCk. kCACAkkk.. .kkkk....."), {
        940: "yoo",    # Teeny sanguini scarf
        941: "rrw",    # Pink sanguini scarf
        942: "ggy",    # Genie sanguini scarf
    }),
    (("...kkkk... ..kAAAAk.. .kABBAAAk. .kABAAAAk. "
      "kAAAAAAAAk kAkAAAAkAk kAkCAACkAk .k.kAAk.k. ..kAAAAk.. ..kkkkkk.."), {
        977: "rwd",    # Red orb
        978: "bwd",    # Blue orb
        979: "ywd",    # Yellow orb
        980: "gwd",    # Green orb
        981: "pwd",    # Purple orb
        982: "lwd",    # Silver orb
    }),
    (("..kk...... .kAAk..... kAABBkk... kABBCCDk.. "
      ".kEBCCABk. ..kDDAABBk .kDDkBBEBk kDDkDkEBEk kDkkDkkBBk .k..k..kk."), {
        997: "wwyrl",    # Warrior’s Workbook
        998: "wwygl",    # Priest’s Primer
        999: "lbypm",    # Mage’s Manual
        1000: "oolrr",    # Martial Artist’s Manual
        1001: "lmypd",    # Thief’s Theory
        1002: "wylpo",    # Minstrel’s Manual
        1003: "yoygd",    # Gladiator’s Guide
        1004: "wlyom",    # Paladin’s Primer
        1005: "wwobl",    # Armamentalist’s Album
        1006: "wylgo",    # Ranger’s Revelations
        1007: "wlybb",    # Sage’s Scripture
        1008: "yyoro",    # Luminary’s Lore
    }),
    ((".......... ....kk.... .k.kAAk.k. kAkBAAAkAk "
      ".kABAAAAk. kAAAABAACk kABAAAACCk .kCCCCCCk. kAkkkkkAk. .k.....k.."), {
        838: "oyd",    # Cowpat
        839: "ywg",    # Horse manure
    }),
]

# The books: the label on the left, the pages below and the binding on the right are the same on all of
# them. Only the cover and what is on it change.
BOOKS = {
    983: ("o", "..k.. ..k.. ..k.. ..k.. .kkk. ..k.."),    # Swordcraft in Summary
    984: ("m", "..k.. .kkk. ..k.. ..kk. ..k.k ..k.."),    # Clear Spear Theory
    985: ("o", "...k. ..kk. .kkk. .kkk. .kkkk ..k.."),    # Knifing Know-How
    986: ("b", ".kkk. k...k kk..k ..kk. ..k.. ..k.."),    # Wands and Beyond
    987: ("p", ".kkk. k...k ...kk .kk.. k.... .kkkk"),    # Working with Whips
    988: ("r", ".k... .k... ..k.. ..k.. ...k. ...k."),    # Staff Studies
    989: ("y", "..k.k k.k.k k.k.k kkkkk .kkkk ..kk."),    # The Core of the Claw
    990: ("r", ".kk.. .kkk. .kkkk .kkk. .kk.. .k..."),    # Further Fanmanship
    991: ("g", ".k... .k.kk kkkkk .k.kk .k... .k..."),    # Advanced Axecraft
    992: ("m", "..k.. kkkkk kkkkk ..k.. ..k.. ..k.."),    # Hardcore Hammering
    993: ("g", "...kk ..kk. .kk.. .kk.. ..kk. ...kk"),    # The Boomerang Bible
    994: ("b", "..kk. .k.d. kkkkk .k.d. ..kk. ....."),    # Archery for the Adept
    995: ("o", "..kk. .k.kk k.k.k kk.kk kkkkk .kkk."),    # Fearsome Fisticuffing
    996: ("y", "kk.kk kkkkk kkkkk kkkkk .kkk. ..k.."),    # Secrets of the Shield
}

OTHERS = {
    # Superior medicine
    780: ("..k..kkk.. .kgkkgggk. .kgkggkggk kggkbkkggk "
          "kgwgk.kgwk kggwgkkggk kwggggggk. .kggbbggk. ..kggggk.. ...kkkk..."),
    # Strong antidote
    782: ("..kk.kk.k. .kggkggkgk kggkgggkgk .kggkgkggk "
          "kkgggggkkk krrorrorrk kyrrorryrk kyywyyyyok .kyyyyyok. ..kkkkkk.."),
    # Special antidote
    783: ("...kk.kk.. .kkggkggk. kggkgggkgk .kggkggggk "
          "kkgggkggkk kyyyyyyyyk kyybykoyok kyoyokyook kyyoykoyok .kkkkkkkk."),
    # Softwort
    785: ("..kkk.kk.. .koookook. koryoroyok kokoyrokok "
          ".kkyorkkok .kyyork.k. kyyykrokk. kyyk.krook kyk.krokrk .k...kk.k."),
    # Lunaria
    786: ("...kk.k... ..kyykrk.. .kyykkrk.. kyyokkrkk. "
          "kyyk.krkbk kyyok.kkbk koyykkkbwk .koyybbbk. ..kobbbk.. ...kkkk..."),
    # Angel bell
    787: ("....kk.... .k.kllk.k. kwkkppkkwk klwwkkwwlk "
          "kplwwwwlpk .kplwwlpk. ..kpwwpk.. .kppwgppk. kpplwwlppk .kkkkkkkk."),
    # Panacea
    788: ("....kkk... ...kyyyk.. ..kywyyk.. ...kyyok.. "
          "..kyyyyok. ..kwrgrok. .kyyyyyook .kyywyyok. krkyyyrkrk .k.kkkk.k."),
    # Perfect panacea
    789: ("..kkkkkk.. .kyyyyyyk. .kyggggyyk .kkkbbgyyk "
          "kyyrrkbyyk kyyrrkyyok kygyyykgok kygyyykyok .kyyyykok. ..kkkk.k.."),
    # Sage’s elixir
    793: ("....kk.... ...kwbk... ...kbbk... ..klbblk.. "
          ".kwwbbbbk. kbwwbbbbbk kbbbbbbbbk .klblblbk. ..klbblk.. ...kkkk..."),
    # Elfin elixir
    794: ("k..klk.k.. lkklwlkpk. yklwlwlkpk pkwlwlwkpk "
          "pplwlwlkpk kppgypppk. .kpppppk.. ..klwlk... .klwlwlk.. ..kkkkk..."),
    # Mystifying mixture
    797: ("....kk.... .k.kook... kokkookkk. .kokllkppk "
          ".kllwpkpk. .kpwwwpppk klrrwrrrpk kprrrrrpk. .kpprrpk.. ..kkkkk..."),
    # Coagulant
    798: ("....kk.... ...krrkk.. ..krrkook. ..krorkok. "
          "..krrork.. .krrorrrk. krpwrrpwrk krwprrwprk .krrrrrrk. ..kkkkkk.."),
    # Tangleweb
    799: ("...kkkk... ..kyyyyk.. .kywyyoyk. kyywyoyyok "
          "kywyoyyook kyyoyyoyok .koyyoook. ..koookook ...kkkoyok ......kkk."),
    # Sleeping hibiscus
    800: (".......kk. .....kkbbk .k..kppkbk kpkkpppkbk "
          "kpppwppkbk .kpwpppkbk .kyppwpkbk kyowppppk. .kykyokpk. ..k.kk.k.."),
    # Wakerobin
    801: ("...kkkkk.. ..krrrrrk. .kryyorrrk kryoyorrrk "
          "kryyorrrrk krorrrrork krrrrrrrk. .krrorrggk ..krrkgggk ...kk.kkk."),
    # Party popper
    802: ("....kk.... ...kppk... ..kypwpk.. .kypyyppk. "
          "kpyyppypk. kpypyyppk. .kkppyypk. ..kkkkyypk .kllklllk. ..kk.kkk.."),
    # Festive feast
    803: ("..kkkkkk.. .krrrrrrk. krkorokgrk kroooroggk "
          "klyoorogok kyyroorymk klmmlmmlmk klllmyylmk .kmmmmmmk. ..kkkkkk.."),
    # Block o’ choc
    804: (".......... .......kk. ....kkkook .kkkoodook "
          "koodoodddk kooddddook kdddoodook koodoodkk. koodkkk... .kkk......"),
    # Choice chocolate
    805: ("..kk..kkk. .kddkkrprk kdoodkprpk kdoooodkrk "
          "kdooooodk. .kdoooodk. ..kdoodk.. ...kddk... ....kk.... .........."),
    # Basic biscuits
    806: ("..kkk..... .kyyyk.... kyywyok... kyyyyokk.. "
          "kyyyokyyk. .kookyywok ..kkyyyyok ...koyyook ....koook. .....kkk.."),
    # Posh biscuits
    807: ("....kkkk.. ...kyyyyk. ..kywwwyyk ..kywrrwyk "
          ".kkywrrwyk kookywwyok kyyokyyok. kyyyoook.. .kyyook... ..kkkk...."),
    # Christmas cake
    808: (".kkk..kk.. kwrrkkook. .krrroorok kwwwwwrook "
          "klwrrwwwlk kwwrrlwwwk kgwwwwlwgk klwwrwwwlk .kllllllk. ..kkkkkk.."),
    # Birthday cake
    809: ("..k....k.. .kykkkkyk. .krkyykrk. kwrwrrwrwk "
          "kwrwrrwrwk krwwrrwwrk kowpwwpwok .kowwwwok. ..kooook.. ...kkkk..."),
    # Rockbomb shard
    810: ("..kk...... .kpmk..... kpmddk.... kmddrrk... "
          "kpddrrdk.. kmdddrdkk. .kpddddkrk .kmpddpmpk ..kkppkmk. ....kk.k.."),
    # Watcher’s wings
    811: ("...kk...k. ..kwbkkkwk .kwbkkwwbk kwwbkwblbk "
          "kwbkwwblk. kwbkwbwbk. .kwkwbbk.. .kwbwbk... ..kbkbk... ...k.k...."),
    # Sage’s stone
    812: (".....kkkk. ....kbbbyk ...kwwbbbk ...kwbbbbk "
          "...kbbbbbk ...kyobbk. ..kyokkk.. .kyok..... kyok...... .kk......."),
    # Pretty betsy
    817: (".....k.k.. .k.kkpkpk. kpkpkpppk. kpppkpppk. "
          ".kpk.kpkk. .kggkgkggk kgkgggggk. kggkggkggk .kgkgkgkk. ..k.k.k..."),
    # Thief’s key
    818: (".kkk...... kyook..... kokkok.... kokkyk.... "
          ".koyykk... ..kkkmlk.. ...kmlomk. ....kmolmk .....kmlok ......kkk."),
    # Magic key
    819: (".kkk...... kwlbkk.... klwlblk... kblwlk.... "
          ".kllbwk... .kbkkblkk. ..k..kwlbk ....klblwk .....klkbk ......k.k."),
    # Ultimate key
    820: (".kkkkkk... kyyrryyk.. .kyrwryk.. kwwyyok... "
          ".kooyyok.. ..kkyoyok. ....koyyok .....kokyk ......kyyk .......kk."),
    # Seed of magic
    822: ("...kkkk... ..kyoyok.. .kyoyooyk. kyoyooyodk "
          "koyoyyoodk kyoyooydok kooyyoodok .koooyddk. ..koddok.. ...kkkk..."),
    # Seed of strength
    823: (".....kk... ....kyyk.. ...kywyok. ..kywyoyk. "
          "..kyyoyok. .kyyoyook. .kyoyoodk. .koyoodk.. ..koddk... ...kkk...."),
    # Seed of deftness
    824: (".......kk. ...kkkkook ..kyyyyok. .kywwyyook "
          ".kywyyyook koyyyyoook kyryrooook kyryrookk. .kyrokk... ..kkk....."),
    # Seed of agility
    825: (".......kk. ......kook .....koyrk ....koyork "
          "...koyorrk ..koyoork. .koyoork.. koyoorrk.. kyoorrk... .kkkkk...."),
    # Seed of defence
    826: ("kk........ kykkkkk... .kyyywykk. .kyyyyyyok "
          "..kyoookyk ..kyoywkok ..kyokkyok ...kyyyok. ....kkkk.. .........."),
    # Seed of sorcery
    827: (".k.kk..... kykyyk.... .kyyk..... ..kylkkk.. "
          "..kyokppk. ..kyopprpk ..kyorpppk ...kppprpk ....kpppk. .....kkk.."),
    # Seed of therapeusis
    828: ("....kkkk.. .kkkoooyk. kyykoyokyk kyyykookyk "
          "kywyykokyk kyyyyokyok .kyyyokok. ..kyookk.. ..kgkggk.. ...k.kk..."),
    # Seed of skill
    829: ("....k..... ...kyk.... ..koyokk.. .koyyyyok. "
          "kyoooooyok koyyyyyork krooooorrk krwrrwrrrk .krrwrrrk. ..kkkkkk.."),
    # Iron nails
    830: ("kwwk...... .kwwk..... kkwwk..... mkkwk..... "
          "mmkkwkkkk. mmmmkwmmmk mmkkkwkkk. mk...kwk.. k.....kwk. .......kwk"),
    # Iron ore
    831: ("....kkk... ..kkoook.. .kdmooomk. kmmdkoordk "
          "krddkmddrk kodkmmdork krodkddrrk .krodkrrk. ..kddrdk.. ...kkkk..."),
    # Platinum ore
    832: ("....k..... ...kwk.... ..kwbbk... .kwwbkwk.. "
          ".kwbbkwbk. kwwkbbbbbk kwbbkwbbk. kbbwkbbwbk .kbbbkbbk. ..kkk.kk.."),
    # Mythril ore
    833: ("...kkk.... ..kwwwk... ..kwbbkkk. ..kwbbkwbk "
          ".kkwbbkwbk kwbwbbkwbk kwbkwbkbbk kbbkwbkbbk .kbkbbkbk. ..k.kk.k.."),
    # Densinium
    834: ("..kkkkk... .klllllk.. klwlllmdk. kmllmmmdk. "
          "kmmmmdkkk. kmmmkllllk kmmdkmlmdk .kddkmmddk ..kkkdmdk. .....kkk.."),
    # Gold bar
    835: ("......kk.. .....kyyk. ....kyyoyk ...kyyoyyk "
          "..kyyoyyok .kyyoyyok. kwyowyok.. kwowwok... .kwwok.... ..kkk....."),
    # Orichalcum
    836: (".......... ....kkkkkk ..kkbwbbbk .kbwbbwbbk "
          "kbwbbwbbbk kwbbwbbbk. kbbbbbbk.. .kkbbkk... ...kk..... .........."),
    # Hephaestus’ flame
    837: ("....kkkkk. .kkkwwwwwk kmmkwwpwwk kmkkwpppwk "
          ".kmkwprpwk ..kmwprpwk .kmkwwpwwk .kmllllllk ..kkmllmk. ....kkkk.."),
    # Saint’s ashes
    840: (".....kk.k. ....koykyk .....kobk. ..kkkybyok "
          ".kppkykbyk kplwpkykk. koyoypok.. kywyyook.. .koooppk.. ..kkkkk..."),
    # Enchanted stone
    841: ("....kk.... ...kwbk... ..kwwbbk.. .kkwwbbkk. "
          "kykwbbbkyk kykwwbbkyk kyokwbkoyk .kyokkoyk. ..kyyyyk.. ...kkkk..."),
    # Ethereal stone
    842: ("...kkkk... ..kwpppk.. .kwwppppk. kpwppppppk "
          "krpppppprk kmrrmrrmrk .kmrmrrmk. ..krmrmk.. ...kmmk... ....kk...."),
    # Wing of bat
    843: ("......kk.. ...kkkmmk. ..kmmdmmk. .kmmdlmdk. "
          "kmmdlmdkmk .kdlmdklmk kmkddklmdk .kkmkmmdk. kddk.kkk.. .kk......."),
    # Astral plume
    844: ("......kkk. ....kkwwyk ...kwwwyk. ..kwwwwk.. "
          "..kwywyk.. .kwwwyk... .kwywwk... .kwwyk.... ..kwwk.... ...kyk...."),
    # Magic beast hide
    845: ("....kkk... ...kygdk.. ..kgydygk. .kydgydydk "
          "kygdydgydk kdygydydyk .kdyygdydk ..kyygyyyk ...kkyyyk. .....kkk.."),
    # Magic beast horn
    846: (".k........ kok....... kookk..... .krookk... "
          ".krorook.. ..krrrook. ..kdrrrrok ...kdrrrok ....koook. .....kkk.."),
    # Slimedrop
    847: ("....kk.... ...kbbk... ...kwbk... ..kwbbbk.. "
          ".kwbbbbbk. kwwbbbbbbk kwbbbbbbbk kbbbbbbwbk .kbbbbbbk. ..kkkkkk.."),
    # Butterfly wing
    848: (".....kkkk. ...kkbbbbk ..kbbwbbbk .kbwbbwbbk "
          "kbbwwbbbk. kbwwbbbk.. .kkkbbk... kbwbkk.... .kbbbk.... ..kkk....."),
    # Kitty litter
    849: ("....kkkk.. ...kyyyyk. ..kyooyyyk .kyyoooyyk "
          "kyyyooyook kyylllyook klwllwlyok kwllwllwok .kllwlllk. ..kkkkkk.."),
    # Glass frit
    850: ("...k...... ..kwk..k.. .kwwwkkwk. ..kwkwbk.. "
          "..kkwwbbk. .kbwwbwbbk kwwbwbbwbk kwbwbkwbbk kbbkbbbbbk .kk.kkkkk."),
    # Belle cap
    851: ("....kkk... ...kpppk.. .kkpwpppk. kpppppwppk "
          "kwwppppwwk .kkklwkkk. ...kwlk... ...kwlk... ...kwllk.. ....kkk..."),
    # Fisticup
    852: ("...kkkk... ..koyook.. .koroyrok. koroyroyok "
          "koroyrorok krorororok .krrkrrrk. ..kkkyyok. ....kyook. .....kkk.."),
    # Lava lump
    853: (".......... ..kkkkkk.. .krooryrk. krrkrrkrrk "
          "kroorkryok krkrroorrk krrokrrkrk .krrrrork. ..kkkkkk.. .........."),
    # Fresh water
    854: ("...kkkkk.. ..klbbblk. ...kbbkk.. .kkwbbbk.. "
          "kbkwwbbbk. kbkwwbbbbk kbkwbbbbbk .kbkmbbmk. ..klmmmlk. ...kkkkk.."),
    # Flurry feather
    855: (".......kk. .....kkbbk ....kbbwbk ...kbbwbbk "
          "..kbbwbbk. .kbbwbbbk. .kbwbbbk.. .kwbbkk... kwkkk..... .k........"),
    # Royal soil
    856: ("...kkkk... ..kopopk.. .kpopoppk. kpoppopppk "
          "klllllllmk kwllllmmmk .kllmmmmk. ..kmmmmk.. .kmkkkkmk. ..k....k.."),
    # Ice crystal
    857: ("....k..... .k.kbk.k.. kbkbbbkbk. kbbkwkbbk. "
          ".kkbwbkk.. .kkbwbkk.. kbbkwkbbk. kbkbbbkbk. .k.kbk.k.. ....k....."),
    # Thunderball
    858: ("...kkkk... ..kbwwbk.. .kwbbyybk. kwbbyybbbk "
          "kbbyyyybbk kbbbyybbbk kbbyybbbwk .kbyybbwk. ..kbbwwk.. ...kkkk..."),
    # Evencloth
    859: ("....kkkk.. ...kdbbdk. ..kbddddbk ..kdbkkbdk "
          ".kbdbbbdbk ..kbdddbdk .kbbbbbdbk kbddddbdk. .kbbbddk.. ..kkkkk..."),
    # Brighten rock
    860: ("....k..k.. .k.kbkkbk. kbkbwkwbk. .kwwyywbk. "
          ".kwyyoywbk kbwyoyywk. .kbwyywwk. .kbwkwbkbk .kbkkbk.k. ..k..k...."),
    # Tortoiseshell
    861: (".kkkk..... kooookk... koddrook.. koddrrdok. "
          "korrdrrook kordrywook .korrywwok ..koryywok ...kooook. ....kkkk.."),
    # Toad oil
    862: ("..kkkkkk.. .koyyyyok. .kyowwoyk. .koyyyyok. "
          "kyyooooyyk koyyyyyyok kyrdyydryk koyyyyyyok .kookkook. ..kk..kk.."),
    # Lambswool
    863: ("...kkkk... ..kwwwlk.. .kwwwwwlk. kwwwwwlwlk "
          "kwwlwwwllk klwwwlllmk .kmllwllmk ..kmlllmk. ...klmmk.. ....kkk..."),
    # Snakeskin
    864: ("..kkk..k.. .koppkkpk. komompppk. kmomokkk.. "
          "komomk.... kmomomk... komomomkk. .komomomok ..komomkk. ...kkkk..."),
    # Manky mud
    865: ("....kkk... ...kpppk.. ..kpwpppk. .kppkplppk "
          ".kplpkpppk kppppkpppk kpwpkpwppk .kppkpppk. kpkk.kppk. .k....kk.."),
    # Corundum
    866: ("..kkk..... .krrpk.kk. krwrrpkrrk krrrpkrwrk "
          "kprpkmrrpk .kpkmdrppk krrkmmdpk. .kmkdmmk.. ..kkddk... ....kk...."),
    # Reset stone
    867: ("...kkkk... ..klllmk.. .kmllldmk. kmmllkdlmk "
          "kmmlllkllk kmmmllllmk .kmmkmllmk .kmmkkmmk. .kddmkkk.. ..kkk....."),
    # Celestial skein
    868: (".k...kkk.. kbk.kbbbk. kbykbbbk.. .kbwbbbkk. "
          "kbwbbbbkbk kbbwbwbkbk .kbbwbbbk. ..kbbwbkbk ...kbbkyk. ....kk.k.."),
    # Sainted soma
    869: ("..k..kkk.. .kwkkyyyk. .kwwkyoyyk ..kbbkyoyk "
          ".kwwwbkoyk kwwyywkyyk kwyyywkoyk kwyyywkkyk .klwlk..k. ..kkk....."),
    # Lucida shard
    870: ("...kk..... ..kyokkk.. .kkyyoook. kyywyyoook "
          ".kywwyoook .kyywwyok. kyyooyook. kyokoyok.. .kk.kok... .....k...."),
    # Agate of evolution
    871: ("....kk.... ...kook... ..kywook.. ..kyyoork. "
          ".kyyyoork. .kyooorrk. ..koorrk.. .kppppppk. kyyyyyyyyk .kkkkkkkk."),
    # Resurrock
    872: ("....kk.... ..kkwbk... .kwbbppk.. kwbpppbbk. "
          "kbwppbwppk kbbwbwbpbk kpbwwbppbk .kpbwppbk. ..kpppbk.. ...kkkk..."),
    # Mirrorstone
    873: ("..kkkkk... .kwwwbbk.. kwwwwbblk. kwwwwbbbk. "
          "klwwwlbbk. klwwwlbkk. kblwlkwbbk .kbblkbwbk ..kbbkbbk. ...kk.kk.."),
    # Sunstone
    874: ("...kk..... ..kyykkk.. ..kywyook. .kyywyorrk "
          "kyyywyorrk koyyyoorrk kroooorrk. .krookrrk. ..krorrk.. ...kkkk..."),
    # Flintstone
    875: (".......... ..kkkkk... .kwwwllkk. kwlllllmmk "
          "klllmmmmmk kmmmmmmddk .kmmmddddk ..kkkkkkk. .......... .........."),
    # Malicite
    876: (".k..kk..k. kmkkmmkkmk kmpmmmmpmk kmrrkkrrmk "
          "kdmrmmrmdk .kmppppmk. kmpwppppmk kmpppwppmk kmdppppdmk .kkkkkkkk."),
    # Slipweed
    877: ("...kk..... ..kggkkkk. .kgkkkgggk kgkkggwgk. "
          "kgkggwgk.. kggwggkkk. kgwgkgwggk kwggwgkkk. .kgkkk.... ..k......."),
    # Thinkincense
    878: ("....kk.... ...kbgk... ...kwgk... ..kgwggk.. "
          ".kkgwggkk. kbbgwggbbk .kbbwgbbk. kbbkwgkbbk .kkbbbbkk. ...kkkk..."),
    # Narspicious
    879: ("...kkkk... ..kmpppk.. .kmkkkppk. kmkpwpkpk. "
          "kbkppwpkmk kbkkpppkbk kmbkkkkmbk .kmbkkbmk. ..kmbbmk.. ...kkkk..."),
    # Seashell
    880: (".kkkk..... klwwlkk... kwlwwllk.. klwwlwwlk. "
          ".klwwlwwlk ..klwwlowk ...kwwlolk ....kklwlk ......kkwk ........k."),
    # Crimson coral
    881: (".k...kk... krk.krrkkk krrkkrkkrk .krrkrkrrk "
          "..krrrrrk. kkkkrorkk. krrrrorrk. .kkkkrorrk ...krrrrrk ....kkkkk."),
    # Emerald moss
    882: ("...kkkk... ..kgyggk.. .kgyggygk. kggyggygyk "
          "kygggygggk kggygggygk kgggyggggk .kgyggygk. ..kggggk.. ...kkkk..."),
    # Finessence
    883: ("....kk.... ...kmmk... ..kyyyyk.. ..kyoowk.. "
          "..kyyyyk.. ..kdmmmdk. ..kyyyykmk ..kyoowkk. ..kyyyyk.. ...kkkk..."),
    # Aggressence
    884: ("....kk.... .kkkyykkk. kyykookyyk kykwyyykyk "
          ".kyyooyyk. .kywoooyk. ..kwoyok.. ..kyooyk.. ...kyyk... ....kk...."),
    # Platinum pick
    885: (".kkkkk.... kwwlllkk.. .kkkkwylk. ....koylk. "
          "...kwkklmk ..kwk..klk .krk...klk krrk....k. krk....... .k........"),
    # Little key
    886: (".kkk...... kobok..... kbwbk..... kobok..... "
          ".kkyok.... ...kyok... ...kkyok.. ..kyokyok. ...kkokyk. .....k.k.."),
    # Angel’s Tears
    887: ("....kk.... ...kook... ...kyok... ..kwbbbk.. "
          ".kwwbbbbk. kwwbbbbwbk kwbbbbbwbk .kbbbbbbk. ..kbbbbk.. ...kkkk..."),
    # Nectar
    888: ("..kk.kk.k. .kgwkwwkgk kwwywwywwk kgwwgwwwgk "
          ".kwyyyywk. .kwyooywk. .kwyooywk. .kwyooywk. ..kwyywk.. ...kkkk..."),
    # Birdsong nectar
    889: ("..kk...... .kyyk..... koyyykk... .koyyyok.. "
          "..kyyoyok. ...kooyyok ...kokkkok ..koryokk. ..kroork.. ...kkkk..."),
    # Grubby bandage
    890: ("..kkk..... .klwwk.... kwwlwlkk.. klwkkwwlk. "
          ".klwwlwwwk ..kklkwlwk ....kwwlk. ....klwwlk .....kwlwk ......kkk."),
    # Technicolour dreamcloth
    891: ("......kk.. .....kyyk. ..k.kggyok .krkbbgyk. "
          ".krpbbggk. .kppbbbpk. krpppbprk. krprprpprk krkrrkrrk. .k.kk.kk.."),
    # Keepsake ring
    892: ("....kkkk.. ..kkyyyyk. .kbwykooyk .kbbk.koyk "
          "kyyk..koyk kywyk.koyk kyyykkoyk. .kyyooyyk. ..kyyyyk.. ...kkkk..."),
    # Benevolessence
    893: ("...kkk.... ..kbbbkk.. ...kkkbbk. ...kbkbbk. "
          "..kbbbgbk. .kbgwwgbk. kbgwwwgbk. .kbgwwgbbk ..kbbbbkbk ...kkkk.k."),
    # Inny
    894: (".......kk. ......kyyk ....kkywk. ...koyyyk. "
          "..kyyoyk.. .kyoyyok.. kyyyoyk... kyrroyk... .koyyk.... ..kkk....."),
    # Quarantomb key
    895: ("......k... ....kkykk. ...kyyyyyk ....kywyk. "
          "....kyyyk. ...koykyk. ..kook.k.. .kookok... kokook.... .k.kk....."),
    # Bodura grass
    896: (".....kkk.. ..kkkwowk. .kwwkwwwk. .kwowkgkgk "
          "kgkgggggk. .kggwgggk. kgggggwggk .kgwggggk. kggkggkggk .kk.kk.kk."),
    # Serene necklace
    897: ("....kkk... ...koook.. .k.kokkok. kwkbbkkok. "
          "kwkbwbkwk. kwyobboywk .kwyooywk. ..kwwwwk.. .kbkkkk... ..k......."),
    # Wyrmlight bow
    898: ("kookkyyywk koyobbkklk .koyykklk. .kyykklk.. "
          "kbykylk... kbkklyk.k. ykklkkykyk yklk..kyyk ylk..kyyok kk....kkk."),
    # Drunken Dragon
    899: ("...kkkk... ..krrrrk.. .krrwrrrk. ..kddddk.. "
          ".komomook. komomomook krrmomorrk krromwoork .koowwook. ..kkkkkk.."),
    # Gittish seal
    900: (".kkkkkkk.. kyyyyyyyk. kyypypyyk. kypyyypyk. "
          "kyyywyyyk. kypyyypyk. kyypypyyk. .kypppyk.. ..kyyyk... ...kkk...."),
    # Fygg
    901: ("....kkkk.. .k.kggggk. kykkgkgggk .kyywyyggk "
          "kyywyyykgk kyyyyyyok. kyyyyyyoyk .kyyyooyk. ..kyookk.. ...kkk...."),
    # Friendant
    902: ("....kkkk.. ...kmmmmk. ..kmkkkkmk .kkmkkkmk. "
          "klwklwkmk. klbbblkk.. klbwplk... .klplk.... ..klk..... ...k......"),
    # Nightmare nurse
    903: (".k......k. kpk.kk.kpk kppkwwkppk .kpwwllpk. "
          "kwwllwlllk kwlllllwlk kwpppppmlk kwpppprplk .klpppplk. ..kkkkkk.."),
    # Guestbook
    904: ("....kkkk.. .kkkbbbwk. kbbbyybwlk kbybbybbk. "
          "kbyybbybwk .kbybbyblk .kbbyybbk. .kbybbbbwk ..kyyyykk. ...kkkk..."),
    # Encyclopaedia Gittanica
    905: ("...kkkkkkk ..kpyppypk ..kppyyppk .kpyyyyypk "
          ".kppyyppk. kpypppypk. kkkkkkkkwk kwwwwwwwk. kllllllk.. kkkkkkkk.."),
    # Royal seal
    906: (".kk....... kppk...... kpwok..... .koyokk... "
          "..koyyykk. ..kyywyyok ..koywyyok ...koyyook ....koook. .....kkk.."),
    # Cheer-me-up
    907: ("...k..kk.k .kkgkkgkgk kgkggkgggk kggkggkggk "
          "kgggkggggk .kgwggggk. .kggwgggk. .krggggk.. krorgkk... .kkkk....."),
    # Stamp card
    908: (".....kkkk. .kkkkbbbwk kwbbwbwbbk kwbwbbwbbk "
          ".kwbwbbwbk .kwwbbwwyk .kywwwwwwk .kyywbkkk. ..kkkk.... .........."),
    # Driver’s licence
    909: (".....kkkkk kkkkkyyyyk kyyyybbbbk kbwwbbkkbk "
          "kbbbbkoobk kbwwwkoobk kbbbbbbbbk kyybkkkkk. .kkk...... .........."),
    # Yggdrasil bud
    910: ("......kk.. .....kggk. ...kkgggk. ..kggwggk. "
          "..kgwgggk. .kggwggk.. .kgwgggk.. .kgwggk... .kwkkk.... ..k......."),
    # Stellar medicine
    911: ("....kk.... .kkkookkk. .kooyyook. ..kooook.. "
          "..kokkok.. ..kwwwwk.. .kwggggwk. kwggwgggwk .kwggggwk. ..kkkkkk.."),
    # Brilliant biscuits
    912: (".....k.... ....kyk... ..kkyyykk. .kyywwyyyk "
          "..kywyyok. .kokyyyok. kooroykyok .koook.kk. .kokok.... ..k.k....."),
    # Crown jewel
    913: (".......... .kkkkkkkk. kwwbwbbbbk kwbwbbwbbk "
          "kwwbbbbbbk .kwwbbbbk. ..kwbbbk.. ...kwbk... ....kk.... .........."),
    # Dragon’s tear
    914: (".......... ....kkkk.. ..kkbbbbk. .kbwwbbbpk "
          "kbwwbbpbbk kbwbbbbppk kbbbbppbpk .kbbppppk. ..kbbbbk.. ...kkkk..."),
    # Nod’s tear
    915: ("....k..... ...kwk.... ...kyyk... ..kwyyyk.. "
          "..kywyyk.. .krwwyyrk. .krwwrrrk. .krrrrrrk. ..krrrrk.. ...kkkk..."),
    # Prayer pearl
    916: ("...kkkk... ..kyyyyk.. .kyoppoyk. .kypwpyyk. "
          ".kyopppoyk kyoypppoyk kyyyyppyok koyoyyyyyk .kyyyyyok. ..kkkkkk.."),
    # Tycoon’s trove
    917: ("...kkk.... .kkbbbkkk. kyybwbbbbk kyyyybbbbk "
          "kokyoyyyyk kbboyoyoyk kbbbboyoyk .kbbbbkbbk ..kkbbobk. ....kkkk.."),
    # Lunar diamond
    918: ("...kkkk... ..kyyyyk.. .kywyyok.. kyywyok... "
          "kyywok..k. kyyyokkkyk kyywyyoyyk .kyyyyyok. ..kyoook.. ...kkkk..."),
    # Hocus chimaera feather
    919: (".kwwkkwwk. kwwlkwwlk. kwlkwwlkk. wwlkwlkwwk "
          "wlkwlkwwlk wlklkwwlk. koykwwlk.. ooyyolk... wooook.... wwkkk....."),
    # Duneberry
    920: ("..kk.kk... .kggkggk.. .kgggggkk. koyggyoyok "
          "kyooyooyok koyooyooyk kyooyooyok .koyooyok. ..kooook.. ...kkkk..."),
    # Broken blade
    921: (".k........ kwk....... kwbk...... .kwbkk.... "
          ".kwwbbk... ..kwwbbk.. ...kwyokk. ....kooyok .....kkoyk .......kk."),
    # Backscratcher
    922: ("..kkk..... .koook.... kokkook... kokokook.. "
          ".kookkok.. ..kk.kook. ......kwk. ......kwok .......kok ........k."),
    # Hammerfang
    923: ("...kkkkk.. .kkyyyylk. klkywyyllk .klywyllk. "
          "kllwwyyllk .klywyllk. kllwwyylk. .kklwylk.. ...kwylk.. ....kkk..."),
    # Mirror of reflection
    924: ("..kkkkk... .kyoryok.. kyowwboyk. kowwbbbok. "
          "kywbbbbyk. koybbbyok. .kyoyoryk. ..kkkooyyk .....kkyrk .......kk."),
    # Max’s axe
    925: (".....kk... ..kkkydk.. .klwwdmk.. kwwwlddk.. "
          "kwwllmdok. kwwlmkkok. .kwlmkkoyk ..klmk.kok ...kk..kmk ........k."),
    # Tinny tail feather
    926: (".....kkk.. ...kkgggk. .kkggwgggk kggwgkgggk "
          "kgggkgwgk. kgwgkgggk. kgwkgwgk.. kggkkgk... .kgk.k.... ..k......."),
    # Freezing feather
    927: (".kk..k.... kwwkkbk... kwbwkwbk.. kbwbbwbbk. "
          ".kbwbkwbk. ..kbwbkbbk ...kbwwbwk ...kbwbwbk ...kwkbkbk ....k.k.k."),
    # Wobbly jelly
    928: ("....kk.... ...kwbk... ..kwbbbk.. ..kbkkbk.. "
          ".kwbkkbbk. .kbbbkbbk. kwbbbbbbbk kbwwbbbbbk .kkkkkkkk. .........."),
    # Bloomingdale badge
    929: ("krrkrrkggk krwkwrkggk rrkyykrrk. rwyooywrk. "
          "kkrwkwrkk. ggrrkrrrrk ggkkkrykrk yggkrywyrk kygkkrykrk .kk.krrrk."),
    # Gleeba badge
    930: ("..kkkkkk.. .kygyygyk. kyggyyggyk kgykgoyygk "
          "kgkgyooygk kykgkookyk .kkykookk. ...kkoyk.. ....koyk.. .....kk..."),
    # Angel Falls badge
    931: ("...kkkkkkk ..kyyyyyyk .kybwbbbyk .kybwbwbyk "
          ".kybwbwbyk kyybwbwyyk kyywwwwyk. kywywwyyk. kyyyyyyyk. kkkkkkkkk."),
    # Coffinwell badge
    932: (".kk...kkk. kyykkkorok kyyyykrrok kyoyyokrrk "
          "kyyoyyokrk kyoyoyokok .kyyyoykk. ..kyoyoyk. ...kkyyoyk .....kkkk."),
    # Snowberian badge
    933: ("..kkkk.... .kyyyyk... kywwwwyk.. kywkwkyk.. "
          "kylwwwyyk. .kyyywwwyk kyywwwwwyk kyllwwwlyk .kyyyyyyk. ..kkkkkk.."),
    # Molten magma
    934: (".......... ....kkk... ...krrrk.. ..krorkrk. "
          ".kroykroyk .krrkrroyk krrkrrkrrk kroyrkrook .krrrrrrk. ..kkkkkk.."),
    # Staff scroll
    935: (".kkkk..... kmdyok.... koyyyok... .kyyorrkk. "
          "..kkrrdkdk ...krrdmdk ....kdmdk. ...krrkyok ....kooyk. .....kkk.."),
    # Catwright’s parcel
    936: ("..kkkkkk.. .kbwbbwbk. ..kbbbbk.. ..kppppk.. "
          ".kbbbpbbk. kwwbbpbbbk kwbbbbbbbk kwbbbbbbbk .kbbbbbbk. ..kkkkkk.."),
    # Packed lunch
    943: ("....kkk... ..kkoookk. .kpppkoyok kppwpkoook "
          "kwppkpppk. .kkkpkwppk kpwppkmklk kppppklmlk .kppklllk. ..kk.kkk.."),
    # Crumpled note
    944: (".......kk. kkkkkkkwk. kwwwwwwwwk kwmmmwmmwk "
          ".kwwwwwwwk .kwmmmmmwk ..kwwwwwwk ..kwwmmwk. ..kwwkkk.. ...kk....."),
    # Goododendron
    945: ("....kkkk.. .k.krrrrk. kgkrrorrrk kgkroyyork "
          ".kgrroorrk kgkrrrrrrk krkkrrrkk. krrkgggkgk .kggkgggk. ..kk.kkk.."),
    # Crumpled letter
    946: (".....k.... ....kwk... ..kkwwwk.. .kwwwwwwk. "
          "kwmwwwwmwk kwwmrrmwwk .kwwrrwwk. .kwmwwmwk. ..kwwwwk.. ...kkkk..."),
    # Beardy weirdy
    947: ("k..k.kkk.. kgkkgkkgk. kyggkkgkk. .kggggk... "
          "kkkgwgk... kgkkgwgkk. kggkkgwggk .kk.kgggkk ....kgkgk. .....k.kk."),
    # Torn exam paper 1
    948: (".....kkkk. ..kkkllllk .kllmmllk. kwlmllllk. "
          "kwllmmlk.. .kwlllmk.. ..kwlmlk.. ..kwllk... ...kwk.... ....k....."),
    # Torn exam paper 2
    949: (".....kk... ....kllk.. ....kmlk.. ..k.klllk. "
          ".klklmllk. kllllmmlk. kwlmmllmlk .kwwllmllk ..kkkllllk .....kkkk."),
    # Torn exam paper 3
    950: (".kkkk..... kllllk.... .klmmlk... .kllmllk.. "
          "..klllmlk. ..klmmlllk ...kllmmlk ...kwlllk. ....kllk.. .....kk..."),
    # Dead man’s dagger
    951: (".kk....... kyok.k.... korkkyk... .kkryyk... "
          "..kyyok... .kyykwlk.. .kykkwwlk. ..k..klwlk ......klwk .......kk."),
    # Package from Ma
    952: ("..kk..kk.. .krrkkrok. ..krrork.. .korkkrrk. "
          "koowrkorrk kowoorrrrk krooorrrrk .krorrrrk. ..krrrrk.. ...kkkk..."),
    # Rag doll
    953: ("..kkkkk... .krrrrrk.. .kmwwwmk.. .kmkwkmk.. "
          ".kmwwwmk.. .kkrwrkk.. .krrwrrk.. kwrrrrrwk. kwwkkkwwk. .kk...kk.."),
    # Magmalice handprint
    954: ("kkkkkkkkk. kwwwrwrwk. kwrwrwrwk. kwrwrwrwwk "
          "kwrrrrrrwk kwwrrrrrwk krwrrrrrwk kwrrrrrwwk kwwrrrwwwk kkkkkkkkkk"),
    # Mega moai headprint
    955: (".kkkkkkkk. kwwwwwwlwk kwworoowlk kworrorowk "
          "kworoorrwk kwooroorwk kwlorroowk kwwlooowlk kwwwwwwwwk .kkkkkkkk."),
    # Memento necklace
    956: ("..kkkkk... .kmkkkwk.. kmk...kwk. kmk....kwk "
          "kwk....kwk kwk....kwk .kwk..kwk. ..kwkwkbbk ...k.kbwbk ......kkk."),
    # Titanic tincture
    957: ("...kkk.... ..kyyok... ..koyok... .koyoook.. "
          "koyodddok. koyodddok. koooodook. kwwlwwllk. .kwlwllk.. ..kkkkk..."),
    # Larrrst letter
    958: (".....kkk.. ..kkkwwwk. kkwwwlwwk. kwwwwlwwwk "
          ".kwwwwlwwk .kwwwwlwwk ..kwwwwlwk ..kwwwwkkk ...kkkk... .........."),
    # Hexite
    959: (".kk..k.kk. kppkkpkppk .kpkppkkpk kpkpwppkpk "
          "kpppkppppk kpkppppkpk .kppwpppk. krpppprprk krrprprrrk .kkkkkkkk."),
    # Drakulord’s tooth
    960: ("kkkkk..... koooyk.... koyyyk.... .kyywyk... "
          ".kyywyk... ..kyywyk.. ...kyywkk. ....kyywyk .....kkyyk .......kk."),
    # Heavenly horseshoe
    961: ("...kkkk... ..kyyyyk.. .kywyywyk. kyyokkoyyk "
          "kywk..kwyk kyyk..kyyk kywk..kwyk .kyykkyyk. .kyokkoyk. ..kk..kk.."),
    # Gratite
    962: ("....kk.... ...kwwk... ..kwwbbk.. .kwwbbbbk. "
          "kywbbbppyk kyyppppyyk .koyyyyok. ..kyooyk.. .kyyoyyyk. ..kkkkkk.."),
    # Plum stone
    963: (".....kkk.. ...kkoook. ..koyooork .koyoorork "
          ".kyooroork koooroorok kooroorrk. koorrrrk.. .kkkkkk... .........."),
    # Clump of cloud
    964: (".......... ....kkk... ..kkwwwk.. .kwwwwwlk. "
          "kwwwlwwwlk kwwwwwlwwk klwlwwwllk .kllllllk. ..kkkkkk.. .........."),
    # Rankened phial
    965: ("....kk.... .k.kmmk.k. kmkkppkkmk kdmkprkmdk "
          ".kdmppmdk. ..kmmmmk.. .krmrrmrk. .kdmppmdk. ..kdmmdk.. ...kkkk..."),
    # Grundies
    966: (".......... ..kkkkkk.. .kywwwwyk. .klyooylk. "
          ".kwwyywwlk kwwwwwwwlk kwwlwllwlk kwwwkkwwlk klwlkklwlk .kkk..kkk."),
    # Jewellery box
    967: ("..kkkkkk.. .krrrryyk. krwrryrryk kyrrryrryk "
          "kyyyyyyyyk krryyrkryk krrrrrkrrk kyrrrrkryk .kyyyyyyk. ..kkkkkk.."),
    # Terrordise tail feather
    968: (".k........ kok....... kyokk..... .koyokk... "
          ".koyoork.. ..koyoyrk. ...koyoyrk ....koyyok .....koork ......kkk."),
    # Old ring
    969: ("....kk.... ...kywk... ..kmgglk.. .kggkkllk. "
          "kglk..kklk klk....klk klgk..kglk .kllkkgmk. ..kmgglk.. ...kkkk..."),
    # Wisdom of the Ancients
    970: ("......kkk. .....kwwlk ....kwwlwk ..kkrywlk. "
          ".kwwyyrk.. kwwwlrk... klwwlk.... kmlwlk.... .kmlk..... ..kk......"),
    # Dirtbag
    971: ("..kkkkk... .koyyook.. ..koyok... ..krrrrk.. "
          ".koyroook. koyyooorok kyyooooook koyooododk .kooooddk. ..kkkkkk.."),
    # Bone chimer
    972: ("kwkwk..... kwwwk.k... kwwkwkwk.. kwlkwwwkk. "
          "kwwkkwkwwk kwlkkwkwlk wwwkkwkwlk wkwkkwkllk k.kkwwwkk. ...kwkwk.."),
    # Turbo toad oil
    973: ("...kkkk... ...kyok... .kkkyokkk. kyykkkkyyk "
          "kywyyyyyok .kywyyyok. .kyyyyook. ..kyyook.. ...kook... ..kkkkkk.."),
    # Sterling’s whistle
    974: ("..kk..kk.. .kbbkkbbk. kbkkbbkkbk .kbbkyykbk "
          "..kyyyykk. .kyywyoyok kyywyybgyk kwyykyyyk. .kyk.kkk.. ..k......."),
    # Evac-u-bell
    975: ("...kk.kk.. ..krrkyyk. .krkkywyok krkkkyyook "
          ".kyyykook. kywykkyyyk kyyokywyyk kyookykyok .kookyook. ..kk.kkk.."),
    # Chronocrystal
    976: (".kk...k... kwbk.kwkk. kwwbkwbkbk .kbwbbbwbk "
          "kbbwwwbkk. kwbbwbbbwk .kkbwwbkk. .kwbkbwbk. kwbk.kbwwk .kk...kkk."),
}


def book(cover, symbol):
    label, binding = "mlmlmlm", ".d.d.d."
    rows = [("k" + label[y] + row + binding[y] + "k").replace(".", cover) + "."
            for y, row in enumerate([".....", *symbol.split()])]
    ends = "." + "k" * 7 + ".."
    return " ".join([ends, *rows, "kwwwwwwlk.", ends])


def rest():
    pictures = dict(OTHERS)
    for drawing, items in SHARED:
        for number, colours in items.items():
            pictures[number] = drawing.translate(str.maketrans("ABCDEFGH"[:len(colours)], colours))
    pictures.update((number, book(*parts)) for number, parts in BOOKS.items())
    return pictures


def pack(picture):
    pixels = [INDEX[letter] for row in picture.split() for letter in row]
    assert len(pixels) == 100, picture
    return bytes(a | b << 4 for a, b in zip(pixels[::2], pixels[1::2]))


def apply(source, mod, pictures):
    rom = mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    data = bytearray(rom.getFileByName("water/qmark.bin"))
    for number, picture in pictures.items():
        at = PICTURES - START + 50 * number
        new = pack(picture)
        assert any(data[at:at + 50]) and data[at:at + 50] != new, number
        data[at:at + 50] = new
    rom.setFileByName("water/qmark.bin", bytes(data))
    rom.saveToFile(str(source))
