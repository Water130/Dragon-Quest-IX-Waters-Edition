"""Build 161: the pictures of the armour and accessories in the lists, redrawn at 10x10 after the pictures of the item screen.

The letters are the colours in item_icons.py. Pieces that look the same in the game share a picture."""
ARMOUR = {
    # ---- Body armour
    # Warrior’s armour
    133: ("...kkkk... .kkwllmkk. kowwllmmdk korrrrrrdk krkrrrrkdk "
          "kwkdyydkmk kwkrrrrkmk kkorrrrdkk .kwlrrmmk. ..kkkkkk.."),
    # Tussler’s top
    134: (".....kkk.. ...kkwbbk. .kkwbbbbk. kwwbbbkbbk kbbbkkkbbk "
          ".kkkdmkbbk kwbbkdkbbk kbbbkmkkk. kbbbkmdk.. .kkkkkkk.."),
    # Flamenco shirt
    135: ("..kkkkkk.. .krpwwprk. krrrwwrrpk krkrwwrkpk kwkrwwrklk "
          "kwkrwwrklk kwkbbbbklk kkkwwbdkkk ..kwwbdk.. ..kkkkkk.."),
    # Fur vest
    136: ("...kkkk... .kkmoodkk. kmmkookmdk klmkookmdk kmmkookmdk "
          "kmmkbbkddk klmkrrkmdk kmmkwwkmdk .kkkrrkkk. ...kkkk..."),
    # Star’s suit
    137: ("..kk..kk.. .kpwkkwpk. kppywwyppk kppyrryppk kpkyrrykpk "
          "kpkyrrykpk kwkyrrykwk .kkpddpkk. ..kpkkpk.. ..kk..kk.."),
    # Plain clothes
    138: ("..kkkkkk.. .kywwwwok. kyyywwyyok kwyyyyyywk .kkyyyokk. "
          "..kbbbbk.. ..kyybbk.. .kyyybbok. .kwwwbwlk. ..kkkkkk.."),
    # Training top, tracksuit top
    139: ("...kkkk... .kkddoykk. kyoddyoork kyodyooork kykyoookrk "
          "kokwwwlkrk kokoowlkrk kkyoowlrkk .kyoowlrk. ..kkkkkk.."),
    # Celestial suit
    140: ("...kkkk... .kkoddokk. kpyoooyppk kpppyypppk koyoyoyork "
          "kkyoyoyokk .kppppppk. .koryroyk. .kyoyoyok. ..kkkkkk.."),
    # Swinedimples blazer
    141: ("..kkkkkk.. .krwbbwrk. krrwbwrrrk krkrbrrkrk krkrrrdkrk "
          "krkryrdkdk krkrrrdkdk kykryrdkyk kkkrrrdkkk ..kkkkkk.."),
    # Garish garb
    142: ("...kkkk... .kkppppkk. kyopggpork kyooggoork kykooorkrk "
          "kpkopprkpk kkkopprkkk .kyoooork. .kpooorpk. ..kkkkkk.."),
    # Cloak of evasion, cloak of concealment
    143: ("...kkkk... ..kgddgk.. .kggddggk. kgbwrrwbgk kbkggggkbk "
          ".kkwbbbkk. ..kggbgk.. .kgggbggk. .kbwbwbwk. ..kkkkkk.."),
    # Gooey gear
    144: ("..kkkkkk.. .kowoowok. kyokookork koroooorok .korrrrok. "
          "kygwggwgdk kggkggkgdk kgrggggrdk .kgrrrrdk. ..kkkkkk.."),
    # Smart suit
    145: ("..kkkkkk.. .kmdwwmdk. kmmdmddddk kmkmdrrkdk kmkmmrrkdk "
          "kmkmmgdkdk kmkmmddkdk kmkmmddkdk kkkmdddkkk ..kkkkkk.."),
    # Superstar’s suit
    146: ("..kk..kk.. .krwkkwrk. krrywwyrrk krrybbyrrk krkybbykrk "
          "krkybbykdk kwkybbykwk .kkrddrkk. ..krkkdk.. ..kk..kk.."),
    # Dragon top
    147: ("..kkkkkk.. .krrddork. .krrdordk. .krrorrdk. .korrrrdk. "
          "..kmmmdk.. .korrrrdk. .korrrrdk. .korrrrdk. ..kkkkkk.."),
    # Combat top
    148: ("..kkkkkk.. .kgdddogk. .kgddoggok .kgdogwgok .koggggdkk "
          "..kwwwlk.. .kgggwldk. .kgggwldk. .kooowlok. ..kkkkkk.."),
    # Twinkling tuxedo
    149: ("..kkkkkk.. .kywoowyk. kyywoowyok kykyooykok kwkyooykok "
          "kykyooykok kykwwyykok kkkyyyokkk ..kykkok.. ..kk..kk.."),
    # Tropotoga, stratotoga, mesotoga
    150: ("...kkkk... ..kwwwwk.. .kwwwwllk. kwwwwwllkk kkwwwllkgk "
          ".kbbbbbggk .kwwwllkk. .kwwwwllk. kwwwwwlllk .kkkkkkkk."),
    # Exotoga
    151: ("...kkkk... ..kwbbbk.. .kwbbbbdk. kwbbbbbddk kkbbbbdkgk "
          ".kyyyyyggk .kwbbbdkk. .kwbbbbdk. kwbbbbbbdk .kkkkkkkk."),
    # Carver’s vest
    152: ("..kkkkkkk. .kmddkkook kmddkkoork kmddkoorkk kmddoordk. "
          "kmdoorddk. kmoorkddk. koorkyydk. korkkkkk.. .kk......."),
    # Kiefer’s clothes
    153: ("...kkkk... .kkrddrkk. korrddrrdk korrrrrrdk .kkrrrdkk. "
          "kykdyydkok kykrbbrkok kkrbrrbrkk .krbrrbdk. ..kkkkkk.."),
    # Yangus’s billy
    154: ("...kkkk... .kkmoodkk. kmmkookmdk klmkookmdk kmmkookmdk "
          "kmmkrrkddk klmkookmdk kmmkookmdk .kkkookkk. ...kkkk..."),
    # GUSTO garb
    155: ("...kkkk... ..kwwwlk.. .krwwwwgk. krkgrrwkgk krkgrrwkgk "
          "krkkkkwkgk krkggrwkgk kkkggrwkkk ..kggrwk.. ..kkkkkk.."),
    # Muscle belt
    156: (".kk....kk. kyok..kork kyyokkoork .kkyoorkk. ..klkkmk.. "
          "..klkkmk.. kkkwwllkkk kyowkklork kyowkklork .kkkkkkkk."),
    # Best vest
    157: ("...kkkk... ..koyyok.. .kwdrydlk. kwwddydwlk kwkrrydklk "
          "kwkddydklk kwkrrydklk kkkyoyokkk ..kykkok.. ..kk..kk.."),
    # Glombolero
    158: ("...kkkk... .kkwddlkk. kbbwyywbdk kbbbwwbbdk kbkbrrbkdk "
          "kwkbbbdkwk kkkkkkkkkk .kddddddk. kyyyyyyook .kkkkkkkk."),
    # Aquila’s armour
    159: (".kkk..kkk. klyrkkrymk klyryyrymk kkyryyrokk .kyryyrok. "
          "..koddok.. .kyorroyk. kylkrrklyk kyykrrkyok .kk.kk.kk."),
    # White tuxedo
    160: ("..kkkkkk.. .kwlmmlwk. kwwlmbbwlk kwkwmbbklk kwkwmwwklk "
          "kwkwmwlklk kwkwwwlklk kkkwwwlkkk ..kwkklk.. ..kk..kk.."),
    # Santa suit
    161: ("...kkkk... .kkwwwlkk. korrwwrrdk korrwwrrdk kokrwwrkdk "
          "kwkdyydkwk kkkrwwdkkk .korwwrdk. .kwwwwwlk. ..kkkkkk.."),
    # Skeleton suit
    162: ("....kk.... ..kkwwkk.. .kwwwwwwk. kwkdwwdklk kwkwwwwklk "
          "kwkdwwdklk kwkwwwwklk kwkdwwdklk kkkdlldkkk ..kkkkkk.."),
    # Captain’s coat
    163: ("...kkkk... ..kwddwk.. .kbyllybk. kbbyyyybbk kbkbyybkbk "
          "kykywwykok kkkbyybkkk .kbyddybk. .kyykkyok. .kkk..kkk."),
    # White t-shirt
    164: ("..kk..kk.. .kwlkklwk. kwwwwwwwlk kwwwwwwllk kwkwwwlklk "
          "kwkwwwlklk kwkwwwlklk klkwwwlkmk kkkwlllkkk ..kkkkkk.."),
    # Jolly roger jumper
    165: ("..kk..kk.. .kmmkkddk. kmdrrrrddk kmrkrrkrdk kmkrrrrkdk "
          "kmkddddkdk kmkrddrkdk kdkdrrdkdk kkkrddrkkk ..kkkkkk.."),
    # Shipmate’s shirt
    166: ("..kk..kk.. .kwbkkblk. kbbbbbbbbk kwwwwwwwlk kbkbbbbkbk "
          "kwkwwwlklk kbkbbbbkbk kwkwwwlklk kkkbbbbkkk ..kkkkkk.."),
    # Midenhall garb
    167: ("...kkkk... ..kmddmk.. .kobbbbbk. kmkobbbkmk kmkbobbkmk "
          "kmkoyookmk kkkbbookkk ..kwbbbk.. ..kbbbdk.. ..kkkkkk.."),
    # Wayfarer’s clothes
    168: ("...kkkk... ..kbddbk.. .kbbbbbdk. kbbwbbbbdk kbkbbbbkdk "
          "kbkooyokdk kbkwbbbkdk kbkwbbbkdk kbkwbbbkdk .kkkkkkkk."),
    # Trodain togs
    169: ("...kkkk... ..kbkkbk.. .kybddbyk. kbyybbyydk kbkybbykdk "
          "kbkodookdk kbkybbykdk kkyybbyokk .kyykkyok. .kkk..kkk."),
    # Somnia clothes
    170: ("..kkkkkk.. .kwbbbogk. kwbbbobbgk kbbbobbbgk .kkobbgkk. "
          "..kooyok.. ..kbbbgk.. .kwbbbbgk. .kwbbbbgk. ..kkkkkk.."),
    # Estard clothes
    171: ("...kkkk... ..kgwlgk.. .kggwlggk. kgggwlggdk kgkggggkdk "
          "kgkooookdk kwkgwlgklk kkggwlgdkk .kggkkgdk. .kkk..kkk."),
    # Zenithian clothes
    172: ("...kkkk... ..kwmmwk.. .kbbwwbbk. kwbbbbbblk kwkbbbbklk "
          "kokoyooklk kokbbbgklk kkkbbbgkkk ..kbbbgk.. ..kkkkkk.."),
    # Tactical vest
    173: ("..kkkkkkk. .kookwwlmk .kokwwllmk kpkwwllkkk kpkoyyokpk "
          "kpkooorkpk kkkooorkkk .kokookrk. .kykyykyk. ..k.kk.k.."),
    # Leather armour
    174: ("..kk..kk.. .kyokkyok. .kyyyyook. .koooorrk. .kyyyyook. "
          "..kowwok.. .kyyyyook. kyokyokyok kyokyokork .kk.kk.kk."),
    # Scale armour, large-scale armour
    175: (".kkk..kkk. kwyykkyygk kyygkkyggk kkkwyyykkk .kwyyyygk. "
          ".kygyygyk. .kyyyyygk. .kyygyygk. ..kyyygk.. ...kkkk..."),
    # Chain mail
    176: (".kkk..kkk. kllmkkllmk klmmmmmmdk kkkwmwmkkk ..kwwwlk.. "
          "..kmmmdk.. .kwmwmwlk. .kwwwwwlk. .kwmwmwlk. ..kkkkkk.."),
    # Mythical armour, victorious armour, glorious armour
    177: (".kkk..kkk. kwwrkkrwlk kwrrpprrlk kkrrrrrrkk .korrrrdk. "
          "..kwwwlk.. .korrrrdk. kwrkrrkrlk kwrkrrkrlk .kk.kk.kk."),
    # Legendary armour
    178: (".kkk..kkk. kwwykkywlk kwyybbyylk kkyyyyyykk .kyyyyyok. "
          "..kwwwlk.. .kyyyyyok. kwykyykylk kwykyykylk .kk.kk.kk."),
    # Dragon warrior armour
    179: ("..kkkkkk.. .kyrrrryk. kwlyrrylmk kkkywwykkk krkylwykrk "
          "krkyrrokrk krklywykrk krywwwyork kryklwkork .kkkkkkkk."),
    # Sacrosanct armour, sacred armour
    180: (".kkk..kkk. kwggkkggwk klgyyyoglk kkkyggokkk ..kyggok.. "
          "..kkyokk.. .kwlyolmk. kwlkggklmk .kkkyokkk. ....kk...."),
    # Veteran’s armour
    181: (".kkk..kkk. kyyokkyyok kyorrrroyk kkorrrrdkk .korrrrdk. "
          "..kyllok.. .koyrryok. kyokrrkyok kyrkrrkrok .kk.kk.kk."),
    # Mirror armour
    182: (".kkk..kkk. kllmkkllmk klmwwwwmdk kkdwwwwdkk .kmwwwlmk. "
          "..kdmmdk.. .klmmmmdk. klmkllkmdk klmkmdkmdk .kk.kk.kk."),
    # Catoptric armour
    183: (".kkk..kkk. kyyokkyyok kyowyyyork kkdyyyydkk .koyyyyok. "
          "..kdoodk.. .kyoooork. kyokyykork kyokorkork .kk.kk.kk."),
    # Gigant armour
    184: (".k.k..k.k. kykykkykyk kyyyyyyyok kkyowwookk ..kyyyok.. "
          "..koddok.. .kyyyyook. kyyokkyook kyykkkkyok .kk....kk."),
    # Liquid metal armour, metal king armour, metal slime armour
    185: (".k..kk..k. kwkkwlkkmk kwwwllwlmk kywwwlllok kkkwwllkkk "
          "..kwyymk.. .kwwllmmk. kywkwlkmok kyykwlkook .kk.kk.kk."),
    # Rusty armour
    186: ("kkk....kkk kookkkkork kkooddookk .krooyook. .kkooodkk. "
          "krkoddokrk krkooodkrk krkoorokrk krkooodkrk .kkkkkkkk."),
    # Silver mail
    187: (".kkk..kkk. kwwlkklmmk kwwwllllmk .kkwwllkk. ..kwllmk.. "
          "..kkyokk.. ...kwlk... ...kwlk... ...kwlk... ....kk...."),
    # Gold mail
    188: (".kkk..kkk. kwyykkyook kwyyyyyook .kkwyyokk. ..kyyook.. "
          "..kkrrkk.. ...kwyk... ...kwyk... ...kwyk... ....kk...."),
    # Platinum mail
    189: (".kkk..kkk. kmlykkylwk kylyyyylyk .kkylwykk. ..kmllmk.. "
          "..kyyyyk.. ..kkywkk.. ...kylk... ...kyok... ....kk...."),
    # Heavy armour
    190: (".kkk..kkk. kwwlkkwlmk kwlmddlmmk kkkwwllkkk ..kwwlmk.. "
          "..kwllmk.. ..klmmmk.. .kyowlmmk. .kyowlmdk. ..kkkkkk.."),
    # Magic armour, enchanted armour
    191: (".kkk..kkk. kwpykkypyk kkppyyppkk .kpyooypk. ..kpyypk.. "
          "..kyyyyk.. .kyoyyoyk. kyokyokyok kyokyokyok .kk.kk.kk."),
    # Ethereal armour
    192: (".kkk..kkk. krmmkkmmrk krmmrrmdrk kkmrddrdkk .kkmrrdkk. "
          "..kmmddk.. .kroooork. krokrrkork krokrrkork .kk.kk.kk."),
    # Dragon mail
    193: (".k.k..k.k. kykykkykyk kggyyyyggk kggyoooggk kgkggggkdk "
          "kgkggddkdk kgkgyogkdk kkggyoggkk .kggyogdk. ..kkkkkk.."),
    # Spiked armour
    194: (".k.k..k.k. kwkwkkwkwk kwwyyyywwk kkwyyyyokk .kyybbyok. "
          ".kkybbokk. ..kyyyok.. ..kwyyok.. ..kyywok.. ...kkkk..."),
    # Iron armour, full plate armour, gigasteel armour
    195: (".kkk..kkk. kwllkkllmk kwlwllwlmk kkwlllmmkk .kwlllmmk. "
          "..kyyyok.. .kwllllmk. kwlkwlklmk kwlkwmklmk .kk.kk.kk."),
    # Ragnar’s armour
    196: ("..kkkkkk.. .krrddwlk. korrrrwlmk kkorrrrdkk .korrrrdk. "
          ".kwlllmmk. krkorrdkrk krkorrdkrk krkorrdkrk .kkkkkkkk."),
    # Alefgard armour
    197: ("..kkkkkk.. .kkrrrrkk. kyybddbyok kbbbbbbbdk kkkbwbbkkk "
          "krkyyyokrk krkybbokrk krkybbokrk krkybbokrk .kkkkkkkk."),
    # Erdrick’s armour
    198: ("kkk.kk.kkk kybkrrkbyk kkbbddbbkk .kybyybyk. .kkyrrykk. "
          "krkbyybkrk krkbbbdkrk krkybyokrk krkybyokrk .kkkkkkkk."),
    # Bronze armour
    199: (".kkk..kkk. kwbbkkbbgk kwbbbbbbgk kkwbbbbgkk .kwbbbbgk. "
          "..klllmk.. .kwbbbbgk. kwbkwbkbgk kwbkwbkbgk .kk.kk.kk."),
    # Holy mail
    200: ("...kkkk... .kkoddokk. kyoooooork kyoyooorrk kmkmlmlkdk "
          "kmkllllkdk kokmlmlkrk kkkllllkkk .kyoooork. ..kkkkkk.."),
    # Fencing frock
    201: ("...kkkk... ..kwmmwk.. .kywrrwyk. kbybrrbydk kwkyyyyklk "
          "kwkbdddklk kkybddbykk .kybddbyk. .krykkyrk. .kkk..kkk."),
    # Nomadic deel
    202: ("...kkkk... .kkroorkk. kyyroorook kyyyrryook kykyyyokok "
          "kykrrrrkok krkyyyokrk kkyyyyookk .krrrrrrk. ..kkkkkk.."),
    # Leather cape
    203: ("...kkkk... ..kyyook.. .kyoooook. kyowggwook kowkggkwok "
          "kowkookwok kowkggkwok kowkgdkwok kowkgdkwok .kkkkkkkk."),
    # Fur poncho
    204: ("...kkkk... ..kwwllk.. .kkwwllkk. .kpppppdk. kwpppppddk "
          "kwpppppddk kppppppddk kkkkkkkkkk ..kyyyok.. ..kkkkkk.."),
    # Velvet cape
    205: ("...kkkk... ..kyyyok.. .kyybbyok. kbbyyyobdk kybwbbbdok "
          ".kyyyyook. .kbwbbddk. .kbwbbddk. .kybbbdok. ..kkkkkk.."),
    # Majestic mantle
    206: ("...kkkk... ..kyyyok.. .kyyrryok. kddyyyoddk kydyyyodok "
          ".kyyyyook. .kpwpppdk. .kpwpppdk. .kopppdok. ..kkkkkk.."),
    # Dark robe, macabre mantle
    207: ("...kkkk... ..kbbbbk.. ..kkddkk.. .kwbbbbbk. kwbbkdbbbk "
          "kbbbkdbbbk kbbbkdbbdk kpbbkdbbpk kppbkdbppk .kkkkkkkk."),
    # Pallium Regale
    208: ("..kkkkkk.. .kyyyyyok. kryybbyork krroyyorrk krkroorkpk "
          "kokrrrrkok krkyrrykpk kpkyrrykpk krkyyyokpk .kkkkkkkk."),
    # Cape of good karma
    209: ("...kkkk... ..kbddgk.. .kobbbbok. kbbbbbbbgk kbbbbbbggk "
          ".kkbbbgkk. ..kbbbgk.. .kbwbbbgk. .kbwbbbgk. ..kkkkkk.."),
    # Templar’s togs
    210: ("..kkkkkk.. .korwwrdk. korrwwrrdk kokryyrkdk kokrwwrkdk "
          "kokwwwwkdk krkddddkdk kkkrddrkkk ..kwkkwk.. ..kk..kk.."),
    # Aliahan clothes
    211: ("...kkkk... .kkpwppkk. kybppppbok kybobbbbok kykbobbkok "
          "kykooyokok kpkbbbdkpk kkbbbbbdkk .kbbbbbdk. ..kkkkkk.."),
    # Gothan robe
    212: ("...kkkk... ..kpwppk.. .kppppppk. kppkllkppk kpkwllmkpk "
          "kpkdoodkpk kpkwllmkpk kpkwllmkpk kpkwlmmkpk .kkkkkkkk."),
    # Divine dress
    213: ("...kkkk... ..kbbbdk.. ..kbwbdk.. .kbddddbk. .kkwwlkbdk "
          "..koookbdk .kwwwlkbdk .kwwwllkbk kbwwwllkbk .kkkkkkkk."),
    # Ascetic robe, saintly robe
    214: ("...kkkk... ..krroyk.. .kyroggyk. kyyrogyyok kykroggkok "
          "kkkroyykkk ..kroyok.. .kyroyyok. .kggyyyok. .kkkkkkkk."),
    # Rogue’s robes
    215: ("...kkkk... ..kmddmk.. .kmddbodk. kbmdboddbk kbkdobdkbk "
          "kbkrrrdkbk kokmbbdkbk kkmmbbddkk .kmmddddk. .kkkkkkkk."),
    # Roguess’s robes
    216: ("...kkkk... ..kmdddk.. .komrrddk. krmorrdrdk kkkdmorkkk "
          "..koooork. ..kdrrdkk. .kmdrrddk. .kmdddddk. .kkkkkkkk."),
    # Fencing jacket
    217: ("..kkkkkk.. .kwlddlwk. krwlgglrrk krrwglrrrk krkrwlrkrk "
          "krkddddkdk krkyddykdk kkryddyrkk .krykkydk. .kkkkkkkk."),
    # Sage’s robe
    218: ("...kkkk... ..kbyybk.. .kwbbbbwk. kbwwoowlbk kbkwgolkbk "
          "kbkwoolkbk kkwwgowlkk .kwwoowlk. .kbwgolbk. ..kkkkkk.."),
    # Silk robe
    219: ("...kkkk... ..kwddlk.. .kwwllwlk. kwwwwwwllk kwkwwwlkmk "
          "kkkbbbbkkk ..kwwllkbk .kwwwllkbk .kwwwllmk. ..kkkkkk.."),
    # Robe of serenity, robe of sweet dreams
    220: ("...kkkk... ..krddrk.. .krryyrrk. krryrryrdk kykrrrrkok "
          "kkkrywrkkk ..kryyrk.. .kryddyrk. .kyddddok. ..kkkkkk.."),
    # Nightmare gown
    221: (".kk....kk. kppkkkkppk kpkmrrmkpk .kkmmmmkpk ..kmppmkk. "
          "..kbbbbk.. .kwbbbbbk. kwbbbbbdkk kbbbbddk.. .kkkkkk..."),
    # Celestria’s gown, Celestria’s raiment
    222: (".kk....kk. kwwkkkkwlk kwkyrrykwk .kkwyywkyk ..kwwllkk. "
          "..kppppk.. .kwppppdk. kwppppddkk kwwyyyyk.. .kkkkkk..."),
    # Dragon robe, Xenlon robe
    223: (".kkkkkkkk. .kygddgyk. ..kgyyok.. .kggbbgok. kggggggook "
          "kwkgggokwk kkkgggokkk .kgggggok. .kwwwwwlk. ..kkkkkk.."),
    # Angel’s robe, archangel’s robe, aeon’s robe
    224: ("...kkkk... ..kryyrk.. .krryyrdk. krrywlorrk krkywlokdk "
          "kykyyyokok kkrywlorkk krryddordk krrykkordk .kkk..kkk."),
    # Seraph’s robe
    225: ("...kkkk... ..kbyybk.. .kbbyybdk. kbbywlobbk kbkywlokdk "
          "kykyyyokok kkbywlobkk kbbyddobdk kbbykkobdk .kkk..kkk."),
    # Kiryl’s clothes
    226: ("...kkkk... ..kooook.. .kgroorgk. kwkggggklk kwkgggdklk "
          "klkryrrkmk kkkgggdkkk .kggwggdk. .kgggggdk. ..kkkkkk.."),
    # Borya’s robe
    227: ("...kkkk... ..kgddgk.. .kggddggk. kwggygddlk kwkyyydklk "
          "kkkgyddkkk ..kggddk.. .kwggdddk. .kgggyddk. ..kkkkkk.."),
    # Torneko’s clothes
    228: ("...kkkk... ..kbwwbk.. .kpblwbpk. kbppbbppbk kwkpwbpkbk "
          "kbkpwbpkbk kwkbwbbkbk kkbwbwbdkk .kbwbwbbk. ..kkkkkk.."),
    # Trode’s robes
    229: ("...kkkk... ..koddok.. .koyddyok. kyoooooork kokowlokrk "
          "kkkmddmkkk ..kyoork.. .kyoooork. .kyoooork. .kkkkkkkk."),
    # Magical robes, enchanted robes
    230: ("...kkkk... ..koppok.. .krwpprrk. krrwpprrrk krrwpprrpk "
          "koywppryok kwkwpprkwk kkrwpprpkk .krwkkrpk. .kkk..kkk."),
    # Ethereal robes
    231: ("...kkkk... ..koddok.. .kmwrrddk. kmdwrrdddk kmdwrrdddk "
          "koywrrdyok kwkwrrdkwk kkdwrrddkk .kdwkkddk. .kkk..kkk."),
    # Flowing dress
    232: ("...kkkk... ..kbddbk.. .kbbwbbbk. kbwbbbbbdk kwwbbbbwwk "
          "kkkppppkkk ..kbpbbk.. .kwbbpwbk. .kwwwpwwk. .kkkkkkkk."),
    # Wizard’s robe
    233: ("..kkkkkk.. .klwwwwlk. .kglwlwgk. kygglwggok kyykrwkook "
          "kkkyryokkk ..kyyyok.. .kywyyook. .kyyyyook. ..kkkkkk.."),
    # Witch’s robe
    234: ("...kkkk... ..kooork.. .koorrrrk. .korggrrk. kdkgggdkrk "
          "kdkppppkrk kdkyggdkrk kkyyggdkrk .kyygggkrk ..kkkkkkk."),
    # Surplice
    235: (".kkk..kkk. kyykkkkyok kybbyybbok kybyyyybok kybbyybbok "
          "kybbyybbok kybbyybdok kybbbbddok kyyyyyyook .kkkkkkkk."),
    # Cannock cloak
    236: (".kkk.kkk.. .kokkkkok. kwggwggwkk kwggwggwok kwgwwwgwok "
          "kwwwrwwwok kwgwwwgwok kwggwggwok kwwwwwwwok .kkkkkkkk."),
    # Strongsam
    237: ("...kkkk... ..krrrrk.. .krwwrrrk. krrrrrrrdk krkrrrdkrk "
          "kwkoyyoklk kkkrryokkk ..krryok.. ..krrydk.. ..kkkkkk.."),
    # Priestess’s pinafore
    238: ("...kkkk... .kkbrrgkk. krryyyyrdk krrryyrrdk krkrrrrkdk "
          "krkrrrrkdk kwkorrokwk kkoorrorkk .kyorroyk. ..kkkkkk.."),
    # Dancer’s dress
    239: ("..kk..kk.. ..kpkkpk.. ..kpyypk.. .kkppppkk. kykooookyk "
          "kykpppykyk kkoppyypkk .kopppppk. .kmmmmddk. ..kkkkkk.."),
    # Maiden’s mantle
    240: ("...kkkk... ..kbwwbk.. .kbbwwbdk. kgbwbbwbgk kgkbwwdkgk "
          "kgkbwwdkgk kkbbwwbdkk .kbbbbbdk. .kbbbbbdk. ..kkkkkk.."),
    # Spangled dress
    241: ("...kkkk... ..kwllmk.. .kpllmmdk. .kkppppkk. ..kpppdk.. "
          "..kpppdk.. .kpppppdk. .kpppppdk. kppppppddk .kkkkkkkk."),
    # Dragon dress
    242: ("...kkkk... ..kgggdk.. .kgwwggdk. kggggggddk kgkgggdkdk "
          "kwkrrrdklk kkkggrdkkk .kggwrddk. .kgggrddk. ..kkkkkk.."),
    # Shimmering dress
    243: (".kk....kk. kwykkkkyok kyywyyyyok kokywyokok kkkwyyokkk "
          "..kwyyok.. .kywyyook. .kywyyook. kyywyyyook kkkkkkkkkk"),
    # Queen’s robe, empress’s robe, princess’s robe
    244: (".kk....kk. kwwkkkkwlk kwlyyyowlk kkkyyyokkk kpkoyyokpk "
          "kwkppppkwk .kkpwppkk. .kpwpppdk. kwwlwwlwlk .kkkkkkkk."),
    # Prince’s pea coat, king’s coat, emperor’s attire
    245: ("..kkkkkk.. .kbwyywbk. kbbwylwbdk kwbbylbddk kbkbylbkdk "
          "kykbbbdkok kkkbyydkkk .kbwyybdk. .kbbkkddk. .kkk..kkk."),
    # Moonbrooke dress
    246: ("...kkkk... ..krrrdk.. .krrrrrdk. .kkwwllkk. kwwwwllllk "
          "krkwwllkrk kkkwwllkkk .kwwwwllk. .krrrrrdk. ..kkkkkk.."),
    # Meena’s robe
    247: ("...kkkk... ...kwgk... ..kooork.. .koooorrk. .kkooorkrk "
          "..kwgorkrk .kyoowgkrk .kyyooorkk kyyyooorrk .kkkkkkkk."),
    # Nera’s dress
    248: ("...k..k... ..kykkok.. ..kwwlok.. ..kyyyok.. ..krrrrk.. "
          "..kyyyok.. .kbbbbbdk. .kyywwyok. krwrrrrrpk .kkkkkkkk."),
    # Milly’s clothes
    249: (".kk....kk. kwbkkkkbok kwlwbblwok .kkwwllkk. ..kwwllk.. "
          ".kooooork. kokppppkok kkbbbbddkk .kbbkkbdk. ..kk..kk.."),
    # Maribel’s clothes
    250: ("...kkkk... ..kogrok.. .krogpork. krogpgdork krkgpgdkrk "
          "kokgpgdkok kkkgpgdkkk .kggpgddk. .korrrrok. ..kkkkkk.."),
    # Jessica’s frock
    251: ("..kkkkkk.. .kppppppk. kppwpppdpk kpkyyyokpk kpkoryokpk "
          "kkkryrrkkk ..krrrdk.. .krrrrrdk. kwwbwwbbbk .kkkkkkkk."),
    # Leather dress
    252: ("..kkkkkk.. .kyoooook. kyyooorook kkkooorkkk ..kyyyok.. "
          "..kyyyok.. .kywyyook. .kywyyook. kyyyyyyook .kkkkkkkk."),
    # Plain dress
    253: ("..kkkkkk.. .kgggggdk. kggggggddk kkkgggdkkk ..kyggdk.. "
          "..kyggdk.. .kyygggdk. .kyygggdk. kyyggggddk .kkkkkkkk."),
    # Summer dress
    254: ("..kkkkkk.. .kwlmmlwk. kwwwwwlblk kkkwwllkkk ..kwwllk.. "
          "..kwwllk.. .kwwwllbk. .kwwwllbk. kwwwwllbbk .kkkkkkkk."),
    # Jaguarment
    255: ("..kkkkkk.. .kymmddok. kyymmddook kkkmmddkkk ..kyydok.. "
          "..kdyyok.. .kyyydook. .kydyyyok. kyyyydyook .kkkkkkkk."),
    # Fizzle-retardant blouse
    256: ("...kkkk... ..kyyook.. .kppddppk. kpppddpppk kpkyppykpk "
          "kykpyypkyk kkkpyypkkk ..kpyopk.. ..kkyokk.. ....kk...."),
    # Femiscyran mail
    257: ("...kkkk... ..kwwlrkk. .kwwllrrwk kwwllmkrlk kwlllmkrkk "
          "kllllmrrk. .kkllmrk.. .kwllmkk.. ..klmmk... ...kkk...."),
    # Brawling byrnie
    258: ("..kkkkkkk. .kgpppwlmk kgpppmllmk kgkwlmmkpk kgkppppkpk "
          "kgkooorkpk kkoyooyrkk .kgooorgk. .kggggddk. ..kkkkkk.."),
    # Holy femail
    259: ("..kkkkkk.. .kwlwllmk. kwwlwllymk kkwlllmmkk krkwllmkrk "
          "krkyoorkrk kkyolmorkk .kyolmork. ..kyoork.. ...kkkk..."),
    # Tint-tastic tutu
    260: (".kkk..kkk. kyrrkkrryk krryyyyrrk .kkyyyokk. .kkooookk. "
          "krkyyyokrk kkyyyyookk kyyyyyyook krrrrrrrdk .kkkkkkkk."),
    # Dancer’s costume
    261: ("...kkkk... ...kwlk... ..kwkkmk.. .kwwllmmk. ..kwllmk.. "
          "..kkddkk.. .korrrrdk. .krrorrdk. krorrorrdk .kkkkkkkk."),
    # Bunny suit
    262: (".kkk..kkk. korrkkrrdk korrddrrdk korrrrrrdk .korrrrdk. "
          ".koryyrdk. .korrrrdk. .koryyrdk. .korkkrdk. ..kk..kk.."),
    # Technicolour tutu
    263: (".kkk..kkk. kybbkkbbyk kbbyyyybbk .kkrrrrkk. .kkyyyokk. "
          "kbkrrrrkbk kkyyyyyokk krrrrrrrdk kbbbbbbbdk .kkkkkkkk."),
    # Dangerous bikini top
    264: ("....kk.... ...kwlk... ..kwkklk.. .kwk..klk. kkwkkkklkk "
          "kwrrkkwrrk krrrwlrrdk krrrkkrrdk .krdkkrdk. ..kk..kk.."),
    # Hot bikini top
    265: ("....kk.... ...kgdk... ..kgkkdk.. .kgk..kdk. kkgkkkkdkk "
          "kwyykkwyyk kyyygdyygk kyyykkyygk .kygkkygk. ..kk..kk.."),
    # Sizzling bikini top
    266: (".......... .kk....kk. kmmk..kmmk kwrmkkmwrk kwrrddwrrk "
          "krrrkkrrdk krrdkkrddk .kmmmmmmk. ..kkkkkk.. .........."),
    # Dangerous bustier
    267: ("..kk..kk.. ..kwkkwk.. .kdwddwdk. .kddwwddk. ..kdwwdk.. "
          "..kdwwdk.. .kddwwddk. .kddwwddk. .kwdwwdwk. ..kkkkkk.."),
    # Silk bustier
    268: ("...kkkk... ...krrk... ..kwkkwk.. .krwkkwrk. .krrwwrdk. "
          "..krwwdk.. ..kwrrwk.. .krrrrrdk. krwrrrrddk .kkkkkkkk."),
    # Divine bustier
    269: ("...kkkk... ...kyok... ..kpkkpk.. .kypkkpok. .kypyypok. "
          "..kpyopk.. ..kyppok.. .kwyyyyok. kwyyyyyook .kkkkkkkk."),
    # Maya’s outfit
    270: ("..kk..kk.. .kwk..kwk. .kwk..kwk. .kwkkkkwk. kwwwkkwwlk "
          "kwwlggwllk kwllkkllmk .klmkklmk. ..kk..kk.. .........."),
    # Bianca’s clothes
    271: ("...kkkk... .kkolmokk. kyyobboork kyokbbkork .kkybbokk. "
          "..kbwmdk.. .kyobbork. .kyobbork. kyyobdoork .kkkkkkkk."),
    # Ashlynn’s clothes
    272: ("...kkkk... ..kbbbdk.. .kobbbdok. .kobbbdok. kdkbbbdkdk "
          "kdkowwokdk .kkbbbdkk. .kwbbbbdk. .kwbbbbdk. ..kkkkkk.."),
    # Stellar suit
    273: ("...kkkk... ..kpyypk.. .kwllllmk. .kkwllmkk. ..kyoork.. "
          ".kyooyork. .koooorrk. kyoyooorrk koooyoorrk .kkkkkkkk."),
    # Fleurette’s frock
    274: ("..kkkkkk.. .kdwkkwdk. .kmdmmddk. ..kmmddk.. ..krrrrk.. "
          "..kwlwlk.. .kmrddrdk. kmdrddrddk kmdrddrddk .kkkkkkkk."),
    # Maid outfit
    275: (".kk.kk.kk. kwlkwwkwlk kldwkkwdlk kmkdwldkmk kkkdwwdkkk "
          "..kmwlmk.. .kdwwwldk. kdwwwwlldk kldllllddk .kkkkkkkk."),
    # Debora’s dress
    276: ("..kkkkkk.. .kwwwwllk. kwwryyrllk kwlrrrrlmk kwkkrrkkmk "
          "kwkybbykmk kwkrrrdkmk kwkrrrdkmk kwkrrrdkmk .kkkkkkkk."),
    # Erinn’s outfit
    277: ("..kkkkkk.. .kbbolbbk. kwbbolbbwk kkkbbbbkkk ..kooork.. "
          "..kwwwlk.. .kwwwwlbk. kbwwwwllbk kbbbbbbbdk .kkkkkkkk."),
    # Patty’s dirndl
    278: (".kk.kk.kk. kwlkwwkwlk kllrkkrlmk .kkrddrkk. ..krdrdk.. "
          "..kroork.. .kroyoork. .kroyoork. krwooowldk .kkkkkkkk."),
    # Sellma’s frock
    279: ("...kkkk... .kkgwwgkk. kggwggwgdk kwkggggklk kwkooorklk "
          "kwkgwwdklk kkggwwddkk .kgwwwwdk. .kgwwwwdk. ..kkkkkk.."),
    # Wedding dress
    280: ("...kkkk... ..kwddlk.. .kwwwlllk. .kkwwllkk. ..kwwllk.. "
          "..kmmmmk.. .kwwlwllk. kwwlwwlllk kwwlwwllmk .kkkkkkkk."),
    # Santa’s little helper suit
    281: ("...kkkk... .kkwwwlkk. korrwwrrdk korrrrrrdk kokrrrrkdk "
          "kwkdyydkwk kkkrrrdkkk .korrrrdk. .kwwwwwlk. ..kkkkkk.."),
    # Combat costume
    282: ("...kkkk... ..kppppk.. .kgppppgk. kyggppgdok kykgwwdkok "
          "kykwwllkok kykgggdkok kkogggddkk .kooyyook. .kkkkkkkk."),
    # Zenithian leotard
    283: (".....kkk.. .kkkkookk. kwbbbbkook kbbbbgkork .kbbbgkork "
          ".kooyokork kbbbbbgkrk kkbbbgkkrk ..kkgk.kk. ...kkk...."),
    # Alena’s dress
    284: ("...kkkk... ..kbwbdk.. .kybbbdok. .kyywyyok. .kkddddkbk "
          "..kyywokbk .kyywyokbk .kyyyyokbk .kbddddkbk ..kkkkkkk."),
    # Fizzle-retardant suit, Fizzle-proof suit
    285: ("...kkkk... ..kyooyk.. .koyddyok. kooyddyork koryddyork "
          "kookyykork kok.kk.krk kok....krk krk....krk .k......k."),
    # Iron cuirass
    286: (".kkk..kkk. .koykkyok. .kokddkok. kbwllllmbk kwwwwwllmk "
          "kwwwwlllmk klwwlllmdk .klllmmdk. .kblllmbk. ..kkkkkk.."),
    # Tortoise shell, tortoiseshell armour
    287: ("..kkkkkk.. .kkoogggk. kwlokgyggk kwlldkggdk kmmmdkgygk "
          "kwlldkggdk kmmmdkgggk .kwldkgdk. ..kkkggk.. ....kkk..."),
    # Silver cuirass
    288: (".kkk..kkk. .koykkyok. .kokddkok. kwlwwwlmdk kywwwlymdk "
          "klyllymmdk .klyymmdk. .kmllmmdk. ..klmmdk.. ...kkkk..."),
    # ---- Headgear
    # Wonder helm, hallowed helm, blessed helm
    14: (".kkkkkk.kk krrwrrkkwk krrrrrrkwk krrrrrkwwk kpwwwrkwlk "
          "kdddrrkllk kdddrrrkk. .kkkrrrrk. ...kwwwwk. ...kkkkkk."),
    # Heavenly helm
    15: ("..kkkkkkkk .kywrrrkwk kyyyyyrkwk kyyyyykwwk kbwwwykwlk "
          "kdddyykllk kdddyyokk. .kkkyyook. ...kwwwwk. ...kkkkkk."),
    # Raging bull helm, minotaur helm
    16: ("kk......kk kwk....kwk kwwkkkkwlk .kkorrrkk. .koyorrrk. "
          ".koyorrrk. .kyyyyyyk. .kyddddyk. .kyyddyok. ..kkkkkk.."),
    # Great helm
    17: ("..kkkkkkk. .koyoyoook ..kkrrkook .krorrrkok krorrrrkok "
          "kyyyyrrkok kdddyrrkk. kdddyrrrk. .kkkyyyyk. ...kkkkkk."),
    # Veteran’s helm
    18: ("...kkkk... ..krrrrkkk .krwrrrkwk krrlllkwwk krrrrrkwlk "
          "kblllykwlk kdddlrywlk kdddlrkllk .kkklllkk. ...kkkkk.."),
    # Skull helm
    19: ("kk......kk kwk.kk.klk kwwkwwkwlk .kwwwwwlk. .kkkwwkkk. "
          ".kkkwwkkk. .kwwkkwlk. ..kwwwlk.. ..kkwlkk.. ...kkkk..."),
    # Liquid metal helm, metal king helm, metal slime helm
    20: (".kk..kkkkk kwk.kwwlbk kwkkwwllk. kwwwwlllbk kwwwwllbk. "
          "kyyyyyllbk kdddyylbk. kdddywllbk .kkkyyyyk. ...kkkkkk."),
    # Rusty helmet
    21: ("..kkkkkk.. .kyyoorkk. kywyoorrrk kyyyoorrkk krrrroorok "
          "kdddroorok kdddroorkk .kkkroorrk ...krrrrrk ....kkkkk."),
    # Iron helmet, steel helmet, gigasteel helmet
    22: ("..kkkkkk.. .kwwllkrk. kwwllllkrk kwlllllmrk kyyyyllmrk "
          "kdddyllmrk kdddyllmrk .kkkyllmrk ...kyyyyk. ...kkkkkk."),
    # Ragnar’s helm
    23: ("..kkkkkkk. .krrrrrrrk ..kkookrrk .koyoookrk koyooookrk "
          "kddddookrk kooooookk. .kooooork. ..kkoorrk. ....kkkk.."),
    # Alefgard helm
    24: ("kk..kkk.kk kokkbbbkok kokwbbbkok kkbwbbbbok kbbbbbbdok "
          "kyyyyybdok kddddybdk. kyyyyybdk. kddddybdk. .kkkkkkk.."),
    # Erdrick’s helmet
    25: ("..kkkkkkkk .kyybbbkok kywybbbkok kyyybbbook kyyybbbok. "
          "kyyyybbdkk kdddybbdyk kdddybbdyk .kkkyyyyk. ...kkkkk.."),
    # Midenhall helm
    26: ("..kkkkkk.. .kbwbbbbk. kbwbbbbbdk kyyyyyyyok kywbyywbok "
          "kybbyybbok kbyykkyydk kbbk..kbdk .kbk..kdk. ..k....k.."),
    # Feather headband
    27: ("......kkk. .....kgggk ....kggwgk ....kgwggk ...kwwggk. "
          ".kkkwwkkk. krkkwkkkrk krwwrrrrrk .krrrrrrk. ..kkkkkk.."),
    # Circlet
    28: ("..kkkkkk.. .kyyyyyyk. kyddddddyk kyyddddyyk kpyyyyyypk "
          ".kppppppk. .kwkwwkwk. ..kwrrwk.. ...krrk... ....kk...."),
    # Battler’s band
    29: (".......... ..kkkkkk.. .kgyyyggk. kggggggggk kgyyyggggk "
          "kggggggggk kgddddddgk .kggggggk. ..kkkkkk.. .........."),
    # Ravishing ribbon
    30: (".......... kkk....kkk kyokkkkyok kyyoyooork kodoyoodrk "
          "koorrrrork kkkoorrkkk ..kokkrk.. .kok..krk. .kk....kk."),
    # Hairband
    31: (".......... ..kkkkkk.. .kyrrrrok. krddddddrk kyrddddrok "
          "kyrrbbrrok krrrrrrrrk .kyyyyook. ..kkkkkk.. .........."),
    # Crown of clarity
    32: (".......... ....kk.... ...kyyk... ..kyrryk.. kkywrryykk "
          "kywyyyyook kyyooooook .koddddok. ..kkkkkk.. .........."),
    # Steely sweatband
    33: (".......... ..kkkkkk.. .kmllllmk. klddddddmk kwlddddlmk "
          "klwwwwwlmk kllwwwllmk .kmllllmk. ..kkkkkk.. .........."),
    # Silver tiara
    34: ("....kk.... kk.kwwk.kk kwkwwwwklk kwwwbbwwlk kwlwbbwllk "
          "kwkwwwwklk kwkkwlkklk krkkrrkkrk kkk.kk.kkk .........."),
    # Golden tiara
    35: ("....kk.... kk.kyyk.kk kykyyyykok kyyyppyyok kyoyppyook "
          "kykyyyykok kykkyokkok kgkkggkkgk kkk.kk.kkk .........."),
    # Gold circlet, star circlet
    36: ("..kkkkkk.. .kyyyyyyk. kyddddddyk kyyddddyyk koyyyyyyok "
          ".kooooook. .kykyykyk. ..kyppyk.. ...kppk... ....kk...."),
    # Aliahan headpiece
    37: (".......... ....kk.... ...kllk... ..klgglk.. kklwggllkk "
          "klwllllmmk kllmmmmmmk .kmddddmk. ..kkkkkk.. .........."),
    # Spellward circlet
    38: ("...k...... ..kyk..... .kywykkkk. kyybbyyyok kywbbyddok "
          "kyyyyyooyk .kybykkkk. ..kyk..... ...k...... .........."),
    # Zenithian helm
    39: ("....kk..kk ...kyk.kyk ..kyok.kok ..kyk.kyok .kkokkkyok "
          "kbbyyykyok kbbyyokyok .kkyookyok ...kkkkyok ......kkk."),
    # Thinking cap, scholar’s circlet
    40: ("...k...... ..kyk..... ..kwykkkk. .kwyyyyyok kyyggyddok "
          "kyyggyddok .kyyyppppk ..kyykkkk. ..kyk..... ...k......"),
    # Warrior’s helm
    41: ("...kkkk... ..kwwllk.. .kwwwllmk. kwwwlllmmk kwwllllmmk "
          "kywyyyyyok kyyyyyyook kyddddddok .koyyyyok. ..kkkkkk.."),
    # Hocus hat
    42: ("...kkkkk.. .kkyyyook. kbkyyooook kbkyoobook kbkyobwbok "
          "kbkooobork kbkrddddrk kbkrddddrk .k.krrrrk. ....kkkk.."),
    # Hermetic hat
    43: ("..kkkkkk.. .krrwwrrk. krwrrrrrrk krrrwwrrrk kwwwwwwwwk "
          "kwddddddlk kkllllllkk kgkkkkkkgk krk....krk .k......k."),
    # Musketeer hat
    44: (".kk....... kwwk...... kwwwk..... .kwwkkkk.. ..kkwrrk.. "
          "..krrrrkkk kkkrrbbkrk krorrrrrrk .krrrrrrk. ..kkkkkk.."),
    # Cavalier hat
    45: ("..kkk..... .kwwlk.... kwwwlkkk.. kwlkkwbbk. .kkkbbbbbk "
          "..kbbbbbbk kkkrrrryyk kbbbbbbyyk .kbbbbbdk. ..kkkkkk.."),
    # Minerva’s mitre
    46: ("....kk.... ...kbbk... ..kbyybk.. .kbyooybk. .kwyooybk. "
          "kbyooooybk kbyyyyyybk kyddddddok .kyyyyook. ..kkkkkk.."),
    # Canny cap
    47: (".......... ..kkkkkk.. .kbwbbbbk. kbwbbbbbdk kbbbbbbbdk "
          "kbbbddddbk kbbddddddk .kbbbbbdk. ..kkkkkk.. .........."),
    # Hunter’s hat
    48: ("....kk.... ...kyok... ..kyoook.. .kyoooork. .kwlwlwlk. "
          "kwwlwlwlmk kwwlwlwlmk klddddddmk .klllmmmk. ..kkkkkk.."),
    # Ear cosy
    49: ("..kkkkkk.. .kpwppppk. kpwpppppdk kwppppppdk kppppppddk "
          "kpddddddpk .kppppddk. kkkkkkkk.. kpwppk.... .kkkk....."),
    # Top hat
    50: (".kkkkkkkk. krwwrrrrrk krwwrrrrrk .krwrrrrk. .krwrrrrk. "
          ".kddwwddk. krrdwwdrrk krddddddrk .krrrrrrk. ..kkkkkk.."),
    # Bandana
    51: ("..kkkk.... .kbwbbk... kbwbbbdk.. kwbbbbdk.. kbbbbbdk.. "
          "kbbbbdkkkk kbdddbkbbk .kdddkkbkk .kbbbbkkbk ..kkkk..k."),
    # Hardwood headwear
    52: ("..kkkkkk.. .kyoroork. .kyoroork. kkyoroorkk koyoroorok "
          "kkyoroorkk .kyyyyyok. kyddddddok .kyyyyook. ..kkkkkk.."),
    # Sun crown, Apollo’s crown
    53: ("....kk.... ...kyyk... ..kkwykk.. .kyywyyok. kyywyyyyok "
          "kbbyyyyook kbyrrrrrok kyrrrrrrok .kyyyyook. ..kkkkkk.."),
    # Trailblazing bandana
    54: ("..kkkk.... .kryryk... kryrrrrk.. krrryrrk.. kryrrrrk.. "
          "krrrrrkkkk kodddokryk .kdddkkrkk .krrrrkkrk ..kkkk..k."),
    # Mercury’s bandana
    55: ("..kkkk.... .kywyyk... kywyyyok.. kwyyyyok.. kyyyyyok.. "
          "kyyyyokkkk kodddokyyk .kdddkkykk .kooookkyk ..kkkk..k."),
    # Feathered cap
    56: ("......kk.. .....kgkk. ..kkkbkkgk .kwwwlkgbk kwwwwllkyk "
          "kwwwlllyk. kwllmmlyk. kwwlllmrk. .kkkkkkkk. .........."),
    # Magical hat, mega-magical hat
    57: ("....kkkk.. ...kwyybk. ...kwyokk. ..kwyyok.. ..kllllk.. "
          ".kyyyyyyk. kyyryyryok kykkyokkok kwkkwbkkwk .k..kk..k."),
    # Witch’s hat
    58: ("......kkk. .....kmddk ....kmdkk. ...kmddk.. ...kmdddk. "
          ".kkyyyddkk kmmyyyydkk kmmmdyyddk .kkmmddkk. ...kkkk..."),
    # Unhappy hat
    59: ("....kkk... ...kywyk.. ...kkyykk. ...kyyyk.. ..kppppk.. "
          "..kwpyyk.. .kwyypppk. kwpppppppk kypypypypk .kkkkkkkk."),
    # Happy hat
    60: ("....kkk... ...kpwpk.. ...kkppkk. ...kgggk.. ..krrrpk.. "
          "..kwrggk.. .kwggrrpk. kwrrrrrrpk kyryryrypk .kkkkkkkk."),
    # Spring breeze hat
    61: ("....kk.... ..kkyykk.. .kggyyggk. kgglyylggk kglgyyglgk "
          "klggoogglk kggdoodggk kgddddddgk .kkkkkkkk. .........."),
    # Summer cloud hat
    62: ("....kk.... ..kkwwkk.. .kbbwwbbk. kbblwwlbbk kblbwwblbk "
          "klbbbbbblk kbbdbbdbbk kbddddddbk .kkkkkkkk. .........."),
    # Autumn shower hat
    63: ("....kk.... ..kkyykk.. .kooyyook. koogyygook kogoyyogok "
          "kgooppoogk koodppdook koddddddok .kkkkkkkk. .........."),
    # Winter sky hat
    64: ("....kk.... ..kkrrkk.. .kpprrppk. kppmrrmppk kpmprrpmpk "
          "kmpprrppmk kppdrrdppk kpddddddpk .kkkkkkkk. .........."),
    # Kiryl’s kamilavka
    65: ("...kkkk... ..kllggk.. .kllllggk. .kyddylgk. .kyddylgk. "
          ".kllllggk. .kggggddk. .kgddddgk. ..kmllmk.. ...kkkk..."),
    # Santa’s hat
    66: ("...kkkk... ..krrrrkk. .krorrrrrk .krorrrkrk krorrrrkwk "
          "kwwwwwlkwk kwwwwwlkk. kwwwwllmk. .klllllmk. ..kkkkkk.."),
    # Holy hat
    67: (".......... ..kkkkkk.. .kgwggggk. kgwgyygggk kggyggygdk "
          "kggggggggk kgggggggdk kddddddddk .kkkkkkkk. .........."),
    # Torneko’s cap
    68: (".......... ...kkkk... ..krwrrk.. .krwrrrrk. krwrrrrrdk "
          "krrrrrrrdk krddddddrk .krrrrddk. ..kkkkkk.. .........."),
    # Yangus’s titfer
    69: ("......k... .k...kyk.. kyk.kyyk.. kyykyyyokk .kwyyyyyyk "
          ".kyyyyyook .kywyoyok. .kyyyyyok. .koooook.. ..kkkkk..."),
    # Erinn’s headkerchief
    70: ("..kkkk.... .koyook... koyooork.. kyoooork.. kooooork.. "
          "koooorkkkk kodddokook .kdddkkokk .kooookkok ..kkkk..k."),
    # Tip-top topper
    71: ("..kkkkkk.. .kwwwwllk. .kwwwwllk. ..kwwwlk.. ..kwwwlk.. "
          ".kkmmmgbkk kwkmmgogwk kwwwwwbglk .kllllllk. ..kkkkkk.."),
    # Proper topper
    72: ("..kkkkkk.. .kmmmmddk. .kmmmmddk. ..kmmmdk.. ..kmmmdk.. "
          ".kkwwwgwkk kmkwwglgmk kmmmmmwgdk .kddddddk. ..kkkkkk.."),
    # Swashbuckler’s bonnet
    73: (".......kk. ......krrk ...kkkkrrk ..kyyyykrk .kybwwbykk "
          "kybbwwbbyk kybwbbwbyk kbbkkkkbbk .kk....kk. .........."),
    # Mitre
    74: ("..kkkkkk.. .kyyyyyok. kyybwwbyok kybbbbbbok kybybbybok "
          "kybyyyybok kybbyybbok kybbyybbok kbddddddbk .kkkkkkkk."),
    # Trodain bandana
    75: ("..kkkk.... .krorrk... krorrrrk.. korrrrrk.. krrrrrrk.. "
          "krrrrrkkkk krdddrkrrk .kdddkkrkk .krrrrkkrk ..kkkk..k."),
    # Gothan turban
    76: ("..kkkkkk.. .kpwpwppk. .kpwpwpdk. kpwwppppdk kdddddpppk "
          "kpwwppppdk kpppddddpk kpddddddpk .kppppddk. ..kkkkkk.."),
    # Estard hood
    77: ("..kkkkkkkk .kgwggggdk kgwgggggk. kgggggggk. kyyygggdk. "
          "kyddyggdk. kyddyggdk. kyddyggdk. .kkkkgdk.. ....kkk..."),
    # Alena’s hat
    78: ("....kk.... ...kppk... ...kwpk... ..kwppdk.. .kwpppppk. "
          "kwppppppdk kpppppppdk .kllllllk. ..kddddk.. ...kkkk..."),
    # Turban
    79: ("..kkkkkk.. .kwlwwlwk. kwwlwwlwlk kwwwyywwlk kllwppwllk "
          "kwwlyylwmk kwlwwwwlmk klddddddmk .kllllmmk. ..kkkkkk.."),
    # Pointy hat
    80: ("....kk.... ...kyyk... ..kooook.. .korrrrok. krrwwllrrk "
          "kwwwwwwllk kllllllmmk .kwwwwllk. ..kddddk.. ...kkkk..."),
    # Slime crown
    81: ("....kk.... ...kwyk... ..kkyykk.. kkpgyygpkk kypgyygpok "
          "kypgyygpok kyyyyyyyok kywyywyook .kooooook. ..kkkkkk.."),
    # Leather hat
    82: ("...kkkk... ..kyyook.. .kywyoook. .kyyyoook. koryyoorrk "
          "koryyoorrk koryyoorrk krddddddrk .kooorrrk. ..kkkkkk.."),
    # Wizard’s hat
    83: ("..kkkkk... .kwyyyykk. kwyyyyyyok kyykkyyyok .kk.kyyyok "
          "....kyyyok ...kyyyyok ...kyyyook ...kddddok ....kkkkk."),
    # Thug’s mug
    84: ("kk......kk kmkkkkkkmk kmywyyokmk .kywyyyok. .kkyyyykk. "
          ".kykyykok. .kyyyyyok. ..kroork.. ..krddrk.. ...kkkk..."),
    # Trodeface
    85: ("kk......kk kgkkkkkkgk kggggggggk .kggggggk. .kwkggkwk. "
          "kggggggggk kggdggdggk kgrrrrrrgk .kggggggk. ..kkkkkk.."),
    # Pumpkin head
    86: ("....kk.... ..kkggkk.. .koyooyrk. koyooooork koykookork "
          "kokkookkrk kokooookrk kookkkkork .koooorrk. ..kkkkkk.."),
    # Skull cap
    87: ("..kkkkkk.. .kwwwwllk. kwwwwwllmk kwwwwwwlmk kwkkwkklmk "
          "kwkkwkklmk kwwwkwwmmk .kwwwwwmk. ..kwkwkmk. ..kkkkkk.."),
    # Tricky turban
    88: ("...kkkk... .kkwrrpkk. .kwrpprrk. krpprrrrpk kprrrrpprk "
          "krrrpprrrk krrddddrpk krddddddrk .krrpprrk. ..kkkkkk.."),
    # Thief’s turban
    89: ("...kkkk... ..kwrrpk.. .kwrpprrk. krpprrrrpk kprrrrpprk "
          "krrddddrrk krddddddpk .krrrrppk. ..krpprk.. ...kkkk..."),
    # Disturbin’ turban
    90: ("...kkkk... .kkwbblkk. .kwbllbbk. kbllbbbblk klbbbbllbk "
          "kbbbllbbbk kbbddddblk kbddddddbk .kbbllbbk. ..kkkkkk.."),
    # Mail coif, mythril coif
    91: ("..kkkkkk.. .klmlmlmk. kmmmmmmmdk klmlmlmldk kmmkkkkmdk "
          "klkkkkkkdk kmkkkkkkdk klkkkkkkdk .kmlmlmdk. ..kkkkkk.."),
    # Moonbrooke hood
    92: ("..kkkkkk.. .krrrrrrk. krwrrrrwrk krrwwwwrrk krrrwwrrrk "
          "krrkkkkrrk krkkkkkkrk krkkkkkkrk .krrkkrrk. ..kkkkkk.."),
    # Maribel’s hood
    93: ("..kkkkkk.. .kyyyyook. kyyooooork kyoyyyoork koykkkkork "
          "kokkkkkkrk kokkkkkkrk .kokkkkrk. ..kooork.. ..kokkrk.."),
    # Dragon warrior helm
    94: ("..kkkkkkkk .kwwlbkyyk kwwlbbbkyk krybbbbyyk kyyyybbbkk "
          "kdddyblbyk kdddybbbyk .kkkyblbk. ...kyyyyk. ...kkkkkk."),
    # Iron mask, filigree mask
    95: ("...kkkkkk. ..kyyyykbk .kwlyyyybk kwwlkyyybk kwwwlkyybk "
          "kddwlwyybk kwwwlkyybk kwwllkyyk. .kkkkyyok. ....kkkk.."),
    # Platinum headgear
    96: ("...kkkk... ..kwwllk.. .kwwlllmk. kwwlwllmmk kwlllllmmk "
          "kyyyyyylmk kddddyylmk kyyyyokmk. .kyyokkmk. ..kkk..k.."),
    # Hades’ helm
    97: (".kk.kkkkk. kyykyyyyok kyyyyookkk krryokppk. kyyokpppk. "
          "kyokppwpk. kdkpppppkk kykkpppyok kyyyyyyok. .kkkkkkk.."),
    # Mythril helm
    98: ("...kkkkkk. ..kwwlkmmk .kwwllkdmk kwwlllkmmk kwwlllkdmk "
          "kbbbllkmmk kdddblkdmk kdddbllkmk .kkkllmmmk ...kkkkkk."),
    # Fur hood
    99: ("..kkkkkk.. .koyyoork. kooowwoork koowwllork kowkkkklrk "
          "kowkkkklrk kowkkkklrk kkowrrwokk kwwbwwblwk .kkkkkkkk."),
    # Slood
    100: ("....kk.... ...kbbk... ..kbwbbk.. .kwwbbwwk. kbwkbbkwbk "
          "kbbbbbbbbk kbddddddbk kbddddddbk .kbbbbbbk. ..kkkkkk.."),
    # Bunny ears
    101: ("kkk....kkk kwwk..kwwk kwrwkkwrlk kwrwkkwrlk .kwrkkrlk. "
          ".kwwkkwlk. .kkwwwlkk. .kllkkmmk. .kkk..kkk. .........."),
    # Cat ears
    102: (".......... kk......kk kdkk..kkdk kdodkkdodk koodkkdook "
          "kooddddook kodkkkkdok kdk....kdk .k......k. .........."),
    # Phantom mask
    103: (".......... kk......kk kwkk..kklk kwwwkkwwlk kwkkwwkklk "
          "kwkkwlkklk .kwwkkllk. ..kk..kk.. .......... .........."),
    # Stellar starflower
    104: ("...kkkk... .kkrwrrkk. krwrrprrrk krrppwrprk kprrwwprrk "
          "krprrrprpk krrppprrpk .krwrrrpk. ..kprrpk.. ...kkkk..."),
    # Fleurette’s floret
    105: ("...kkkkk.. ...kmkmdk. .kkkmlmkkk kmmmlwlmmk .kkklllddk "
          "..kmmkmmkk ..kmdkkmdk ..kmmdkkmk ...kkdk.kk .....k...."),
    # Halo
    106: (".......... ..kkkkkk.. .kbwwwwbk. kwwkkkkwwk kwk....kbk "
          "kwwkkkkbbk .kbwwwbbk. ..kkkkkk.. .......... .........."),
    # Debora’s damasks
    107: (".....kkkk. .kkkkrork. krorkoprrk koprrkrrk. krrrrkkkk. "
          "krrrkrork. .kkkkoprrk ....krrrrk .....krrk. ......kk.."),
    # Malleable mask
    108: ("kkk....kkk kbbk..kbbk kbwbkkbwbk kpbwppwbpk .kpkppkpk. "
          "kbkkppkkbk .kppkkppk. .kypkkpyk. .kyk..kyk. ..k....k.."),
    # Papillon mask
    109: ("kkk....kkk kppk..kppk kpwpkkpwpk kppwppwppk .kpkppkpk. "
          "kpkkppkkpk .kppkkppk. .krpkkprk. .krk..krk. ..k....k.."),
    # Maid’s mop
    110: (".......... ..kkkkkk.. .kwlwwlwk. kwwddddwwk kldkkkkdlk "
          "kwdk..kdwk kldk..kdlk .kdk..kdk. kdk....kdk .k......k."),
    # Silken veil
    111: ("..kkkkkk.. .kwwwwwlk. kwwwlwwwlk kwwkkkkwlk kwkk..kklk "
          "kwwk..kwlk kwlk..kwmk kwk....klk kwk....klk .k......k."),
    # Supernatural specs
    112: (".......... .......... .kkk..kkk. krrrkkrrrk krwlrrwlrk "
          "krllrrllrk .krrkkrrk. ..kk..kk.. .......... .........."),
    # Sharp shades
    113: (".......... .......... .kk....kk. kmmkkkkmdk kmmmmmmmdk "
          "klmmmmmddk .kddkkddk. ..kk..kk.. .......... .........."),
    # Monarchic moustache
    114: (".......... .......... .k..kk..k. kokkookkok kooooyoork "
          "kooookoork .kookkork. ..kk..kk.. .......... .........."),
    # X-ray specs
    115: (".......... .......... .kkk..kkk. kdddkkdddk kdwlddwldk "
          "kdllddlldk .kddkkddk. ..kk..kk.. .......... .........."),
    # Silver specs
    116: (".......... .......... .kkk..kkk. kbbbkkbbbk kbwlbbwlbk "
          "kbllbbllbk .kbbkkbbk. ..kk..kk.. .......... .........."),
    # Somnia hair
    117: (".k.kk.kk.. kbkbbkbbk. kbwbbbbbdk kbbbwbbbdk .kbbbbbbdk "
          "kbbbbbdbdk kbyobobddk .kyooobdk. .kyooook.. ..kkkkk..."),
    # Cannock helm
    118: (".kkkkkkkk. koyoyooork kyoooooork korooorork kggggggggk "
          "kgwlggwlgk kgllggllgk koggkkggrk kyok..kork .kk....kk."),
    # Borya’s bouffant
    119: ("kk.kkkk.kk kwkyyookwk kwwyooowlk .kwoooolk. ..kwoolk.. "
          ".kwwwwwlk. kwwwllwwlk kwlwwwwllk kwkkwlkklk .k..kk..k."),
    # Maya’s mane
    120: ("..kkkkkk.. .kppwwppk. kpppwlpppk kwpplwppwk kpwwggwwpk "
          "kpkoggokpk kpkyoookpk kppkookppk .kppkkppk. ..kkkkkk.."),
    # Meena’s mane
    121: ("..kkkkkk.. .kppwwppk. kpppwlpppk kwpplwppwk kppwggwppk "
          "kppyggoppk kppyoooppk kppkookppk kpk.kk.kpk .k......k."),
    # Bianca’s braid
    122: ("..kkkkkk.. .kywyyyyk. kywyyyyyok kyooyyyyok kyoooyyyok "
          "kyoooyyyok .koookyyok .kkkkyyykk kyoywoyoyk .kkkkkkkk."),
    # Nera’s hair
    123: ("..kkkkkkk. .kbbbbkrrk kbbwbbkrrk kbwbbbbkk. kbobobbdk. "
          "kyooooobdk kyooooobdk .kyooobbdk ..kkkbbdk. .....kkk.."),
    # Carver’s hair
    124: ("...k.k.k.. ..kpkpkpk. ..kpwppk.. .kkppppkk. .kyoppook. "
          "kkyoooorkk koyooooook .kyoooork. .kyooook.. ..kkkkk..."),
    # Milly’s hair
    125: ("..kkkkkk.. .kywyyyyk. kywyywyyok kywyyywyok kyylwwlyok "
          "kyyolloyok kyyooooyok kyyooooyok kyykookyok .kk.kk.kk."),
    # Ashlynn’s hair
    126: ("..kkkkkk.. .krorrork. krorrrrork krorllrork krorooorrk "
          "krryooorrk krryooorrk krrkookrrk krk.kk.krk .k......k."),
    # Kiefer’s hair
    127: ("..kk.kk.k. .kyykyykyk kyywyyyyyk .kywyyyyk. kyyyoyyyyk "
          "kyyooooygk .kyooooyk. kyyooooygk kgkkookkgk .k..kk..k."),
    # Jess’s tresses
    128: (".kkkkkkkk. krkrrorkrk kyrrrorryk krrrrorrrk krryooorrk "
          "krkyoookrk krkyoookrk kkkyoookkk ..kkook... ....kk...."),
    # Templar’s tresses
    129: ("..kkkkk... .kwwlwwk.. kwwlwwwlk. kwlwwwwlk. kwlwowwlk. "
          "kwooowllk. klyooolk.. .kyookklkk ..kkk.klwk .......kk."),
    # Morrie’s mullet
    130: ("...kkkk... ..kyyook.. .kyyooook. .kyoooook. kdyooooodk "
          "kmyooooodk kmdkkkkddk kdkkookkdk .kdkookdk. ..kkkkkk.."),
    # Brown afro
    131: ("..kkkkkk.. .kdododdk. kddddddddk kodododddk kddddddddk "
          "kdoddddddk kddyoooddk .kdyooodk. ..kyoook.. ...kkkk..."),
    # Red afro
    132: ("..kkkkkk.. .krororrk. krrrrrrrrk korororrrk krrrrrrrrk "
          "krorrrrrrk krryooorrk .kryooork. ..kyoook.. ...kkkk..."),
    # ---- Shields
    # Warrior’s shield
    742: ("..kkkkkk.. .kwwwwllk. .kwwrrlmk. .kwrrrrmk. .kwwrrlmk. "
          ".kwwwllmk. .kwwwllmk. ..kwwlmk.. ...kllk... ....kk...."),
    # Shell shield
    743: ("..kkkkkk.. .kggyyggk. kgygddgygk kgdgyygdgk kgygddgygk "
          "kgdgyygdgk kgygddgygk .kdgyygdk. ..kgddgk.. ...kkkk..."),
    # Kitty shield
    744: ("...kkkk... .kkoorrkk. .koyyyyrk. koyrrrryrk kryrwyryrk "
          "kryryoryrk kryrrrrork .kryyoork. .kkrrrrkk. ...kkkk..."),
    # Catty shield
    745: ("...kkkk... .kkwllmkk. .klrrrrmk. klrddddrmk klrdordrmk "
          "klrdrrdrmk klrddddrmk .klrrrrmk. .kkmmmmkk. ...kkkk..."),
    # Light shield
    746: ("...kkkk... .kkwyyykk. .kymmmmok. kymdyydmok kydywbydok "
          "kydobbodok kyddooddok .koddddok. .kkooookk. ...kkkk..."),
    # Platinum shield
    747: ("....kkkkk. ...kyowwwk ..kyowwmwk .kgowwmwwk .kbwwmwwk. "
          ".kbwmwwmk. .kbbwwmk.. .kbbbmk... .kbbkk.... .kkk......"),
    # Tempest shield
    748: (".kkkkkkkk. kwbyyyybwk kbgyyyygbk kkykyykykk kgyyooyygk "
          "kgykkkkygk kkywbbwykk kbgoooogbk kwboooobwk .kkkkkkkk."),
    # Saintess shield
    749: ("...kkkk... .kkooookk. .kopwwpok. .kopwwwok. .kobwpwok. "
          ".kopwpwok. .kopwpwok. ..kopwok.. ..kkookk.. ...kkkk..."),
    # Goddess shield
    750: ("...kkkk... .kkyyyokk. .kymwwmok. .kymwwwok. .kyrwmwok. "
          ".kymwmwok. .kymwmwok. ..kymwok.. ..kkyokk.. ...kkkk..."),
    # Rusty shield
    751: (".kkk..kkk. koodkkoodk korrrrrrdk kooroorodk koooyyoodk "
          "koroooordk .koroordk. ..korrdk.. ...kodk... ....kk...."),
    # Brain drainer, psyche swiper, devilry drinker
    752: ("kkk....kkk kllkkkklmk kkllrrlmkk .kllrrmmk. .klddddmk. "
          "klldlldmmk kmldlldmmk kkklddmkkk ..kklmkk.. ....kk...."),
    # Soul sucker
    753: ("kkk....kkk kyykkkkyok kkyyppyokk .kyyppook. .kyrrrrok. "
          "kyyryyrook koyryyrook kkkyrrokkk ..kkyokk.. ....kk...."),
    # Slime shield
    754: ("....kk.... ...kbbk... ..kwbbbk.. .kwbbbbbk. kbbkbbkbbk "
          "kbbwbbwbbk kbrbbbbrbk kbbrrrrbbk .kbbbbbbk. ..kkkkkk.."),
    # Bronze shield
    755: ("...kkkk... ..klllmk.. .klgllgmk. klggyyggmk klgyrrygmk "
          "klggyyggmk klggllggmk .klgllgmk. ..kllmmk.. ...kkkk..."),
    # Iron shield, steel shield, gigasteel shield
    756: ("..kkkkkk.. .kyyyyyok. kymmyymmok kydyyyydok kyyywwyyok "
          "kydyyyydok kyddyyddok .kydyydok. ..kyyook.. ...kkkk..."),
    # Metal slime shield, liquid metal shield, metal king shield
    757: (".....kkkkk ..kkkwwyok .kywwwllkk .kowwlmlk. .kwwlmllk. "
          ".kwlmllmk. .klmllmyk. kkkllmkok. koykkkkk.. kkkk......"),
    # Erdrick’s shield
    758: (".kkk..kkk. kyyokkyyok kybbbbbbok kyybyybyok kyyyrryyok "
          "kybyyyybok .kybyybok. ..kybbok.. ...kyok... ....kk...."),
    # Scale shield
    759: (".kkkkkkkk. kyyyyyyyok kybgbgbgok kygdgdgdok kygbgbgbok "
          "kydgdgdgok .kygdgdok. ..kygbok.. ...kyok... ....kk...."),
    # White knight’s shield
    760: ("...kkkk... .kkwwwlkk. .kwwwwwlk. kwwwmmwllk kwwmyomllk "
          "kwwmoomlmk kwllmmllmk .kwllllmk. .kkmmmmkk. ...kkkk..."),
    # Enchanted shield, magic shield
    761: (".....kkkk. ...kkyyyyk ..kbwyppok .kybbpppok .kypppwpok "
          "kypppwppok kyppwppok. kyppppok.. kooookk... .kkkk....."),
    # Ethereal shield
    762: (".....kkkk. ...kkrrrrk ..kywrpprk .kryyppprk .krpppoprk "
          "krpppopprk krppopprk. krpppprk.. krrrrkk... .kkkk....."),
    # Empowered shield, power shield
    763: ("...kkkk... .kkyyyykk. .kyoyoyok. kyowwllook kyywbblyok "
          "kyowbbmook kyyllmmyok .kyoyoyok. .kkooookk. ...kkkk..."),
    # Leather shield
    764: ("...kkkk... .kkyyyokk. .kyoooook. kyoorroook kyorwyrook "
          "kyoryorook kooorroook .kooooork. .kkoorrkk. ...kkkk..."),
    # Silver shield
    765: ("...kkkk... .kkwwllkk. .kwlbblmk. kwlwwwwlmk kwbwbbwbmk "
          "klbwbblbmk kllwwlllmk .kllbblmk. .kkmmmmkk. ...kkkk..."),
    # White shield
    766: ("...kkkk... .kkyyyykk. .kywwwwok. kywwyywlok kywywrolok "
          "kywyrrolok kywwoollok .kywlllok. .kkooookk. ...kkkk..."),
    # Pot lid
    767: ("...kkkk... .kkyyyokk. .kddddddk. kyyyyyyyok kddddddddk "
          "kyyyyyyyok kddddddddk .kyyyyook. .kkooookk. ...kkkk..."),
    # Silver platter, platinum platter
    768: (".....kkkk. ...kkwwwlk ..kwwddmwk .kwwdmmlwk .kwdmlwlwk "
          "kwddmwllwk kwdmlllwk. kwmllwwk.. klwwwkk... .kkkk....."),
    # Gold platter
    769: (".....kkkk. ...kkyyyyk ..kyyrroyk .kyyrooyyk .kyroywyyk "
          "kyrrowyyyk kyroyyyyk. kyoyyyyk.. kyyyykk... .kkkk....."),
    # Flame shield
    770: ("....kk.... .kkkrrkkk. krrkyykrrk krrryyrrrk kyrryyrryk "
          "kyyyooyyok kyoybbyook .kyoooook. ..kyyook.. ...kkkk..."),
    # Dragon shield
    771: ("......kkkk ..kkkkkyyk .kggyyyykk .krgggdgk. kggggdggk. "
          "kbwggggdk. kkbbggdkkk kggggdkyyk kykkykkkkk kkk.kk...."),
    # Boss shield, big boss shield
    772: (".kk....kk. kwlkkkklwk klroyyorlk .kryooyrk. .krkookrk. "
          ".kroyyork. .krkkkkrk. klroyyorlk kwlkkkklwk .kk....kk."),
    # Ruinous shield
    773: ("....kkkkk. ...kyyyyok ..kybwyyok ..kyddddok .kybwyyok. "
          ".kyddddok. kybwyyok.. kyddddok.. kyyyyook.. .kkkkkk..."),
    # Ogre shield
    774: ("kkkkkkkkkk kyyygbyyyk kypygbypyk .kkygbykk. .kyygbyyk. "
          "kygggbbbyk kyyggbbyyk .kyygbyyk. ..kkyykk.. ....kk...."),
    # Ice shield
    775: (".kk.kk.kk. kwwkwwkwwk kwbbllbbwk kwblrrlbwk .kwbrrbwk. "
          ".kwbllbwk. ..kwbbwk.. ..kwbbwk.. ...kwwk... ....kk...."),
    # Dark shield
    776: ("kkkkkkkkkk kllldmlllk klrldmlrlk .kkldmlkk. .klldmllk. "
          "kldddmmmlk kllddmmllk .klldmllk. ..kkllkk.. ....kk...."),
    # ---- Gloves
    # Warrior’s gloves
    289: ("....kkkkk. ...kyyoodk ...kyooodk ...kyoodk. ..kyoook.. "
          ".kyyyyyk.. kyyyyyyyk. kyyyyykyok kydydykkok .kkkkk..k."),
    # Gorgeous gloves
    290: ("....kkkkk. ...kyowwlk ...kyoowwk ...kyoowk. ..kydddk.. "
          ".kyooook.. kyooooook. koooookook kododokkok .kkkkk..k."),
    # Mental mittens
    291: ("....kkkkk. ...kllmmdk ...klmmmdk ...klmmdk. ..kldddk.. "
          ".klmmmmk.. klmmmmmmk. kmmmmmkmmk kmdmdmkkmk .kkkkk..k."),
    # Cotton gloves
    292: ("....kkkkk. ...kwwwwlk ...kwwwwlk ...kwwwlk. ..kwlllk.. "
          ".kwwwwwk.. kwwwwwwwk. kwwwwwkwlk kwmwmwkklk .kkkkk..k."),
    # Linen gloves
    293: ("....kkkkk. ...kwlyyyk ...kwllyyk ...kwllyk. ..kwmmmk.. "
          ".kwllllk.. kwllllllk. klllllkllk klmlmlkklk .kkkkk..k."),
    # Leather gloves
    294: ("....kkkkk. ...koooork ...koooork ...kooork. ..korrrk.. "
          ".koooook.. koooooook. koooookork kororokkrk .kkkkk..k."),
    # Riotous wristbands
    295: ("....kkkk.. ...kooork. ..korooork .koooroork koddoorork "
          "kodddorrrk kodddorrk. .koddork.. ..koork... ...kkk...."),
    # Blessed bindings
    296: ("....kkkk.. ...klllmk. ..klmlllmk .kwwlmllmk kwddwlmlmk "
          "kwdddwmmmk kwdddwmmk. .kwddwmk.. ..kwwmk... ...kkk...."),
    # Rubber gloves
    297: ("....kkkkk. ...kmdddlk ...kmdddlk ...kmddlk. ..kmdddk.. "
          ".kmmmmmk.. kmmmmmmmk. kmmmmmkmmk kmdmdmkkmk .kkkkk..k."),
    # Wayfarer’s gloves
    298: ("....kkkkk. ...kwwbbbk ...kwbbbbk ...kwbbbk. ..kbpppk.. "
          ".kbbbbbk.. kbbbbbbbk. kbpbpbkbpk .kkkkk.kpk ........k."),
    # Mayoress’s mittens, marquess’s mittens, monarch’s mittens
    299: ("....kkkkk. ...kpppppk ...kpppppk ...kyyyyk. ..kwwllk.. "
          ".kwwwwwk.. kwwwwwwwk. kwwwwwkwlk kwmwmwkklk .kkkkk..k."),
    # Veteran’s gloves
    300: ("....kkkkk. ...koorrpk ...korrrpk ...korrpk. ..kopppk.. "
          ".korrrrk.. korrrrrrk. krrrrrkrrk krprprkkrk .kkkkk..k."),
    # Enchantress’s gloves
    301: ("....kkkkk. ...kyyrrrk ...kyrrrrk ...kyrrrk. ..kydddk.. "
          ".kyrrrrk.. kyrrrrrrk. krrrrrkrrk krdrdrkkrk .kkkkk..k."),
    # Minister’s mittens
    302: ("....kkkkk. ...kwwyyok ...kwyyyok ...kwyyok. ..kwoook.. "
          ".kwyyyyk.. kwyyyyyyk. kyyyyykyok kyoyoykkok .kkkkk..k."),
    # Glommer’s gloves
    303: ("....kkkkk. ...kyyrrrk ...kyrrrrk ...kyrrrk. ..kydddk.. "
          ".kyrrrrk.. kyrrrrrrk. krrrrrkrrk krdrdrkkrk .kkkkk..k."),
    # Guru’s gloves
    304: ("....kkkkk. ...kwwyyok ...kwyyyok ...kwyyok. ..kwoook.. "
          ".kwyyyyk.. kwyyyyyyk. kyyyyykyok kyoyoykkok .kkkkk..k."),
    # Gloomy gloves, murky mittens
    305: ("....kkkkk. ...kllmmdk ...klmmmdk ...klmmdk. ..kmdddk.. "
          ".krrrmmk.. kryyrmmmk. kmrrmmkmdk kmdmdmkkmk .kkkkk..k."),
    # Matador’s gloves
    306: ("....kkkkk. ...kyyyyok ...kyyyyok ...kyyyok. ..krrrrk.. "
          ".kryryrk.. krrryrrrk. krrrrrkrrk krdrdrkkrk .kkkkk..k."),
    # Apprentice’s gloves, master’s gloves, grandmaster’s gloves
    307: ("....kkkkk. ...kwwwwok ...kwyyywk ...kwyywk. ..kwyyok.. "
          ".kwrrwok.. kowwwoook. koooookook kododokkok .kkkkk..k."),
    # Godly gloves
    308: ("....kkkkk. ...kwwwwbk ...kwbbbwk ...kwbbwk. ..kwbbbk.. "
          ".kwggwbk.. kbwwwbbbk. kbbbbbkbbk kbdbdbkkbk .kkkkk..k."),
    # Zenithian gauntlet
    309: ("....kkkkk. ...kllmmdk ...klmmmdk ...klmmdk. ..kldddk.. "
          ".klmmmmk.. klmmmmmmk. kmmmmmkmmk kmdmdmkkmk .kkkkk..k."),
    # Gothan wristbands
    310: ("....kkkk.. ...klllmk. ..klmlllmk .kwwlmllmk kwddwlmlmk "
          "kwdddwmmmk kwdddwmmk. .kwddwmk.. ..kwwmk... ...kkk...."),
    # Maya’s bracelets
    311: (".....kkk.. ....klwlk. ...kldddmk ..kkkdddmk .kwwwkddmk "
          "kwdddlkmk. kwdddlkk.. kwdddmk... .kllmk.... ..kkk....."),
    # Meena’s bracelets
    312: ("...kkkk... ..klllmk.. .klmddmmk. .kldkkdmk. .klk..kmk. "
          ".kwk..kmk. .kwlkklmk. .kwwllmmk. ..kllmmk.. ...kkkk..."),
    # Heavy handwear
    313: ("....kkkkk. ...klloodk ...klooodk ...kloodk. ..kldddk.. "
          ".klooook.. klooooook. koooookook kododokkok .kkkkk..k."),
    # Silver bracelets
    314: ("....kkkk.. ...klllmk. ..klmlllmk .kwwlmllmk kwddwlmlmk "
          "kwdddwmmmk kwdddwmmk. .kwddwmk.. ..kwwmk... ...kkk...."),
    # Bianca’s bracelets
    315: ("....kkkk.. ...klwwmk. ..klwwwlmk .kwwwwllmk kwddwlllmk "
          "kwdddwlmmk kwdddwmmk. .kwddwmk.. ..kwwmk... ...kkk...."),
    # Nera’s bracelets
    316: ("....kkkk.. ...klllmk. ..klmlllmk .kwwlmllmk kwddwlmlmk "
          "kwdddwmmmk kwdddwmmk. .kwddwmk.. ..kwwmk... ...kkk...."),
    # Carver’s bracers
    317: ("....kkkk.. ...kmmmdk. ..kmmmmddk .kllmmmddk klkklmmddk "
          "klkkklmddk klkkklddk. .klkkldk.. ..kllmk... ...kkk...."),
    # Milly’s bracers
    318: (".....kkkk. ....kllmmk ...kwwlmmk ..kwwllmmk .klwllmmk. "
          "kwwwlmmk.. kwddwmk... kwdddwk... .kwddlk... ..kkkk...."),
    # Ashlynn’s gloves
    319: ("....kkkkk. ...kwwyyok ...kwyyyok ...kwyyok. ..kwoook.. "
          ".kwyyyyk.. kwyyyyyyk. kyyyyykyok kyoyoykkok .kkkkk..k."),
    # Ultramarine mittens
    320: ("....kkkkk. ...kwwbbpk ...kwbbbpk ...kwbbpk. ..kwpppk.. "
          ".kwbbbbk.. kwbbbbbbk. kbbbbbkbbk kbpbpbkkbk .kkkkk..k."),
    # Blindin’ bracers
    321: ("....kkkk.. ...klllmk. ..klmlllmk .kwwlmllmk kwddwlmlmk "
          "kwdddwmmmk kwdddwmmk. .kwddwmk.. ..kwwmk... ...kkk...."),
    # Angelo’s gloves, grandissimo gloves, Kiefer’s gloves
    322: ("....kkkkk. ...kmmmmdk ...kmmmmdk ...kmmmdk. ..kldddk.. "
          ".klmmmmk.. klmmmmmmk. kmmmmmkmmk kmdmdmkkmk .kkkkk..k."),
    # Battler’s bracers
    323: (".....kkkk. ....kyyodk ...kyyoodk ..kyywoodk .kyyowodk. "
          "kyyooodk.. kyddyodk.. kydddydk.. .kyddyk... ..kkkk...."),
    # Einhänder
    324: ("....kkkkk. ...kmmlwdk ...kmmmldk ...kmlldk. ..kmdddk.. "
          ".kmmmmmk.. kwmwmmwmk. kmmmmmkmmk kmdmdmkkmk .kkkkk..k."),
    # Crimson gauntlets
    325: ("....kkkkk. ...kwwrrpk ...kwrrrpk ...kwrrpk. ..kwpppk.. "
          ".kwrrrrk.. kwrrrrrrk. krrrrrkrrk krprprkkrk .kkkkk..k."),
    # Lockpicker’s mitts
    326: ("....kkkkk. ...kyyoodk ...kyooodk ...kyoodk. ..kyoook.. "
          ".kyyyyyk.. kyyyyyyyk. kyyyyykyok kydydykkok .kkkkk..k."),
    # Alefgard gloves
    327: ("....kkkkk. ...koorrdk ...korrrdk ...korrdk. ..kodddk.. "
          ".korrrrk.. korrrrrrk. krrrrrkrrk krdrdrkkrk .kkkkk..k."),
    # Midenhall gloves
    328: ("....kkkkk. ...kbbbbpk ...kbbbbpk ...kbbbpk. ..kbpppk.. "
          ".kbbbbbk.. kbbbbbbbk. kbbbbbkbpk kbpbpbkkpk .kkkkk..k."),
    # Cannock gloves
    329: ("....kkkkk. ...kyyggdk ...kygggdk ...kyggdk. ..kydddk.. "
          ".kyggggk.. kyggggggk. kgggggkggk kgdgdgkkgk .kkkkk..k."),
    # Aliahan gloves
    330: ("....kkkkk. ...kyyoodk ...kyooodk ...kyoodk. ..kydddk.. "
          ".kyooook.. kyooooook. koooookook kododokkok .kkkkk..k."),
    # McRyan’s mittens
    331: ("....kkkkk. ...kwwoork ...kwooork ...kwoork. ..kwrrrk.. "
          ".kwooook.. kwooooook. koooookook kororokkok .kkkkk..k."),
    # Alena’s gloves
    332: ("....kkkkk. ...kyyoork ...kyooork ...kyoork. ..kyrrrk.. "
          ".kyooook.. kyooooook. koooookook kororokkok .kkkkk..k."),
    # Fingerless gauntlets
    333: ("....kkkkk. ...kwwyyok ...kwyyyok ...kwyyok. ..kyoook.. "
          ".kyooook.. kyooooook. kododokook .kkkkk.kok ........k."),
    # Bruiser’s bracers
    334: ("......kkk. ....kkbwwk ...kbbbbwk ..kbbpbbwk .kwwbbpbbk "
          "kwddwbbpbk kwdddwbpbk kldddwpkpk .klddlk.k. ..kkkk...."),
    # Femiscyran fingerwear
    335: ("....kkkkk. ...kwwllmk ...kwlllmk ...kllmrk. ..kyddrk.. "
          ".kyooook.. kyooooook. koooookook kododokkok .kkkkk..k."),
    # Metallic mitts
    336: ("....kkkkk. ...kwwllmk ...kwlmmlk ...kllllk. ..kodddk.. "
          ".kwowook.. koooooook. kododokook .kkkkk.kok ........k."),
    # Light gauntlets, sturdy gauntlets, heavy gauntlets
    337: ("....kkkkk. ...kwwllmk ...kwwllmk ...kwllmk. ..kmmmmk.. "
          ".kwllllk.. kwllllllk. klllllkllk klmlmlkklk .kkkkk..k."),
    # Archer’s armguard
    338: ("....kkkkk. ...klmllmk ...kllmllk ...kmllmk. ..krrrrk.. "
          ".kyooook.. kyooooook. kododokook .kkkkk.kok ........k."),
    # Fingerless gloves
    339: ("....kkkkk. ...kllmmdk ...klmmmdk ...klmmdk. ..kldddk.. "
          ".klmmmmk.. klmmmmmmk. kmdmdmkmmk .kkkkk.kmk ........k."),
    # Somnia gloves
    340: ("....kkkkk. ...kllmmdk ...klmmmdk ...klmmdk. ..kmdddk.. "
          ".kmmmmmk.. kmmmmmmmk. kmdmdmkmmk .kkkkk.kmk ........k."),
    # Leather gauntlets
    341: ("....kkkkk. ...kyyyyyk ...kyowoyk ...kyooyk. ..kyowyk.. "
          ".kyoooyk.. kyyyyyook. koooookook kododokkok .kkkkk..k."),
    # Ethereal gloves
    342: ("....kkkkk. ...krrrrrk ...krdmdrk ...kdrrdk. ..krrrrk.. "
          ".kmddddk.. krrrrrook. koooookook kododokkok .kkkkk..k."),
    # Rusty gauntlets
    343: ("....kkkkk. ...korrryk ...kyyyyyk ...korryk. ..kyyyyk.. "
          ".korrrrk.. krrrrrook. koooookook kododokkok .kkkkk..k."),
    # Vesta gauntlets, Diana gauntlets, Tempestes gauntlets
    344: ("....kkkkk. ...krrrrrk ...krwyyrk ...kryyrk. ..kmmmmk.. "
          ".krwyrmk.. krrrrmmmk. kmmmmmkmmk kmdmdmkkmk .kkkkk..k."),
    # Sol Invictus gauntlets
    345: ("....kkkkk. ...kyyyyok ...kywpyok ...kyppok. ..kooook.. "
          ".kywpyok.. kyyyyyook. koooookook kododokkok .kkkkk..k."),
    # Dragon warrior gloves
    346: ("...kbkkkk. ...kwkwyyk ...kwwwlyk ...kbwlyk. ..kyyyyk.. "
          ".kwwwwbk.. kwwwwwbbk. kwwwwwkwbk kwbwbwkkbk .kkkkk..k."),
    # Iron gauntlets, steel gauntlets, gigasteel gauntlets
    347: ("....kkkkk. ...kwwlyyk ...kwllmyk ...kwlmyk. ..kyyyyk.. "
          ".kwllmyk.. kyyyyyook. koooookook kododokkok .kkkkk..k."),
    # Erdrick’s gauntlets
    348: ("....kkkkk. ...kwbbbyk ...kyyyyyk ...kwbbyk. ..kyyyyk.. "
          ".kwbbbbk.. kbbbbbook. koooookook kododokkok .kkkkk..k."),
    # Metal slime gauntlets, liquid metal slime gloves, metal king slime gloves
    349: ("....kkkkk. ...kyyyyok ...kywlyok ...kyllok. ..kyyook.. "
          ".kywwlok.. koooooowk. kwwwwwkwlk kwmwmwkklk .kkkkk..k."),
    # Magic mittens, enchanted gloves
    350: ("....kkkkk. ...kyyyyyk ...kypwpyk ...kpyypk. ..kyyyyk.. "
          ".kwppppk.. kyyyyyook. koooookook kododokkok .kkkkk..k."),
    # ---- Legwear
    # Somnia shorts
    351: (".......... .kkkkkkkk. .kddddddk. .kwpppppk. .kwpppppk. "
          "kwppddppdk kwpdkkwpdk kwpdkkwpdk .kkk..kkk. .........."),
    # Boxer shorts
    352: (".......... .kkkkkkkk. .kmmmmmmk. .kwbwwbwk. .kwbwwbwk. "
          "kbwbwwbwbk kbwbkkbwbk kbwbkkbwbk .kkk..kkk. .........."),
    # Leather kilt
    353: ("..kkkkkk.. .kddddddk. .kyoowmmk. .kyoowodk. kyooowoodk "
          "kyooowoodk kyoowooodk kyoowooodk kwwwwwwwwk .kkkkkkkk."),
    # Femiscyran bottoms
    354: ("kkkkkkkkk. krrrwrrrk. .krrrrrk.. ..krrrk... .kkkkkkk.. "
          "krrk.krrk. kwlk.kwlk. klmk.klmk. kwlk.kwlk. .kk...kk.."),
    # Chainmail socks
    355: (".kkkkkkkk. .klmmmmdk. .kmmmmmdk. .kmmkkmdk. .kkkkkkkk. "
          ".kwlkkwlk. .kmwkkmwk. .klmkklmk. .kwlkkwlk. .kkk..kkk."),
    # Pop socks
    356: ("kkkkkkkkk. kbbbwbbpk. .kbbbbpk.. ..kbbpk... .kkkkkkk.. "
          "kwwk.kwwk. krrk.krrk. kwlk.kwlk. kwlk.kwlk. .kk...kk.."),
    # Zenithian leggings
    357: ("kkkkkk.kk. kbwbbpkkok kpbbpkkoyk .kbpk.koyk ..kk.koyok "
          "....kkoyok .kkkkkoyok kywyokoyok kokkokoork .kkkk.kkk."),
    # Warrior’s trousers
    358: (".kkkkkkkk. .kddddddk. .korrrrrk. .korrrrrk. .korrrrrk. "
          "kwlmkkwlmk kmwlkkmwlk kwlmkkwlmk korrkkorrk .kkk..kkk."),
    # Nicker’s knickers
    359: (".kkkkkkkk. .kddddddk. .kwllllmk. .kwllllmk. .kwlmmlmk. "
          "kwlmkkwlmk kwlmkkwlmk kwllkkwllk .kmmkkmmk. ..kk..kk.."),
    # Tussler’s trousers
    360: (".kkkkkkkk. .kppppppk. .kwbbbbpk. .kwbbbbpk. .kwbppbpk. "
          "kwbpkkwbpk kwbpkkwbpk kwbbkkwbbk .kppkkppk. ..kk..kk.."),
    # Wizard’s trousers, blessed bottoms
    361: (".kkkkkkkk. .kppppppk. .kppwpppk. .klpwppdk. .klpwppdk. "
          "klmpkkpmdk klmpkkpmdk klmmkklmdk .kddkkddk. ..kk..kk.."),
    # Loud trousers, fancy pants
    362: (".kkkkkkkk. .kppppppk. .kwrrrrpk. .kwrrrrpk. .kwrpprpk. "
          "kwrpkkwrpk kwrpkkwrpk kwrpkkwrpk kwrpkkwrpk .kkk..kkk."),
    # Battle britches
    363: (".kkkkkkkk. .kddddddk. .kygggggk. .kygggggk. .kygggggk. "
          "kyggkkyggk kyggkkyggk kyggkkyggk .kggkkggk. ..kk..kk.."),
    # Swordsman’s slacks
    364: (".kkkkkkkk. .kppppppk. .kwbbbbpk. .kwbbbbpk. .kwbppbpk. "
          "kwbpkkwbpk kwbpkkwbpk kwbpkkwbpk kwbpkkwbpk .kkk..kkk."),
    # Red tights
    365: (".kkkkkkkk. .kddddddk. .krorrork. .krorrork. .krorrork. "
          "krorkkrork krorkkrork krorkkrork krorkkrork .kkk..kkk."),
    # Green tights
    366: (".kkkkkkkk. .kddddddk. .kgyggygk. .kgyggygk. .kgyggygk. "
          "kgygkkgygk kgygkkgygk kgygkkgygk kgygkkgygk .kkk..kkk."),
    # Steppe steppers
    367: (".kkkkkkkk. .kggggggk. .kwbbbbgk. .kwbbbbgk. .kwbggbgk. "
          "kwbgkkwbgk kwbgkkwbgk krrrkkrrrk kwbgkkwbgk .kkk..kkk."),
    # White tights
    368: (".kkkkkkkk. .kooooook. .kwywwywk. .kwywwywk. .kwywwywk. "
          "kwywkkwywk kwywkkwywk kwywkkwywk kwywkkwywk .kkk..kkk."),
    # Cotton trousers
    369: (".kkkkkkkk. .kddddddk. .kyyyyyok. .kyyyyyok. .kyyooyok. "
          "kyyokkyyok kyyokkyyok kyyykkyyyk .kookkook. ..kk..kk.."),
    # Training trousers, tracky bottoms
    370: (".kkkkkkkk. .kddddddk. .kyoooook. .kyoooook. .kyoooook. "
          "kyookkyook kyookkyook kyookkyook .kwlkkwlk. ..kk..kk.."),
    # Celestial stockings
    371: (".kkkkkkkk. .kddddddk. .kooooodk. .kooooodk. .kooddodk. "
          "kywykkywyk koookkoook kywykkywyk koookkoook .kkk..kkk."),
    # Boomer briefs
    372: (".......... .kkkkkkkk. kppppppppk kbwbbbbwpk kbwbbbbwpk "
          ".kbwbbwpk. ..kkbbkk.. ...kkkk... .......... .........."),
    # Wonder pants
    373: (".......... .kkkkkkkk. kppppppppk kryrrrrypk kryrrrrypk "
          ".kryrrypk. ..kkrrkk.. ...kkkk... .......... .........."),
    # Iron kneecaps, steel kneecaps, gigasteel kneecaps
    374: (".kkkkkkkk. .kddddddk. .klmmmmlk. .kdmmmmdk. .klmddmdk. "
          "kwwlkkwwlk kwlmkkwlmk kdldkkdldk kdmdkkdmdk .kkk..kkk."),
    # Transparent tights
    375: (".kkkkkkkk. .kppppppk. .kbwbbwbk. .kbwbbwbk. .kbwbbwbk. "
          "kbwbkkbwbk kbwbkkbwbk kbwbkkbwbk kbwbkkbwbk .kkk..kkk."),
    # Dragon trousers
    376: (".kkkkkkkk. .kddddddk. .klmmmmdk. .klmmmmdk. .klmddmdk. "
          "klmdkklmdk klmdkklmdk krorkkorok koyokkoyok .kkk..kkk."),
    # Combat trousers
    377: (".kkkkkkkk. .kooooook. .kwyyyyok. .kwyyyyok. .kwyooyok. "
          "kwyokkwyok kwyokkwyok kwyykkwyyk .kookkook. ..kk..kk.."),
    # Tantric trousers
    378: (".kkkkkkkk. .kggggggk. .kwllllgk. .kwllllgk. .kwlgglgk. "
          "kwlgkkwlgk kwlgkkwlgk kwllkkwllk .kggkkggk. ..kk..kk.."),
    # Sturdy slacks, impregnable leggings
    379: (".kkkkkkkk. .kddddddk. .kpmmmmpk. .kymmmmyk. .kpmddmpk. "
          "kymdkkdmyk kpmdkkdmpk kymdkkdmyk kpppkkpppk .kkk..kkk."),
    # Invincible trousers, immortal trousers, eternity trousers
    380: (".kkkkkkkk. .krrrrrrk. .krwrrwrk. .klmmmmdk. .klmddmdk. "
          "kwwlkkwwlk korrkkorrk korrkkorrk kwwlkkwwlk .kkk..kkk."),
    # Infinity trousers
    381: (".kkkkkkkk. .kbbbbbbk. .kbywwybk. .klmmmmdk. .klmddmdk. "
          "kyyokkyyok kwbbkkwbbk kwbbkkwbbk kyyokkyyok .kkk..kkk."),
    # Cannock trousers
    382: (".kkkkkkkk. .kddddddk. .klmmmmdk. .klmmmmdk. .klmddmdk. "
          "klmdkklmdk klmdkklmdk klmdkklmdk klmdkklmdk .kkk..kkk."),
    # Kiryl’s trousers
    383: (".kkkkkkkk. .kooooook. .kwwwwwyk. .kwwwwwyk. .kwwyywyk. "
          "kwwykkwwyk kwwykkwwyk kwwwkkwwwk .kyykkyyk. ..kk..kk.."),
    # Torneko’s trousers
    384: (".kkkkkkkk. .kddddddk. .kbbbbbpk. .kbbbbbpk. .kbbppbpk. "
          "kbbpkkbbpk kbbpkkbbpk kbbbkkbbbk .kppkkppk. ..kk..kk.."),
    # Carver’s shorts
    385: (".......... kkkkkkkkkk kggggggggk kmgyggygmk klgyggygdk "
          ".kkgyygkk. ..kgyygk.. ...kkkk... .......... .........."),
    # Milly’s pants
    386: (".kkkkkkkk. .kppppppk. .kwwwwwbk. .kwwwwwbk. .kwwbbwbk. "
          "kwwbkkwwbk kwwbkkwwbk kwwwkkwwwk .kbbkkbbk. ..kk..kk.."),
    # Kiefer’s trousers
    387: (".kkkkkkkk. .kddddddk. .klmmmmdk. .klmmmmdk. .klmddmdk. "
          "klmdkklmdk klmdkklmdk korrkkorrk korrkkorrk .kkk..kkk."),
    # Cor blimey trousers
    388: (".kkkkkkkk. .kddddddk. .kbgbbgbk. .kbgbbgbk. .kbgbbgbk. "
          "kbgbkkbgbk kbgbkkbgbk kbgbkkbgbk .kggkkggk. ..kk..kk.."),
    # PASSION tights
    389: (".kkkkkkkk. .kddddddk. .korryggk. .korryggk. .korryggk. "
          "korrkkyggk korrkkyggk korrkkyggk korrkkyggk .kkk..kkk."),
    # Stellar stockings
    390: (".kkkkkkkk. .kwyyyyok. .kyyyyyok. .kyykkyok. .kkkkkkkk. "
          ".klmkklmk. .klmkklmk. .klmkklmk. .kmdkkmdk. .kkk..kkk."),
    # Fleurette’s chaussettes
    391: (".kkkkkkkk. .klmmmmdk. .kmmmmmdk. .kmmkkmdk. .kkkkkkkk. "
          ".kwwkkwwk. .kddkkddk. .kwwkkwwk. .kddkkddk. .kkk..kkk."),
    # Toughie trousers
    392: (".kkkkkkkk. .kddddddk. .klmwwmdk. .klmddmdk. .klmwwmdk. "
          "klmdkklmdk klmdkklmdk klmdkklmdk klmdkklmdk .kkk..kkk."),
    # Templar’s trousers
    393: (".kkkkkkkk. .kddddddk. .korrrrrk. .korrrrrk. .korrrrrk. "
          "kywwkkwwyk kwwlkklwwk kywwkkwwyk kwwlkklwwk .kkk..kkk."),
    # Dragon warrior trousers
    394: (".kkkkkkkk. .kwbyybbk. .kwyooybk. .klmmmmdk. .klmddmdk. "
          "kyyokkyyok kwbbkkwbbk kyyokkyyok kwbbkkwbbk .kkk..kkk."),
    # Aquila’s trousers
    395: (".kkkkkkkk. .kddddddk. .klmmmmdk. .klmmmmdk. .klmddmdk. "
          "klmdkklmdk klmdkklmdk klmmkklmmk .kddkkddk. ..kk..kk.."),
    # Swinedimples slacks
    396: (".kkkkkkkk. .kddddddk. .kmoyyomk. .klmmmmdk. .klmddmdk. "
          "klmdkklmdk klmdkklmdk klmdkklmdk kyyokkyyok .kkk..kkk."),
    # White tuxedo trousers
    397: (".kkkkkkkk. .kmmmmmmk. .kwwwwwlk. .kwwwwwlk. .kwwllwlk. "
          "kwwlkkwwlk kwwlkkwwlk kwwlkkwwlk kwwlkkwwlk .kkk..kkk."),
    # Santa’s slacks
    398: (".kkkkkkkk. .kddddddk. .korrrrrk. .korrrrrk. .korrrrrk. "
          "korrkkorrk korrkkorrk korrkkorrk .krrkkrrk. ..kk..kk.."),
    # Skeletal slacks
    399: (".kkkkkkkk. .kddddddk. .kwwwwwwk. .kdwddwdk. .kdwddwdk. "
          "kdwdkkdwdk kwwwkkwwwk kdwdkkdwdk kdwdkkdwdk .kkk..kkk."),
    # Pirate pantaloons
    400: (".kkkkkkkk. .kddddddk. .kbybbybk. .kybbbbyk. .kbbddbdk. "
          "kbbdkkbbdk kwbbkkwbbk kbbbkkbbbk .kydkkdyk. ..kk..kk.."),
    # Blue jeans
    401: (".kkkkkkkk. .kmmmmmmk. .kmbbbbmk. .kbbbbbmk. .kbbmmbmk. "
          "kbwmkkbwmk kbwmkkbwmk kbwmkkbwmk kbbmkkbbmk .kkk..kkk."),
    # Trinity tights
    402: (".kkkkkkkk. .kddddddk. .koyooyok. .koyooyok. .koyooyok. "
          "koyokkoyok koyokkoyok koyokkoyok koyokkoyok .kkk..kkk."),
    # Midenhall trousers
    403: (".kkkkkkkk. .kddddddk. .klmmmmdk. .klmmmmdk. .klmddmdk. "
          "klmdkklmdk klmdkklmdk klmdkklmdk klmdkklmdk .kkk..kkk."),
    # Alefgard trousers
    404: (".kkkkkkkk. .krrrrrrk. .kyoooork. .kyoooork. .kyorrork. "
          "kyorkkyork kyorkkyork kyorkkyork kyorkkyork .kkk..kkk."),
    # Aliahan trousers
    405: (".kkkkkkkk. .kooooook. .kwyyyyok. .kwyyyyok. .kwyooyok. "
          "kwyokkwyok kwyokkwyok kwyokkwyok kwyokkwyok .kkk..kkk."),
    # Zenithian trousers
    406: (".kkkkkkkk. .kddddddk. .kwllllbk. .kwllllbk. .kwlbblbk. "
          "kwlbkkwlbk kwlbkkwlbk kwllkkwllk .kbbkkbbk. ..kk..kk.."),
    # Estard trousers
    407: (".kkkkkkkk. .kddddddk. .kgbbbbdk. .kgbbbbdk. .kgbddbdk. "
          "kgbdkkgbdk kgbdkkgbdk kgbdkkgbdk kgbdkkgbdk .kkk..kkk."),
    # Trodain trousers
    408: (".kkkkkkkk. .kddddddk. .kyyyyygk. .kyyyyygk. .kyyggygk. "
          "kyygkkyygk kyygkkyygk kyyykkyyyk .kggkkggk. ..kk..kk.."),
    # Sorcerer’s slacks
    409: (".kkkkkkkk. .krrrrrrk. .krrwrrrk. .kprwrrpk. .kwrrrrpk. "
          "kwprkkrppk kwpykkyppk kwppkkwppk .kppkkppk. ..kk..kk.."),
    # Slick slacks
    410: (".kkkkkkkk. .kddddddk. .klmmmmdk. .klmmmmdk. .klmddmdk. "
          "klmdkklmdk klmdkklmdk klmmkklmmk .kddkkddk. ..kk..kk.."),
    # Fishnet stockings
    411: ("...kkkk... .kkkwwkkk. kddddddddk kllddddllk kllmddmllk "
          "kllmkkmllk .kllkkllk. .kllkkllk. .kmlkklmk. ..kk..kk.."),
    # Dangerous midriff wrap
    412: ("..kkkkkkk. .krrrrrrkk .kwwwwwrwk .kwwwwwrrk kwwrwwrrkk "
          "kwrrrwwrrk kwwrwwrrk. krwwwrrk.. krrrrkk... .kkkk....."),
    # Hot bikini bottoms
    413: (".......... .kk....kk. kggkkkkggk kgggyygggk .kgyyyygk. "
          "..kgyygk.. ...kggk... ....kk.... .......... .........."),
    # Sizzling bikini bottoms
    414: (".......... .kk....kk. kmmkkkkmmk kdmmmmmmdk .krwwwwrk. "
          "..krwwrk.. ...krrk... ....kk.... .......... .........."),
    # Swinedimples skirt
    415: (".......... ..kkkkkk.. ..kddddk.. .klmlmmdk. .klmlmmdk. "
          "klmmlmmmdk klmmlmmmdk kyyyyyyyyk .kkkkkkkk. .........."),
    # Red skirt
    416: (".......... ..kkkkkk.. ..kddddk.. .kororrrk. .kororrrk. "
          "korrorrrrk korrorrrrk krrrrrrrrk .kkkkkkkk. .........."),
    # Blue skirt
    417: (".......... ..kkkkkk.. ..kddddk.. .kbdbbbdk. .kbdbbbdk. "
          "kbbdbbbbdk klbbbbbblk kbllllllbk .kkkkkkkk. .........."),
    # Kiltlet
    418: (".......... ..kkkkkk.. ..kddddk.. .kbybbybk. .kgyggygk. "
          "kbbybbybbk kggyggyggk kbbybbybbk .kkkkkkkk. .........."),
    # Maya’s bottoms
    419: (".kkkkkkkk. .kwlmwlmk. .kgwoomlk. .kgooomlk. .kyoykook. "
          "kyoyokoyok kyoyokoyok kyoyokoyok koyookkkkk .kkkk....."),
    # Denim skirt
    420: (".......... ..kkkkkk.. ..kmmmmk.. .kwbybbmk. .kwbybbmk. "
          "kwbbybbbmk kwbbybbbmk kbybyybybk .kkkkkkkk. .........."),
    # Blue knickers
    421: (".......... .kk....kk. kbbkkkkbbk kpbbbbbbpk .kpbwwbpk. "
          "..kpbbpk.. ...kppk... ....kk.... .......... .........."),
    # Black knickers
    422: (".......... .kk....kk. kmmkkkkmmk kdmmmmmmdk .kdmllmdk. "
          "..kdmmdk.. ...kddk... ....kk.... .......... .........."),
    # Springtime skirt
    423: (".......... ..kkkkkk.. ..krrrrk.. .kwrwwrrk. .kwrwwrrk. "
          "kwwrwwrwrk kwwrwwrwrk krrrrrrrrk .kkkkkkkk. .........."),
    # Snazzy skirt
    424: (".......... ..kkkkkk.. ..krrrrk.. .krryyrrk. .kryppyrk. "
          "kyywppwyyk kppwppwppk kppppppppk .kkkkkkkk. .........."),
    # Magical skirt
    425: (".......... ..kkkkkk.. ..kooook.. .kyywyyok. .kywyyyok. "
          "kyyrooryok kyrooooryk kwroooorwk .kkkkkkkk. .........."),
    # Seabreeze skirt
    426: (".......... ..kkkkkk.. ..kggggk.. .kwbwbbgk. .kwbwbbgk. "
          "kwbbwbbbgk kwbbwbbbgk kwwwwwwwwk .kkkkkkkk. .........."),
    # Alena’s tights
    427: (".kkkkkkkk. .kddddddk. .kmlmmldk. .kmlmmldk. .kmlddldk. "
          "kmldkkmldk kmldkkmldk kmldkkmldk kmldkkmldk .kkk..kkk."),
    # ---- Accessories
    # Strength ring
    515: ("....kkkkk. ...kypryok ..kyrwrpok .kwyprpyok .kyykkkkyk "
          "kwyk..kyok kyk..kwyk. kokkkwyok. kooyyyok.. .kkkkkk..."),
    # Tough guy tattoo
    516: (".k..kk..k. kwkkwwkkwk kywkyykwyk kyywyywyok .kyyoyoyk. "
          ".kwyoooowk ..kwwyook. ...kkyok.. ....koowk. .....kkk.."),
    # Raging ruby
    517: ("....kk.... ...kyyk... kkkyyyykkk kbyyrryybk kbyowrrybk "
          "kbyrrrrybk kybyrpybyk .kbyyyybk. ..kkkkkk.. .........."),
    # Mighty armlet
    518: ("...kkkk... .kkwwwwkk. kwbbwwbbmk kwbbwwbbmk kwbbyobbmk "
          "kwbboobbmk kwbbwwbbmk kwbbwwbbmk .kkmmmmkk. ...kkkk..."),
    # Gold bracer
    519: ("...kkkk... .kkyyyykk. kyykkkkyyk kykkkkkkyk kwykkkkyok "
          "kwyyyyyyok kwoyyyyook kwyooooyok .kyyyyyok. ..kkkkkk.."),
    # Slime earrings
    520: ("....kkkk.. ...kmkkmk. ...kk.kmk. ....kkkk.. ...kwbk... "
          "..kwbbbk.. .kbkbbkbk. .kbbbbbbk. .kbrrrrdk. ..kkkkkk.."),
    # Dragon scale
    521: (".kk....kk. kgmk..kmgk .kmmkkmmk. ..kkmmkk.. .krorrork. "
          ".krorrork. .krorrork. ..korrok.. ...krrk... ....kk...."),
    # Gold ring
    522: ("...kkkkk.. ..kwwyyyk. .kwwykkyok kwwyk.kkok kwyk...kyk "
          "kwyk..kyok kykk..kwyk kyokkkwyk. .koyywyk.. ..kkkkk..."),
    # Ruby of protection
    523: ("kkkk...... kypk...... kykkkkkk.. kkywyyyok. .kyrrrpok. "
          ".kyrwrpok. .kyrrppok. .kyoooookk ..kkkkkpyk ......kkkk"),
    # Bunny tail
    524: ("...kkk.... .kkwwwkk.. .kwwwwwlk. kwwwwwwllk kwwwwwwllk "
          "kwwwwwlllk .kwwwlllk. .kklllkkk. ...kkkkbbk .......kk."),
    # Pink pearl
    525: ("....kkkk.. ...kwwrrk. ..kwwwrrrk ..kwwrrrrk .kkwrrrrpk "
          "kwlkrrrpkk kwk.kkkllk klkkkklwk. kmlllwlk.. .kkkkkk..."),
    # Bow tie
    526: (".......... ..kkkkkk.. .kbbbbbbk. kkkkkkkkkk kwbkkkkbbk "
          "kbbbddbbbk kbbbddbbbk kbbdkkbbdk kkkk..kkkk .........."),
    # Utility belt
    527: ("...kkkk... ..kooook.. ..kokkok.. .kkkkkkkk. kooooooook "
          "koooyyoook kwbboobbgk kwbbbbbbgk kbbbbbbggk .kkkkkkkk."),
    # Agility ring
    528: ("......k... .....kwkkk ....kwlkwk ..kkwwgwlk .kwlkwlwkk "
          "kwlkkwkmwk kwk..kklk. kmkkkklmk. kmlllwmk.. .kkkkkk..."),
    # Meteorite bracer
    529: (".......... ...kkkk... .kkyyyykk. kyykkkkyyk kyykkkkyyk "
          "kwyyyyyyok kgyybbyygk koyyyyyyok .kkooookk. ...kkkk..."),
    # Sorcerer’s ring
    530: ("....kkkkk. ...kyygpok ..kywgggok .kyypgpyok .kyokkkkpk "
          "kypk..kypk kyk..kypk. kokkkypok. kopyyook.. .kkkkkk..."),
    # Gold rosary
    531: (".k...kk... kwk.kwyk.. .kwk.kkyk. ..kwk.kyk. .k.kykkok. "
          "kwk.kykok. kykkkkokk. .kyyyokyok ..kkkkkyok .......kk."),
    # Rosary
    532: ("...kkkk... .kkbwwbkk. .kwkkkkwk. kbk....kbk kbk....kbk "
          "kwk....kwk .kbkkkkbk. .kkbwwbkk. ...kbbk... ....kk...."),
    # Sorcerer’s stone
    533: ("kkkkk..... kwggbk.... kggggkkkk. kggbbyyyok kbbbykkkok "
          ".kkyk..kyk ..kyk..kok ..kokkkyok ...kwyyok. ....kkkk.."),
    # Brainy bracer
    534: ("..kkkkkk.. .kwywwywk. kwdkkkkdlk kwykkkkylk .kwwyywlk. "
          "kwywbbwylk kwywbbwylk kwwwyywwlk .klwyywlk. ..kkkkkk.."),
    # Life bracer
    535: ("....kk.... .kkkyykkk. kyykkkkyok kywyyyyook kyrryyrrok "
          "kyrwrrrrok kyyrrrryok kyyyrroook .kkyyookk. ...kkkk..."),
    # Spirit bracer
    536: ("....k..... ...kwk..kk ..kwbkkkbk .kwbwkkbwk .kwbwwbwlk "
          "kwwbwbwlk. kbwwbwlk.. kdbwwlkk.. kddbbk.... .kkkk....."),
    # Monarchic mark
    537: (".kkkkkkkk. kyyyyyyyyk kywwwbbbyk kywwwbbbyk kywwwbbbyk "
          "kybbbwwwyk .kybbwwyk. ..kybwyk.. ...kyyk... ....kk...."),
    # Prayer ring
    538: (".....kkkk. ....kwbbdk ..kkkbbbdk .kwykbbdkk kwyykkkkok "
          "kwyk..kyok kyk..kyok. kykkkyyok. koyywwok.. .kkkkkk..."),
    # Holy talisman
    539: ("....kkkkk. ...kybybok ..kybybyok .kyybybyok kwyykkkkok "
          "kybk..kybk kbk..kbbk. kokkkwbok. kobbbbok.. .kkkkkk..."),
    # Sober ring
    540: (".....kkkk. ....kowwok ..kkkwywwk .kwlkowwok kwlkkkkkmk "
          "kwlk..klmk klk..klmk. klkkkllmk. kmllwwmk.. .kkkkkk..."),
    # Contra band
    541: (".....kkk.. ....kyykk. ..kkykyrrk .kyykyykk. kyykkkyok. "
          "kyk...kyk. kok...kok. kyokkkyok. .kooyook.. ..kkkkk..."),
    # Full moon ring
    542: (".....kkkk. ....kwyyyk ..kkkyyyyk .kwlkyyykk kwllkkkkbk "
          "kwlk..klbk klk..klbk. klkkkllbk. kbllwwbk.. .kkkkkk..."),
    # Rousing ring
    543: ("...kkkkk.. ..krryyyk. .krrykkyok krryk.kkok kryk...kyk "
          "kryk..kyok kykk..kryk kyokkkryk. .koyyryk.. ..kkkkk..."),
    # Ring of clarity
    544: ("......k... ....kkwkkk ...kwwwwwk .kkkkwbwkk kwlkkwkwkk "
          "kwlk.kkklk klk..kkwlk klkkkkwlk. kmlllwlk.. .kkkkkk..."),
    # Catholicon ring
    545: ("...kkkkk.. ..krooyyk. .kroyykkyk kroyyk.kyk krroyk.kyk "
          "kroyyk.kyk krroykkyok .kroyyyok. ..krooyk.. ...kkkk..."),
    # Terrible tattoo
    546: (".k.k..k.k. klkwkkwklk krkrkkrkrk krlrllrlrk klrrllrrlk "
          ".kllrrllk. ..klrrlk.. .klrrrrlk. klrkllkrlk .kk.kk.kk."),
    # Skull ring
    547: ("....kkkkk. ...kwwwwwk ..kkwkwkwk .klkwwwwwk klmkkwlwkk "
          "klk.kkkklk kmk...kmk. kmdkkkmdk. .kmmmmdk.. ..kkkkk..."),
    # Elfin charm
    548: ("...kkkk... kkkkllkkkk kwlkwwklwk klwwgywwlk .klwyglmk. "
          "kwlwwwwlwk klkkllkklk kkpkppkpkk .kpkppkpk. ..k.kk.k.."),
    # Life ring
    549: (".....kkkk. ....kwrrpk ..kkkrrrpk .kwlkrrpkk kwllkkkkmk "
          "kwlk..klmk klk..klmk. klkkkllmk. kmllwwmk.. .kkkkkk..."),
    # Goddess ring
    550: ("...kkkkk.. ..kwwlllk. .kwwlkklbk kwwlk.kkbk kwlk...klk "
          "kwlk..klbk klkk..kwlk klbkkkwlk. .kbllwlk.. ..kkkkk..."),
    # Reckless necklace
    551: ("..kkkkkk.. .kmmmmmmk. krkkkkkkrk kkwwwwwwkk kwwwwwwllk "
          "kwkkwwkklk kwkkwwkklk .kwwkkwlk. ..kwlwlk.. ..kkkkkk.."),
    # Lucky pendant
    552: ("..kkkkkk.. .kybyybok. kykkkkkkok kyk....kok kwkk..kkwk "
          "kwwkkkkwlk .kkkrykkk. ..krryrk.. ..kyrrrk.. ...kkkk..."),
    # Venus’ tear
    553: ("....kk.... ...kwbk... ...kwbk... ..kwbbbk.. ..kwbbbk.. "
          ".kwbbbbbk. .kwbbbbdk. .kbbbbbdk. ..kbbddk.. ...kkkk..."),
    # Soldier’s medal
    554: (".....kkk.. ...kkkrrk. ..kyyykllk .kyowoykrk kyoowoookk "
          "kyoowoook. kyowwwook. .kyowook.. ..kyook... ...kkk...."),
    # Lifesaving medal
    555: (".....kkk.. ...kkkggk. ..kyyykyyk .kyowoykgk kyoowoookk "
          "kywwwwwok. kyoowoook. .kyowook.. ..kyook... ...kkk...."),
    # Mager achievement
    556: (".....kkk.. ...kkkppk. ..kyyykbbk .kwowowkpk kywowowokk "
          "kyowwwook. kyoowoook. .kyowook.. ..kyook... ...kkk...."),
    # Mercury prize
    557: (".....kkk.. ...kkkbbk. ..kyyykrrk .kyowwykbk kyoowwyokk "
          "kyoywyook. kywyooook. .kyooook.. ..kyook... ...kkk...."),
    # Honour among thieves
    558: (".....kkk.. ...kkkmmk. ..kyyykrrk .koowookmk kyowwwookk "
          "kywwwwwok. kyowwwook. .koowook.. ..kyook... ...kkk...."),
    # Wear-with-all award
    559: (".....kkk.. ...kkkook. ..kyyykppk .kywowykok kywwwwyokk "
          "kyowwyook. kyowwyook. .kywwyok.. ..kyook... ...kkk...."),
    # Critical acclaim
    560: (".....kkk.. ...kkkggk. ..kyyykppk .kyowoykgk kywwwwwokk "
          "kyowwwook. kywwowwok. .kyooook.. ..kyook... ...kkk...."),
    # Order of chivalry
    561: (".....kkk.. ...kkkllk. ..kyyykrrk .kwwwllklk kywwwllokk "
          "kywwwllok. kyowllook. .koowook.. ..kyook... ...kkk...."),
    # Combat action medal
    562: (".....kkk.. ...kkkrrk. ..kyyykyyk .kwooowkrk kyowowookk "
          "kyoowoook. kyowowook. .kwooowk.. ..kyook... ...kkk...."),
    # Medal of freedom
    563: (".....kkk.. ...kkkook. ..kyyykbbk .kyowoykok kyowwwookk "
          "kywowowok. kyoowoook. .kyowook.. ..kyook... ...kkk...."),
    # Legion of merit
    564: (".....kkk.. ...kkkbbk. ..kyyykwwk .kyowoykbk kywwwwyokk "
          "kyowwwook. kywwoyyok. .kyooook.. ..kyook... ...kkk...."),
    # Noscar
    565: (".....kkk.. ...kkkook. ..kyyykrrk .kyowoykok kyowwyookk "
          "kyoowoook. kyoowoook. .kywwyok.. ..kyook... ...kkk...."),
    # Wedding ring
    566: ("...kkkkk.. ..kwwlllk. .kwwlkklmk kwwlk.kkmk kwlk...klk "
          "kwlk..klmk klkk..kwlk klmkkkwlk. .kmllwlk.. ..kkkkk..."),
    # ---- Boots
    # Gothan gumboots
    428: (".......... ....kkkkk. ...kmddddk ...kdddddk ....kmdddk "
          "..kkkmdddk .kmmdddddk kmdddddddk kmmmmkkmmk .kkkk..kk."),
    # Somnia boots
    429: ("...kkkkkk. ..kwwwwwlk ..kllllllk ...kklmmdk ....klmmdk "
          "..kkklmmdk .kwyyommdk kwyyyommdk kmmmmkkmmk .kkkk..kk."),
    # Estard shoes
    430: (".......... ....kkkkk. ...kyyyyok ...koooook ....kooodk "
          "...koooodk ..kooooodk .koooooddk koooddddk. .kkkkkkk.."),
    # Zenithian boots
    431: ("...kkkkkk. ..kwyyyyyk ..kooooook ...kkyoook ....kyoook "
          "..kkkyoook .kwyyooodk kwyyyooodk kddddkkddk .kkkk..kk."),
    # Aliahan boots
    432: ("...kkkkkk. ..kwyyyyyk ..kggggggk ...kkyyygk ....kyyygk "
          "..kkkyyygk .kyyyyyygk kyyyyyyggk kllllkkllk .kkkk..kk."),
    # Trodainers
    433: ("....kkkkk. ...kyooook ...koooook ....kyokok ....kyokok "
          "..kkkyokok .kyyoooook kyoooooodk kddddkkddk .kkkk..kk."),
    # Warrior’s boots
    434: ("....kkkkk. ...kyooook ...koooook ....kyyyok ....kyyyok "
          "..kkkyyyok .kyyyyyyok kyyyyyyook kddddkkddk .kkkk..kk."),
    # Frugal footwear
    435: ("....kkkkk. ...klloomk ...kmmoomk ....kloomk ....kloomk "
          "..kkkgggmk .kwloommmk kwwoommmmk kwwwwkkwwk .kkkk..kk."),
    # Bandit boots
    436: ("....kk.kk. ...kwykyok ...kyyyyok ....kwyyok ....kwyyok "
          "..kkkwyyok .kwwyyyyok kwyyyyyook kooookkook .kkkk..kk."),
    # Sneakers
    437: ("...kkkkkk. ..kwyyyyyk ..kyyyyyyk ...kkyoook ....kyoook "
          "..kkkyoook .kyyoooook kyoooooook kddddkkddk .kkkk..kk."),
    # Kung fu shoes, wu shoes
    438: ("....kkkkk. ...kwbbbbk ...kbbbbbk ....kwbbbk ....kbddbk "
          "..kkkwbbbk .kwbbbbbbk kwmbbbbbdk kwwwwkkwwk .kkkk..kk."),
    # Wizard wellies
    439: (".......... ....kkkkk. ...kyyoook ...kddddok ....kyoook "
          "...kyooook ..kyoooook .kyoooorrk kyooorrrk. .kkkkkkk.."),
    # Acroboots
    440: ("....kkkkk. ...kmmmmdk ...kdddddk ....kmdddk ....kdmddk "
          "..kkkmdddk .kmmdddddk kmdddddddk kyyyykkyyk .kkkk..kk."),
    # Femiscyran footwear
    441: (".......... ....kkkkk. ...kwyyyyk ...kywyoyk ....kyoook "
          "..kkkyoook .kyyoooook kyoooooook kllllkkllk .kkkk..kk."),
    # Cowboy boots
    442: ("...kkkkkk. ..kwwwwwlk ..kwlwolwk ...kkyoook ....kyoook "
          "..kkkyoook .kyyoooook kyoooooook kmmmmkkmmk .kkkk..kk."),
    # Hip boots
    443: ("....kkkkk. ...kmmmmdk ...kdddddk ....kmdddk ....kmdddk "
          "..kkkoyook .kmmdddddk kwmddddddk kmmmmkkmmk .kkkk..kk."),
    # Safety shoes, safer shoes, safest shoes
    444: (".......... ....kkkkk. ...kwwwwlk ...klllllk ....kooork "
          "..kkkyyyok .koooooork koooooorrk kllllkkllk .kkkk..kk."),
    # Clever clogs
    445: (".......... .......... .....kkkk. ....kyoork ..kkkooork "
          ".kwlooorrk kwllmoorrk kyyyykkyyk .kkkk..kk. .........."),
    # Shaman shoes
    446: (".......... .......... .....kkkk. ....kyoork ..kkkloork "
          ".koolloork kooooolrrk kllllkkllk .kkkk..kk. .........."),
    # Agiliboots
    447: ("...kkkkkk. ..kwwwwwlk ..kllllllk ...kkyoyok ....kyoyok "
          "..kkkwwwlk .kyyyyyyok koooooooyk kddddkkddk .kkkk..kk."),
    # Hiking boots
    448: ("....kkkkk. ...kpyyypk ...kppyppk ....kwpppk ....kwpppk "
          "..kkkypypk .kwwpypppk kwpppppppk kyyyykkyyk .kkkk..kk."),
    # Bardic boots
    449: (".......... ....kkkkk. ...klmmmmk ...kmmmmmk ....klmmmk "
          "..kkkgygmk .kllmggmdk klmmmmmmmk kddddkkddk .kkkk..kk."),
    # Crimson boots
    450: ("....kkkkk. ...korrrrk ...krrrrrk ....kdrrrk ....krdrrk "
          "..kkkdrrrk .koordrrrk korrrrrrrk krrrrkkrrk .kkkk..kk."),
    # Leather boots, hobnail boots
    451: ("....kkkkk. ...kyyyyok ...koooook ....kwwyok ....kyyyok "
          "..kkkwwyok .kyyyyyyok kyyyyyyook kllllkkllk .kkkk..kk."),
    # Wellington boots
    452: ("....kkkkk. ...kmmmmdk ...kdddddk ....kddddk ....kmmddk "
          "..kkkddddk .kmmdddddk kmdddddddk kmmmmkkmmk .kkkk..kk."),
    # Celestial shoes
    453: (".......... ....kkkkk. ...kwwwwlk ...kwlwlwk ....kyyygk "
          "..kkkyyygk .kyyyyyygk kyyyyyyggk kggggkkggk .kkkk..kk."),
    # Erinn’s boots
    454: ("....kkkkk. ...kwyyywk ...kyyyyyk ....kwyyok ....kwyyok "
          "..kkkwyyok .kwwyyyyok kwyyyyyook kwwwwkkwwk .kkkk..kk."),
    # Patty’s pumps
    455: ("....kkkkk. ...korrrrk ...krrrrrk ....kllrrk ....korrrk "
          "..kkkllrrk .koorrrrrk korrrrrrrk kmmmmkkmmk .kkkk..kk."),
    # Aquila’s boots
    456: ("....kkkkk. ...kwyyyok ...koooook ....kwyyok ....kooook "
          "..kkkwyyok .kwwyyyyok kwyyyyyook kooookkook .kkkk..kk."),
    # White wing-tips
    457: (".......... .......... .....kkkk. ....kwwwlk ..kkkwlwlk "
          ".kwwwlwllk kwllwwlllk kmmmmkkmmk .kkkk..kk. .........."),
    # Blahnolo Maniks
    458: ("......kkk. .....kwwrk .....krrrk ....kwwrrk .kkkrrrrrk "
          "kwwrrrkkrk kwwlrk.krk kwllk..krk .kkk...krk ........k."),
    # Chic chaussures
    459: ("....kkkkk. ...kwrrrrk ...krrrrrk ....korrrk ....kddddk "
          "..kkkorrrk .koorrrrrk korrrrrrrk kddddkkddk .kkkk..kk."),
    # Thug boots
    460: ("....kkkkk. ...kwyyyyk ...kywyoyk ....kyoook ....kyoook "
          "...kkyoook ..kyoooook .kyooooook kllooooddk .kkkkkkkk."),
    # Borya’s boots
    461: (".......... .......... .....kk.kk ....kyokdk ...koooodk "
          "..kooooodk .koooooddk koooooddk. .kkkkkkk.. .........."),
    # Spellspadrilles
    462: (".......... .......... .....kk.kk ....kydkrk ...kyooork "
          "..kyoooork .kyoooorrk kyoooorrk. .kkkkkkk.. .........."),
    # Ashlynn’s shoes
    463: ("....kkkkk. ...kmddddk ...kdddddk ....kmdddk ....kddddk "
          "...kkorrrk ..kyoooork .kyoooorrk kyoorrrrrk .kkkkkkkk."),
    # Kiefer’s shoes
    464: (".......... ....kkkkk. ...kmmmmdk ...kdddddk ....kmdddk "
          "...kmddddk ..kmdddddk .kmddddddk kmmmddddk. .kkkkkkk.."),
    # Maribel’s shoes
    465: (".......... ....kkkkk. ...kyooork ...krrrrrk ....kyoork "
          "...kyooork ..kyoooork .kyoooorrk kyoorrrrk. .kkkkkkk.."),
    # Trode’s treads
    466: (".......... .......... .....kkkk. ....kwddlk ...kwwllmk "
          "..klllllmk .klllllmmk klllllmmk. .kkkkkkk.. .........."),
    # Bovver boots
    467: ("...kkkkkk. ..kyoooook ..kooooook ...kkyoook ....kyoook "
          "..kkkyoook .kyyoooook kyoooooook kwwddkkddk .kkkk..kk."),
    # Posh pumps
    468: (".......... ....kkkkk. ...kwyyyyk ...kyoyoyk ....kyoook "
          "...kyooook ..kyoooook .kyooooook kyooooook. .kkkkkkk.."),
    # Templar boots
    469: (".......... .......... .....kkkk. ....kwmmmk ..kkkwllbk "
          ".kwwllllbk kwlllllbbk kooookkook .kkkk..kk. .........."),
    # Casanova clogs
    470: (".......... .......... .....kkkk. ....krrggk ..kkkrrggk "
          ".kmmdddddk kmdddddddk kddddkkddk .kkkk..kk. .........."),
    # Pixie boots
    471: (".......... ......kkk. .....kwrrk .kk..krrrk kwrk.kyrrk "
          "krkkkyyyrk krrkrypyrk krrrryyrrk .krrrrrrk. ..kkkkkk.."),
    # Tricksie boots
    472: (".......... ......kkk. .....kwbbk .kk..kbbbk kwbk.kybbk "
          "kbkkkyyybk kbbkbygybk kbbbbyybbk .kbbbbbbk. ..kkkkkk.."),
    # Moonbrooke shoes
    473: (".......... ....kkkkk. ...kwrrrpk ...kpppppk ....kwrrpk "
          "...kwrrrpk ..kwrrrrpk .kwrrrrppk krrrrpppk. .kkkkkkk.."),
    # Kiryl’s boots
    474: ("....kkkkk. ...kyggggk ...kgggggk ....kygggk ....kygggk "
          "...kkygggk ..kyoooook .kyooooook klloooookk .kkkkkkkk."),
    # Bianca’s boots
    475: ("....kkkkk. ...kyyyyok ...koooook ....kmdddk ....kmdddk "
          "..kkkmdddk .kmmdddddk kmdddddddk kmmmmkkmmk .kkkk..kk."),
    # Nera’s boots
    476: (".......... .......... .....kkkk. ....klddmk ...kwlllmk "
          "..kwllllmk .kwllllmmk kwllllmmk. .kkkkkkk.. .........."),
    # Carver’s shoes
    477: ("....kkkkk. ...kyggggk ...kgggggk ....kygggk ....kygggk "
          "...kkwllmk ..kmdddddk .kmddddddk kwmddddddk .kkkkkkkk."),
    # Milly’s shoes
    478: ("....kkkkk. ...kwyyyok ...koooook ....kwyyok ....kwyyok "
          "...kkwyyok ..kooooodk .koooooddk kllooooddk .kkkkkkkk."),
    # Brahman boots
    479: ("....kkkkk. ...kwyyyok ...koooook ....kwyyok ....kwyyok "
          "...kkwyyok ..kooooodk .koooooddk kooooodddk .kkkkkkkk."),
    # Hero’s boots, basilic boots, emperor’s boots
    480: (".....kkk.. ....kwrrk. ...kwrrrrk ...kwwwwwk ....krwwrk "
          "..kkkrwwrk .kwwrrrrrk kwrrrrrrrk kwwwwkkwwk .kkkk..kk."),
    # Boots of beatitude
    481: (".....kkk.. ....kwyok. ...kwyyyok ...kwwwwwk ....kywwok "
          "..kkkywwok .kwwyyyyok kwyyyyyook kwwwwkkwwk .kkkk..kk."),
    # Depressing shoes
    482: (".......... ......kkk. .....kbppk .kk..kpppk kwbk.krppk "
          "kbbkkppppk kpkkprprpk kpppppppok .koooooook ..kkkkkkk."),
    # Elevating shoes
    483: (".......... ......kkk. .....kwyyk .kk..kyyyk kwwk.kpyyk "
          "kwlkkyyyyk kykkypypyk kyyyyyyyok .koooooook ..kkkkkkk."),
    # Valenki
    484: ("...kkkkkk. ..kyoooork ..kooooook ...kkyoork ....kyoork "
          "..kkkyoork .kyyoooork kyooooorrk kooooorrrk .kkkkkkkk."),
    # Alefgard boots
    485: ("....kkkkk. ...kwlllbk ...kbbbbbk ....kwllbk ....kwllbk "
          "..kkkwllbk .kwwbbbbbk kwbbbbbbbk kddddkkddk .kkkk..kk."),
    # Midenhall boots
    486: ("....kkkkk. ...kwwwwlk ...klllllk ....kwwwlk ....klllmk "
          "..kkkwwwlk .kwwbbbbbk kwbbbbbbbk kddddkkddk .kkkk..kk."),
    # Cannock boots
    487: ("....kkkkk. ...kyggggk ...kgggggk ....kygggk ....kygggk "
          "..kkkygggk .kyygggggk kygggggggk kddddkkddk .kkkk..kk."),
    # Veteran’s boots
    488: ("....kkkkk. ...korrrrk ...kdddddk ....korrrk ....korrrk "
          "..kkkorrrk .koorrrrrk korrrrrrrk kllllkkllk .kkkk..kk."),
    # Combat boots
    489: ("...kkkkkk. ..kyoooook ..kooooook ...kkodddk ....kodddk "
          "..kkkodddk .koodddddk kodddddddk kllllkkllk .kkkk..kk."),
    # She-mage shoes
    490: ("...kkkkkk. ..kwyyyyyk ..kymyymyk ...kkmdddk ....kmdddk "
          "..kkkmdddk .kmmdddddk kwmddddddk kmmmmkkmmk .kkkk..kk."),
    # Blessed boots
    491: ("....kkkkk. ...kwyyyok ...koooook ....kwyyok ....kwyyok "
          "..kkkwyyok .kwwyyyyok kwyyyyyook kllllkkllk .kkkk..kk."),
    # Payback pumps
    492: ("....kkkkk. ...kwlllmk ...kmmmmmk ....kwmlmk ....kwmlmk "
          "..kkkyoook .kwwwwwwlk kwwwwwwllk kmmmmkkmmk .kkkk..kk."),
    # Saintly sollerets
    493: (".....kkk.. ....kwlmk. ...kwlllmk ...kmmmmmk ....kwllmk "
          "..kkkmmmmk .kwwllllmk kwlllllmmk kmmmmkkmmk .kkkk..kk."),
    # Dragon warrior boots
    494: (".....kkk.. ....kwwbk. ...kwwwwbk ...kyyyyyk ....kwwwbk "
          "..kkkyyyyk .kwwwwwwbk kwwwwwwbbk kbbbbkkbbk .kkkk..kk."),
    # Iron sabatons, steel sabatons, gigasteel sabatons
    495: (".....kkk.. ....klmmk. ...klmmmmk ...kyyyyyk ....klmmmk "
          "..kkkyyyyk .kllmmmmmk klmmmmmmmk kooookkook .kkkk..kk."),
    # Highland boots
    496: ("....kkkkk. ...kworrdk ...koorrdk ...koorrdk ...kkddddk "
          "..kkkorrdk .kllmmmmmk kwlmmmmmdk kddddkkddk .kkkk..kk."),
    # Metal slime sollerets, liquid metal slime boots, metal king slime boots
    497: (".....kkk.. ....kwlbk. ...kwlllbk ...kyyyyyk ....kwllbk "
          "..kkkyyyyk .kwwllllbk kwlllllbbk kbbbbkkbbk .kkkk..kk."),
    # Siren sandals, sorceress sandals
    498: (".......... ....kkkkk. ...kyooook ...koooook ....korook "
          "..kkkorook .kyyoooook kyoooooook kddddkkddk .kkkk..kk."),
    # She-fu shoes
    499: (".......... .......... .....kkkk. ....klmmmk ..kkkwrrrk "
          ".kwwrrrrrk kwrrrrrrrk kllllkkllk .kkkk..kk. .........."),
    # Sheepskin shoes
    500: (".......... ....k.kkk. ...kwkwllk ...kbbbggk ....kwlllk "
          "..kkkwlllk .kwwlllllk kwlllllllk kooookkook .kkkk..kk."),
    # Starlet sandals
    501: ("....kkkkk. ...kwyyyok ...kyooook ....kkkkk. .....kkkk. "
          "..kkkyyyok .kwyykkyok kwyyyokyok kooooooook .kkkkkkkk."),
    # Leather shoes
    502: (".......... .......... .....kkkk. ....kyoook ..kkkwyyok "
          ".kwwyyyyok kwyyyyyook kllllkkllk .kkkk..kk. .........."),
    # Clogs
    503: (".......... .......... .....kkkk. ....kygggk ..kkkyoook "
          ".kgyoooook kggooooook kggggkkggk .kkkk..kk. .........."),
    # Sandals
    504: (".......... .......... .......... ..kkkkk... .kyyoork.. "
          "kyykkoorkk kykkkkoork kyoooooork .kkkkkkkk. .........."),
    # Classy clogs
    505: (".......... .......... .....kkkk. ....kyyyok ..kkkwbbbk "
          ".kywbgbbyk kyybbbbbyk kbbbbkkbbk .kkkk..kk. .........."),
    # High heels, stiletto heels
    506: ("......kkk. .....kmddk .....kmddk ....kmdddk .kkkmddddk "
          "kmmdddkkdk kmdddk.kdk kdddk..kdk .kkk...kdk ........k."),
    # Highness heels
    507: ("......kkk. .....kwrrk .....kwrrk ....kwrrdk .kkkwrrddk "
          "kwwrrrkkdk kwrrrk.kdk krrrk..kdk .kkk...kdk ........k."),
    # Galvanised geta
    508: (".......... .....kkkk. ....kwlmwk ..kkwlmwmk .klmwlmwmk "
          "kwlmwlmwmk kwlmwlmwmk kkkkkkkkkk .kllk.kmmk .kkkk.kkkk"),
    # High-class heels
    509: ("......kkk. .....kwllk .....kwllk ....kwllmk .kkkwllmmk "
          "kwwlllkkmk kwlllk.kmk klllk..kmk .kkk...kmk ........k."),
    # Sensible sandals, sagacious sandals, sapient sandals
    510: ("....kkkkk. ...kwyyyok ...koooook ....kwyyok ....kooook "
          "..kkkwyyok .kwyyyyyok kydddyyook kyyyyyoook .kkkkkkkk."),
    # Sentient sandals
    511: ("....kkkkk. ...kwbbbbk ...kbbbbbk ....kwbgdk ....kwbbdk "
          "..kkkwbgdk .kwbbbbbdk kbdddbbbdk kbbbbbbddk .kkkkkkkk."),
    # Torneko’s sandals, Samhita sandals
    512: (".......... ....kkkkk. ...kwyyyok ...koooook ....kwyyok "
          "..kkkwyyok .kwyyyyyok kydddyyook kyyyyyoook .kkkkkkkk."),
    # Sattriya sandals
    513: (".......... ....kkkkk. ...kwyyyok ...koooook ....kwyyok "
          "..kkkwyyok .kwyyyyyok kydddyyook kyyyyyoook .kkkkkkkk."),
}
