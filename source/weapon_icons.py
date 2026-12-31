"""Build 161: the weapons' pictures in the lists, redrawn at 10x10 after the pictures of the item screen.

The letters are the colours in item_icons.py. Weapons that look the same in the game share a picture."""
WEAPONS = {
    # ---- Knives
    # Paring knife
    567: ("........k. .......kyk ......kbok ..kk.kbkk. ..kykbk... "
          "...kyok... ..kwbyyk.. .kwbkkk... kwbk...... .kk......."),
    # Bronze knife
    568: (".......kk. ......klmk .....krkmk ....klrkk. ...klmmk.. "
          "..klwmk... .klwmmk... .klmmk.... klmmk..... .kkk......"),
    # Divine dagger
    514: ("........kk ...kk..kyk ...kykkbok ...kyokbk. ...kwyyk.. "
          "..kwwboyk. .kwwbkkoyk kwwbk..kk. kwbk...... .kk......."),
    # Poison moth knife, batterfly knife, dread dagger
    569: ("......k... .....kyk.. ....krrgk. ...krykrgk ..kkrkyryk "
          "..kwkrrpk. .kwlpkpk.. kwlpk.k... kwpk...... .kk......."),
    # Poison needle
    570: (".......kk. ......kyok .....kyokk ....kgygk. ....kyogk. "
          "...kyokk.. ..kwkk.... .kwlk..... kwlk...... .kk......."),
    # Assassin’s dagger
    571: ("......kkk. .....kwlmk .....kkmk. ...kkpkk.. ...kppk... "
          "..kwdppk.. .kwdmkk... kwdmk..... kwmk...... .kk......."),
    # Icicle dirk, Fenrir fang
    572: ("....k...kk ...kbk.kbk ....kbkpk. ..kkkbbpk. .kbbwbbkbk "
          "..kbwbkbk. ..kwbbkbk. .kwbkbkk.. kwbk.k.... .kk......."),
    # Deadly nightblade
    573: (".......... .......kkk ......kdyk ...k.kdkk. ..kykdk... "
          "...kyyk... ...kwoyk.. kkkwlkk... kwwlk..... .kkk......"),
    # Sword breaker, soul breaker
    574: ("........kk .......klk ......kok. .....kok.. ...kklk... "
          "..klmdk... ..kldk.... .kldmk.... kwwmk..... .kkkk....."),
    # Falcon knife earring
    575: (".......kk. ......kykk ......kgyk .....kgkk. ...kkyk... "
          "..kywpk... ..kyppk... .kgpyk.... kygkk..... .kk......."),
    # Gladius
    576: (".......kkk ......kkyk .....kklk. ....kklkk. ...kyyok.. "
          "..kwyook.. .kwyomk... .kwyok.... kwymk..... .kkk......"),
    # Flame tang
    577: (".......kkk ......kkrk .....kkmkk ....kkmkk. ...krrrk.. "
          "..kryork.. ..kryok... .kryok.... krrok..... .kkk......"),
    # Pruning knife
    578: (".......kkk ......kyok ...k.kmkk. ..kykmk... ..kkyykkk. "
          "...kyokwwk .k..kkkwwk klkkkkwwlk .klwwwwlk. ..kkkkkk.."),
    # Deft dagger, darting dagger, dashing dagger
    579: ("........kk .......kgk ...kk.kyk. ...kykok.. ....kyyk.. "
          "...kgyoyk. ..kwgkoyk. .kwgkgkok. kwgkgk.k.. kkkkk....."),
    # Dynamo dagger
    580: ("........kk .......kpk ...kk.kyk. ...kykok.. ....kyyk.. "
          "...kryoyk. ..kwrkpyk. .kwrkpkpk. kwrkpk.k.. kkkkk....."),
    # ---- Clubs and hammers
    # Oaken club
    581: (".....kkkk. ....kyoyok ...koyoook ...kyooodk ...koyoodk "
          "..kkooddk. ..kookkk.. .kyokk.... kyok...... .kk......."),
    # Ace of clubs
    582: (".....kkkk. ....kwpwpk ...kpwpppk ...kwpppdk ...kpwppdk "
          "..kkppddk. ..koodkk.. .kwokk.... kppk...... .kk......."),
    # Sledgehammer
    583: ("..kkk..... .kwlykkk.. kwllyywlk. kllmmywllk .kmmkyllmk "
          "..kkykmmmk ..kykkmmk. .kyk..kk.. kmk....... .k........"),
    # War hammer
    584: ("..kkkk.... .kwwbwkkk. .kwbbpwwwk .kwwbbppwk .klkwwwwwk "
          "..kkklmblk ..kbkkmbmk .kbk.kmblk kwk...kkk. .k........"),
    # Über war hammer
    585: ("..kkk..... .kmmrkkk.. kmmdrrmmk. kmddrommdk .kddkrmddk "
          "..kkrkmdrk ..krkkddk. .kmk..kk.. krk....... .k........"),
    # Giant wrench
    586: ("....kk.kk. ...kwlkwlk ..kkwlkwlk ..klwwwllk ...kkwllmk "
          "...kwlmmk. ..kwymkk.. .kwlmk.... klmkk..... .kk......."),
    # Terra tamper, terra firmer, terra hammer
    587: ("..kkkkk... .kooookkk. kodoookyyk koddokyyok kdodokyook "
          ".kkdkkyook .kokkkoodk kok..koodk kyk...kkk. .k........"),
    # Marauder’s maul
    588: ("....k.kk.. ...kwkwk.. ..kkwrwrkk .kwkorrlwk kkkoorrdkk "
          "kwlkrrrlwk .kkwlrddk. ..klkkwwk. .klk.kkk.. klk......."),
    # Hela’s hammer
    589: ("..kkk..... .kbpwkkk.. kbppwlbpk. kbppwlppok .kppklpbpk "
          "..kkokpopk ..kpkkppk. .kok..kk.. kok....... .k........"),
    # Giant’s hammer, titan’s hammer
    590: ("......kkkk .kkkkkllmk kyyyklwwmk kyooolwlmk .kkkllwmmk "
          "..kwklwmk. .kwkkllmk. kyk..klk.. kyk...k... .k........"),
    # Megaton hammer, warlord’s hammer
    591: ("..kkkkk... .kwyyyykk. .kyywyyobk ..kyyyobmk ..koyokbmk "
          "...kkobbmk ..kbkkbmk. .kbk..kk.. kyok...... .kk......."),
    # Groundbreaker, earthsplitter, moonmasher
    592: ("..kkk..... .kbgykkk.. kbgdyybyk. kgbdyygblk .kdgkybglk "
          "..kkbkyblk ..kgkkgyk. .kbk..kk.. klk....... .k........"),
    # Starsmasher
    593: ("..kkk..... .kwbokkk.. kbbboobok. kbbdkobook .kbdkobook "
          "..kkykbdok ..kykkbdk. .kbk..kk.. kok....... .k........"),
    # ---- Swords
    # Warrior’s sword
    594: ("....k...k. ...kyk.kyk ....kykrk. ....kwyk.. ....kwlyk. "
          "...kwlkkyk ..kwlk..k. .kwlk..... kwlk...... .kk......."),
    # Bandit blade
    595: ("......kkk. .....kbyyk ....kbkkyk ....kbkkyk ....kyyyk. "
          "...kwokk.. ...kwlk... kkkwlk.... kwwlk..... .kkk......"),
    # Valkyrie sword
    596: ("........kk ...kkkkkwk ..klllkrk. ...kkkwk.. ....kwlmk. "
          "...kwlkmk. ..kwlk.kmk .kwlk...k. kwlk...... .kk......."),
    # Rapier
    597: (".....k..kk ....krkkrk ....kykyk. ...kyyyk.. ...kyooykk "
          "...kkokkrk ..kwkkk.k. .kwk...... kwk....... .k........"),
    # Copper sword
    598: ("....k...k. ...krk.krk ....krkok. ....korkk. ....koork. "
          "...kyokkrk ..koork.k. .kyork.... koork..... .kkk......"),
    # Soldier’s sword
    599: (".......kkk ...kk..kwk ..klmkkmkk ...kkwmk.. ....kwwk.. "
          "...kwmkmk. ..kwmk.kmk .kwmk...k. kwmk...... .kk......."),
    # Iron broadsword, steel broadsword, gigasteel broadsword
    600: ("........kk ...kkk.kok ...kyokok. ....kyok.. ...kkwok.. "
          "...kwlkok. ..kwllkkok .kwllk..k. kwlmk..... .kkk......"),
    # Fizzle foil
    601: (".....k..kk ....krkkrk ....kpkpk. ...kbppk.. ...kpppbkk "
          "...kkpkkrk ..kwrkk.k. .kwrk..... kwrk...... .kk......."),
    # Cautery sword, aurora blade
    602: ("........kk ...kk..kok ...kykkrk. ....kyok.. ....kboyk. "
          ".k.kbpkkyk kbkbpk..k. .kyrkk.... kbkkbk.... .k..k....."),
    # Platinum sword
    603: ("........kk ....k..kmk ...kok.kok ....kokok. ....kwrk.. "
          "...kworkk. ..kwokkok. .kwmk..kk. kwmk...... .kk......."),
    # Dragonsbane, dragon slayer
    604: (".....k..k. ....kgkkok ....kgykk. ...kgoggyk ....kggkk. "
          "..kkwgkgk. .kwwgk.k.. kwgykkk... kwygglk... .kkkkk...."),
    # Falcon blade, über falcon blade
    605: ("kkk....... kwlk...k.. kwllk.kyk. .kwllkyykk ..kwlkywyk "
          "...kwkyyok ..kkkyyook .kyyyookk. ..kkkyrrok ....kkkkk."),
    # Miracle sword, über miracle sword
    606: ("...kk...k. ..kbyk.kbk ...kyykbk. ....kyyk.. ...kwyyk.. "
          "..kwyokyk. .kwyok.kbk kwyokk..k. kwbylk.... .kkkk....."),
    # Fire blade, inferno blade
    607: ("........kk ...kkk.kyk ...krykok. ...kkryk.. ..kyrbrk.. "
          "..kwrrkok. .kwrrrkk.. kwrrok.... krrkk..... .kk......."),
    # Metal slime sword, liquid metal sword, metal king sword
    608: ("....kk.kk. ...kykkkyk ...kykykk. ....kyyk.. ...kkywykk "
          "..kwlyykyk .kwllkkkk. kwllmk.... kwlmk..... .kkk......"),
    # Rusty sword
    609: (".......kk. ..kkkk.kok .kooorkbk. ..kkoook.. ....korok. "
          "...kyorok. ..kyokkok. .kyook.kok .kook...k. ..kk......"),
    # Erdrick’s sword
    610: ("...kk...k. ..koyk.kyk ...kyykbk. ....kyrk.. ...kkyyyk. "
          "..kwbkkyyk .kwbbk.kok kwbbk...k. kwbk...... .kk......."),
    # Stardust sword, nebula sword, supernova sword
    611: ("...k....k. ..kyk..kgk ..koykkbk. ...kyygk.. ...kygyk.. "
          "..kwykyyk. .kwybkkoyk kwybk..kk. kbbk...... .kk......."),
    # Hypernova sword
    612: ("...k....k. ..kwk..kyk ..kbwkkok. ...kwbok.. ...kbobk.. "
          "..kwbkbwk. .kwybkkbwk kwybk..kk. kbbk...... .kk......."),
    # ---- Fans
    # Feather fan
    613: ("...k.k.kk. ..krkrkrrk .kkwrwrwrk krrwwwwwk. .kkwwwoyk. "
          "krrwwoyyk. kkkwoyoyk. krrwyyyykk .kkkkkkyok .......kk."),
    # Iron fan, steel fan, gigasteel fan
    614: ("....kkkkk. ..kkmwmlk. .kmmmwmlk. .kwmmmwlk. kmmwmmwlk. "
          "kmmmwwddk. kwwwmwwdk. kmmmmddmkk .kkkkkkmlk .......kk."),
    # War fan
    615: ("...kk.kkkk ..kwwkwkok .kkkwmwkyk kwwkmwmkyk .kkwwmmkyk "
          "kwwwmwmkok kkkmmmmkok koooookyyk .kkkkkkokk ......kkk."),
    # Foehn fan, gale force fan
    616: ("....kkkkk. ..kkbgblk. .kbwwgbmk. .kwgbwbmk. kbwbggbmk. "
          "kgbwwbgmk. kbgbgblmk. klllllmmkk .kkkkkkmlk .......kk."),
    # Tortoiseshell fan, Black Tortoise fan
    617: ("....kkkkk. ..kkyyyyk. .kyygwgok. .kygwggok. kygwgggok. "
          "kygggkook. kyggkoook. kooooooykk .kkkkkkyok .......kk."),
    # Feline fan, White Tiger fan
    618: ("...k.kkkk. ..kbkbwbbk .kwbbbbwk. kkbbwbpbk. kwbbbpblk. "
          "kbbwbplmk. kwbbplpmk. kbbbmmmmkk .kkkkkkblk .......kk."),
    # Fowl fan, Vermillion Bird fan
    619: ("....kkkkk. ..kkooork. .koorrrok. .korroork. korrorrrk. "
          "koroorrdk. korrrrdrk. krroorrrkk kkkkkkkrok ......kkk."),
    # Cobra fan, Azure Dragon fan
    620: ("....kkkkk. ..kkpypyk. .kpyppyyk. .kyppypyk. kpypypkyk. "
          "kyppykoyk. kpypkooyk. kppkoooykk .kkkkkkyok .......kk."),
    # Stellar fan
    621: ("....kkkkk. ..kkbdkbwk .kbwddkbbk .kdddbwkk. kbdwddbmk. "
          "kdddbdlmk. kbwddlmmk. kbbdbmmmkk .kkkkkkmlk .......kk."),
    # Lunar fan
    622: ("....kkkkk. ..kkwwpyyk .kwwppkyyk .kwpyypkk. kwpypppwk. "
          "kwpyppwyk. kwppywyyk. kwwwwyyykk .kkkkkkywk .......kk."),
    # Solar fan
    623: ("......kkk. ..kkkkyryk .krryrrrrk .kryoyoykk kryyoyyok. "
          "kroyyoyok. kryyoyyok. krooooookk .kkkkkkyrk .......kk."),
    # Friendly fan
    624: ("...k.k.kk. ..kwkwkwwk .kwwwwwwyk kkwwpyyyk. kwwpyyyyk. "
          "kkwpyyyok. kwwyyyook. kkwpyoookk kwwwkkkyok .kkk..kkk."),
    # Attribeauty
    625: ("...kkkk... ..kmddmk.. .kmddwydk. kmdddyydyk kdwyddddok "
          "kdyydddyok kddddyoyk. .kddyoykk. ..kkkkkkmk .......kkk"),
    # Critical fan, overcritical fan, hypercritical fan
    626: ("....kk.kk. .kk.kwkkwk kwwkkwkkwk .kwwkwwkwk kkkwwrwrrk "
          "kwwkwrrrok .kwwwrrok. kkkwrrrrk. kwwwwrrdk. .kkkkkkk.."),
    # Dire critical fan
    627: ("....kk.kk. .kk.krkkrk krrkkrkkrk .krrkrgkgk kkkrrgrggk "
          "krrkrggrgk .krrggrgk. kkkrgrgdk. krrrrggdk. .kkkkkkk.."),
    # White bouquet
    628: ("..kkkkkk.. .kbbwwlwk. .kwwlwwlwk kggwbbbggk kgwbwbbbgk "
          "kwwbbbbwlk kwlwbbwwlk .kwlwwlwwk ..kkwlkwlk ....kk.kk."),
    # ---- Axes
    # Battle-axe
    629: ("....kkk.k. ....kwwkwk ....kllwkk ....kkwlkk ....klwwlk "
          "...klkwwwk ..kokkllwk .kok..kkk. kok....... .k........"),
    # Pro’s axe
    630: ("..kkk..kk. ..kwlkkwlk ...kwlwlk. ....kwlkkk ...kwlkkwk "
          "..krrkkwlk .krrk.kwlk krrk.kwwlk kwk..kwlk. .k....kk.."),
    # Steel axe, gigasteel axe, iron axe
    631: ("...kkk..kk ...kwlkkok ...klmkok. ....kmokkk ....kokwlk "
          "...kbkkwlk ..kbkkwwlk .kbk.kwlmk kok...kkk. .k........"),
    # Golden axe
    632: (".kkkkk..k. kwyyyykkyk kyyyookyk. kyyookykk. kyokkykyyk "
          ".kkkykooyk ..kbkkoyyk .kbkkooyyk kyk.kyyywk .k...kkkk."),
    # Moon axe, full moon axe
    633: ("....kkkkk. ...kyyywwk ..kyyykkk. ..kyyk.kk. ..kyykkoyk "
          "..kkyyyyok ..krkooook .krkkkkkk. kyk....... .k........"),
    # Kaiser axe, king axe
    634: (".kkkkk..k. kyyyypkkpk kyppppkpk. kypppkpkk. kypkkykppk "
          ".kkkpkppyk ..kpkkppyk .kpkkpppyk kyk.kyyyyk .k...kkkk."),
    # Headsman’s axe, executioner’s axe
    635: (".....kk... ....kryk.. ....kdryk. ...kdrdryk ....kdrryk "
          "...kodrrok ..kokkdrok .kok.krok. kook.kok.. .kk...k..."),
    # Ice axe, avalanche axe
    636: ("....k...k. ...kwk.kwk .kkkwbkbk. kwbwwbbk.. .kkbbbbbk. "
          "...kbbbbbk ..kbkbbkk. .kbk.kbk.. kwk..kbk.. .k....k..."),
    # Heavy hatchet
    637: (".....kkk.. ....kwgyk. ....kggyk. ....kgrgyk ...kggggyk "
          "...kgkrgyk ..kokkggyk .kok..kgwk krk....kk. .k........"),
    # Bad axe, maxi axe, climaxe
    638: ("..kkkk.... .kwlbk.kk. .kbmkkkyk. .klkkmykkk ..kkkymkwk "
          "...kykmbwk ..kykbblwk .kmkkwwwk. kmmk.kkk.. kkk......."),
    # Galaxy axe
    639: ("...kkk.... ..kyork.kk ..krrrkkok .kyrrkkokk ..kkkorkyk "
          "..kkkrroyk ..kokrrryk kkokkroyk. kyok.kkk.. .kk......."),
    # ---- Whips
    # Leather whip
    640: ("....kkk... ...kyyok.. ..kykkkok. .kyk...kok kyok...kok "
          "kyok...kok kyokkkkook kyokyookok kookkkkyok kkkk..kkkk"),
    # Thorn whip
    641: ("...kkkkk.. ..krgggrk. ..kgkkkgk. .kgk...kgk kook...krk "
          "kokkk.kkgk kookkkkggk kookrggkgk kwwkkkkwwk kkkk..kkkk"),
    # Battle whip
    642: ("..kkkkkk.. ..kwwwlk.. .kwwkkllk. kyyk..kwlk kyyk..kwlk "
          "kmlk..kllk kmlkkkwlmk kyykwwlmkk kppkkkkklk kkkk...kkk"),
    # Snakeskin whip, serpentine whip, sidewinder
    643: ("....kkk... ...kroyk.. ..kykkkrk. .krk...kok kyyk...kyk "
          "kbbk...krk kbbkkkkrok kyykoyrkrk koykkkkwbk kkkk..kkkk"),
    # Chain whip
    644: ("....kkk... ...kmlmk.. ..kmkkkmk. .klk...klk kook...kmk "
          "kddk...klk kddkkkkmmk kookmlmkmk koykkkkyok kkkk..kkkk"),
    # Iron whip, spiked steel whip, gigaspike whip
    645: ("....kkk... ...kwmwk.. ..kmkkkmk. .kwk...kwk kyyk...kmk "
          "kook...kwk kookkkkmwk kyykmwmkmk kwmkkkkwwk kkkk..kkkk"),
    # Dragontail whip
    646: ("....kkk... ...kgwgk.. ..kgkkkgk. .kwk...kwk kwwk...kgk "
          "krrk...kgk krrkkkkgwk kwwkgwgkgk kggkkkkrwk kkkk..kkkk"),
    # Demon whip, archdemon whip
    647: ("....kkk... ...kpwpk.. ..kpkkkpk. .kpk...kwk kppk...kpk "
          "krrk...kpk krrkkkkppk kppkpwpkpk krpkkkkpwk kkkk..kkkk"),
    # Scourge whip
    648: ("....kkk... ...krprk.. ..kpkkkpk. .krk...krk kwwk...kpk "
          "kbbk...krk kbbkkkkprk kwwkrprkpk krpkkkkwwk kkkk..kkkk"),
    # Queen’s whip, empress’s whip, Goddess whip
    649: ("....kkk... ...kygyk.. ..kokkkok. .kyk...kyk kyyk...kgk "
          "kggk...kyk kyokkkkoyk kyokogykgk kgokkkkgwk kkkk..kkkk"),
    # Wizardly whip
    650: ("....kkk... ...kblbk.. ..kbkkklk. .kyk...kbk kyrk...klk "
          "krrk...kbk kyrkkkkblk kyykblkryk krrkkkkrwk kkkk..kkkk"),
    # Gringham whip, mega Gringham whip, giga Gringham whip
    651: ("....kkk... ...kbwbk.. ..kwkkkbk. .kyk...kwk kyyk...kbk "
          "krrkkkkkbk krrkkbwbkk kyykkyyyk. kwwkwkwkwk kkkkkkkkkk"),
    # Über Gringham whip
    652: ("....kkk... ...krwrk.. ..kwkkkrk. .kyk...kwk kyyk...krk "
          "kbbkkkkkrk kbbkkrwrkk kyykkyyyk. kwwkwkwkwk kkkkkkkkkk"),
    # ---- Staves and wands
    # Hieroglyph staff
    653: ("......kk.. .....kyyk. ....kyrwyk ....kywryk ....kyyyk. "
          "...krkkk.. ..krk..... .krk...... kyk....... .k........"),
    # Sage’s staff, savant’s staff
    654: ("......kk.. .....kyyk. ....kwyyyk ....klkyyk ....kllwk. "
          "...kwkkk.. ..kpk..... .kpk...... kpk....... .k........"),
    # Brouhaha boomstick
    655: ("........k. .....kkkrk ....kyyok. ...krwyok. ...kgrwok. "
          "...kogrk.. ..kokkk... .kok...... kok....... .k........"),
    # Oak staff
    656: (".....kkk.. ....kyook. ...kyokkok ...kyokook ...kyookk. "
          "...kyook.. ..kyokk... .kyok..... .kok...... ..k......."),
    # Staff of sentencing
    657: ("....k.k.k. ...kokrkrk ....korrk. ...kwwwlmk ....krrrk. "
          "...klkrkrk ..krkkkkk. .krk...... kwk....... .k........"),
    # Staff of divine wrath
    658: ("....k.k.k. ...kwkbkbk ....kwbbk. ...kwyyook ....kbbpk. "
          "...kykbkpk ..kykkkkk. .kmk...... kyk....... .k........"),
    # Stolos’ staff
    659: ("....kkkkk. ...kyyyywk ..kyybbokk ..kybwbok. ..kybbbok. "
          "..kyoook.. ..kokkk... .kwk...... kok....... .k........"),
    # Lightning conductor
    660: ("......kkk. .....kkywk ....kkkgyk ...kykpgyk ...kygggok "
          "...kyyook. ..kgkkkk.. .kyk...... kyk....... .k........"),
    # Watermaul wand
    661: (".....kkk.. ....kbbbk. ...kbwbbwk ..kbwbkbwk ..kwbkbbwk "
          "..kbbkkkk. ..kbkk.... .kbk...... kbk....... .k........"),
    # Tsunami staff
    662: (".....kkk.. ....kpppk. ...kpwpplk ..kplpkplk ..klpkpplk "
          "..kppkkkk. ..krkk.... .kpk...... kpk....... .k........"),
    # Rune staff
    663: ("......kk.. .....kbbk. ....kbwwbk ....kbwwbk ....kbbbk. "
          "...kgkkk.. ..kgk..... .kgk...... kwk....... .k........"),
    # Mega-magical mace
    664: ("........k. ......kkok .....krgk. ....kwryrk ...kryrgk. "
          "...kgrrk.. .kkykkk... krrk...... krrk...... .kk......."),
    # Sceptre of Gitt
    665: ("........k. .....kkkyk ....kyyok. ...kywyok. ...krryok. "
          "...krrok.. ..kykkk... .krk...... kyk....... .k........"),
    # Wyrmwand
    666: ("...kkkkk.. ..kygbggk. ...kkkpggk ...kkppgyk ..kyygggk. "
          "..kggkpk.. ..kgkkpk.. .kyk..k... kgk....... .k........"),
    # Bright staff, shining staff, brilliant staff
    667: ("....k.k... ...kykyk.. ...kyywbk. ....kybbyk ....koook. "
          "...klkkyok ..kwk..kk. .kyk...... kyk....... .k........"),
    # Aurora staff
    668: ("....k.k... ...kykyk.. ...kybwpk. ....kbppyk ....kbbbk. "
          "...krkkyok ..kyk..kk. .kbk...... kyk....... .k........"),
    # Faerie staff
    669: (".....kkk.. ....kyyyk. ...kyppyyk ..kyprrpyk ...kkrrpyk "
          "...kokppok ..krkkyok. .krk..kk.. krk....... .k........"),
    # Magical mace
    670: ("........k. ......kkok .....kypk. ....kwpypk ...kpypyk. "
          "...kyppk.. .kkpkkk... kyyk...... kwyk...... .kk......."),
    # Wizard’s staff
    671: (".....kkk.. ....kyyok. ...kyorrok ...kyrowrk ...korrrk. "
          "...kyokk.. ..kyok.... .kyok..... .kok...... ..k......."),
    # Lightning staff
    672: ("......kkk. .....kkywk ....kkkpyk ...kykbpyk ...kypppok "
          "...kyyook. ..kpkkkk.. .kyk...... kyk....... .k........"),
    # Magma staff
    673: (".....kkk.. ....koyrk. ...kodryrk ...koodrrk ...kdoodok "
          "...kodokk. ..kokkk... .kyk...... kok....... .k........"),
    # ---- Spears
    # Bamboo lance
    674: ("........k. ......kkwk .....kwwk. ....kgwk.. ...kggk... "
          "..kygk.... .krok..... kggk...... kgk....... .k........"),
    # Celestial spear, long spear
    675: ("........k. .....kkkwk ....kwwlk. ....kwlmk. ....klmmk. "
          "...klkkk.. ..kok..... .kok...... kok....... .k........"),
    # Partisan
    676: ("....k...k. ...klk.kwk ...klkkwk. ...klkwmk. ....klkkkk "
          "...kokmmmk ..kok.kkk. .kok...... kok....... .k........"),
    # Iron lance, steel lance, gigasteel lance
    677: (".......kk. ......kwlk ....kkwlmk ...klklmk. ...klbkk.. "
          "...klmmk.. ..kykkk... .kok...... kdk....... .k........"),
    # Holy lance
    678: ("........k. ......kkwk ....kkwwk. ...kyylmk. ...kyrok.. "
          "...klook.. ..kmkkk... .kmk...... kyk....... .k........"),
    # Battle fork, trident
    679: (".....k..k. ....kwkkwk ...kwkkwk. ...klkwkk. ...kllkkwk "
          "...kylmmk. ..kokkkk.. .kok...... kyk....... .k........"),
    # Gracos’s trident
    680: (".....k..k. ....kwkkwk ...kwkkwk. ...klklkk. ...klbkkwk "
          "...kybmmk. ..klkkkk.. .kbk...... kyk....... .k........"),
    # Sandstorm spear
    681: ("........k. .....kkkyk ....kyyyk. ....kyyok. ....klook. "
          "...kokkk.. .kkrk..... kyyk...... kyok...... .kk......."),
    # Halberd
    682: ("...kkk..k. ..kwwlkkwk ..kwlmkmk. ...kkmykk. ....kommmk "
          "...kokkmmk ..kok.kddk .kmk...kk. kyk....... .k........"),
    # Lightning lance, storm spear
    683: (".....kkkk. ....kwyyyk ...kyyokk. ...kwyyyk. ....kyok.. "
          "...kyok... ..kokk.... .krk...... kok....... .k........"),
    # Demon spear
    684: (".....k..k. ....kwkkwk ..kklkklk. .kwklkbkk. ..kllbkkwk "
          "...klmmmk. ..kykmkk.. .kok.kwk.. kbk...k... .k........"),
    # Hero spear
    685: ("........k. ......kkwk .....kbwk. ....kbwbk. ...kyrbk.. "
          "...koyk... ..kokk.... .kok...... kyk....... .k........"),
    # Metal slime spear, liquid metal spear, metal king spear
    686: ("...k.k..k. ..kykykkwk ...kyykwk. ..kyybwkk. ...kobbyyk "
          "...kdooykk ..kdkkykyk .kyk..k.k. kyk....... .k........"),
    # Poker, stud poker, split-pot poker
    687: ("........k. ....k..kwk ...kmkklk. ...kyyyk.. ..kmykok.. "
          "...krromk. ..krkmkk.. .kyk.k.... krk....... .k........"),
    # Red-hot poker
    688: ("........k. ....k..kbk ...kpkkpk. ...kyyyk.. ..kpykgk.. "
          "...krpgpk. ..krkpkk.. .kpk.k.... kyk....... .k........"),
    # ---- Poles
    # Laundry pole
    689: (".......kk. ......kwgk .....kggk. ....kggk.. ...kwgk... "
          "..kggk.... .kggk..... kwgk...... kgk....... .k........"),
    # Carrying pole
    690: (".......kk. ......kywk ......kyok .....kokk. ....kok... "
          "...kok.... .kkok..... kyyk...... kwok...... .kk......."),
    # Oaken pole
    691: ("......kkk. .....koyok ....koyork ....kyoork ....koork. "
          "...kokkk.. ..kok..... .kok...... kok....... .k........"),
    # Iron bar, steel bar, gigasteel bar
    692: ("........k. ......kkwk .....kwlk. ....kwlmk. ....klmdk. "
          "...klmkk.. ..kdkk.... .kmk...... kwk....... .k........"),
    # Pillar of strength
    693: ("......kkk. .....kwwlk ....klwllk ...kllmllk ..kwlmmdk. "
          ".klwwmdk.. kllmwwk... klmmdk.... kmmdk..... .kkk......"),
    # Sleepy stick, slumber stick
    694: ("......kkk. ....kkywyk ...kyyyyok ..kykkyook ..kykykok. "
          "...kykkok. ..kykook.. .kbkkkk... kyk....... .k........"),
    # Driller pillar
    695: (".......kk. ......kyok .....kyok. ....kyok.. ...kyok... "
          "..kyok.... .kyok..... kyok...... kok....... .k........"),
    # Killer pillar
    696: (".......kk. ......kork .....kork. ....kork.. ...kork... "
          "..kork.... .kork..... kork...... krk....... .k........"),
    # Mistick
    697: ("......kk.. .....kwbk. ....kwwbbk ...kkbbbpk ..kbkbbpk. "
          ".kbkwkkkk. .kbbkbk... .kwkbk.... kwkkk..... .k........"),
    # Optimistick
    698: ("......kk.. .....kwgk. ....kwwggk ...kkgggyk ..kgkggyk. "
          ".kgkwkkkk. .kggkgk... .kwkgk.... kykkk..... .k........"),
    # Ballistick
    699: ("......kk.. .....kwpk. ....kwwppk ...kkppprk ..kpkpprk. "
          ".kpkwkkkk. .kppkrk... .kwkpk.... krkkk..... .k........"),
    # Sadistick
    700: ("......k.k. ....kkwkwk ...kwklmk. ....klmdmk ...kwmdkk. "
          "...kmdkmk. ..kokk.k.. .kok...... kok....... .k........"),
    # Dragon rod, Xenlon rod
    701: (".......kk. ....kkkgyk .kkkkkrygk .kygggygk. ..kkgygk.. "
          "...kyggk.. ..kgkkgk.. .krk.kyk.. krk...k... .k........"),
    # Orichalcudgel
    702: ("........k. .....kkkwk ....kwbbk. ...kwbwbk. ...kbwbmk. "
          "...kwbmk.. ..kbkkk... .kbk...... kwk....... .k........"),
    # Knockout rod, senseless stick, catatonic cosh
    703: (".....kkkk. ....klwwwk ...klllwwk ...klpbwmk ...klppmdk "
          "...klmmdk. ..kmkkkk.. .kmk...... klk....... .k........"),
    # Coma cudgel
    704: (".....kkkk. ....kyyywk ...kyyyyyk ...kyrwyok ...korryok "
          "...kroook. ..krkkkk.. .kyk...... krk....... .k........"),
    # ---- Boomerangs
    # Boomerang
    705: (".......... ...kkkk... .kkywyykk. kwloyyyyok .kkkkoyyok "
          ".....koyok ......kllk ......kwlk .......kok ........k."),
    # Reinforced boomerang
    706: (".......... ...kkkk... .kkrwyykk. kwloryyyok .kkkkoyrrk "
          ".....krrok ......kllk ......kwlk .......kok ........k."),
    # Edged boomerang, cutting-edge boomerang
    707: (".......... ...k..k.k. .kkwkkwkwk klwbrrlwwk .kkbkkblwk "
          "...k..kblk ......kblk .......kwk .......klk ........k."),
    # Crucerang
    708: (".k......k. kwk....kwk krwk..kwrk .krwkkwrk. ..krrrrk.. "
          "..krrrrk.. .kwrkkrlk. kwrk..krlk klk....klk .k......k."),
    # Razor-wing boomerang, razer-wing boomerang, erazor-wing boomerang
    709: (".k........ kpkk..k.k. kplwkkpkwk .kpppplplk ..kpkkpplk "
          "...k.kpplk .....kpkpk ......kkpk ........k. .........."),
    # Swallowtail, eaglewing
    710: (".......... ..kk..kk.. .kyykkyok. kywdoydyyk .kykkoydok "
          "..k..kdoyk ......kyok ......kkyk .......kok ........k."),
    # Gusterang, blusterang
    711: ("....kkkk.. ...kwwbk.. ...kwbk... ...kwbk... ....kbbk.. "
          ".kkkbwbkk. kwwbbkbwbk kbbbk.kkwk .kkk...kbk ........k."),
    # Flametang boomerang, banefire boomerang
    712: (".k........ kykk..k.k. kroykkokyk .krrrrryok ..kokkrrok "
          "...k.krryk .....kokrk ......kkok ........k. .........."),
    # Pentarang
    713: ("....kk.... ...kwyk... kkkkyykkkk kwyyyyyyok .kyyooyok. "
          "..kyooyk.. .kyyyyyok. .kyokkyok. .kok..kok. ..k....k.."),
    # Hexarang
    714: ("....kk.... .kkkwwkkk. kwwkwlkwlk .kwwbblmk. ..kbwwbk.. "
          "..kbwwbk.. .kwlbbmmk. kwlkwmklmk .kkkwmkkk. ....kk...."),
    # Meteorang, asterang, stellarang
    715: ("....kkk... ...kbpk... kkkkppkkkk kblpwpplbk .kkpwwpkk. "
          "..kpwwpk.. ..kppplpk. .kplkkppk. .kbk..kbpk ..k....kk."),
    # Galaxarang
    716: ("....kkk... ...kpok... kkkkyokkkk kpoyyyoopk .kkowwokk. "
          "..kywwok.. ..kyoyook. .kookkrok. .kpk..kopk ..k....kk."),
    # ---- Claws
    # Stone claws
    717: ("......kkk. .....kmddk ..kkkoomdk .kllmmoodk kwlkmmdok. "
          "kwk.kmddk. klk.kwmk.. .k.kwlk... ...kwk.... ....k....."),
    # Iron claws, steel claws, gigasteel claws
    718: (".....kkkk. ....klommk ...kollomk ..kwwollok .kwkwwomk. "
          ".kwkwkmk.. kwklkmk... klklkmk... .kklkmk... ...k.k...."),
    # Sacred claws
    719: (".....kkkk. ....kyybbk ...kbywybk ..kwybyybk .kwkwybbk. "
          ".kwkwkmk.. kwklkmk... klklkmk... .kklkmk... ...k.k...."),
    # Razor claws
    720: (".....kkkk. ....kyrrok ...kyrrrok ..kwryrrok .kwkworok. "
          ".kwkwkbk.. kwkbkbk... kwkbkbk... .kkbkbk... ...k.k...."),
    # Crow’s claws, kestrel claws, kite claws
    721: (".......kk. ......krrk .....krrok ....kyrrk. ..kkyyok.. "
          ".kwwyyok.. kwkkwkwk.. klkwkkwk.. .kklkklk.. ...k..k..."),
    # Handrills, hammer handrills
    722: ("......kkk. .....kmddk ...kkmlmdk ..kwymmdk. ..kwlymdk. "
          ".kwlwmok.. .klwmdk... kwlmkk.... klkk...... .k........"),
    # Dragon claws
    723: ("......kkk. ...k.kyggk ..kbkygykk ..kyyyyggk ..kyygyybk "
          ".kwbkkygk. kwbk.kwbk. kbk.kwbk.. .k..kbk... .....k...."),
    # Fire claws, combusticlaws
    724: ("......kkk. .....korrk ....koorrk ..kkyoork. .kykyyorrk "
          ".kykykokok kykykok.k. kokokok... .kkokok... ...k.k...."),
    # Cobra claws, king cobra claws
    725: ("......kkk. ...k.kppyk ..kpkppypk ..kppppppk ..kyoyppk. "
          ".kyoyokyk. kyoyokkok. koyokkyk.. kokk.kok.. .k....k..."),
    # Beast claws, beastmaster claws
    726: (".....k.k.. ....kwkwkk ...kkwowwk ..kloyolk. .kpkpowlwk "
          ".kpkpkpkk. kpkpkpk... klkpkpk... .kklklk... ...k.k...."),
    # Orichalcum claws
    727: (".....kkkk. ....kwbbbk ...kwwbbpk ..kwbwbbpk .kwkbbpbk. "
          ".kwkbkbk.. kwkbkbk... kbkbkpk... .kkbkpk... ...k.k...."),
    # Dragonlord claws, Dragovian claws, Dragovian lord claws
    728: (".....k.k.. ....kokrkk ...kkoorrk ..kloyork. .klklorrrk "
          ".klklkmkk. klklkmk... kmkmkmk... .kkmkmk... ...k.k...."),
    # Xenlon claws
    729: (".....k.k.. ....kbkokk ...kkbbobk ..kybbybk. .kykybmbmk "
          ".kykykokk. kykokok... kykokok... .kkokok... ...k.k...."),
    # ---- Bows
    # Potshot bow, hotshot bow
    730: ("........k. .......kyk ......klok .....klkyk ....klkkyk "
          "...klk.kok ..klk.kmdk .klkkkmdk. kyoyyomk.. .kkkkkk..."),
    # Short bow, longbow
    731: (".......kk. ......kyyk ......klok .....klkmk ....klkkmk "
          "...klk.kyk .kklk.kyok kylkkkyok. kyommyok.. .kkkkkk..."),
    # Hunter’s bow
    732: (".......kk. ......klyk ......kppk .....kpkok ....kpkkwk "
          "...kpk.kyk ..kpk.krok .kpkkkrrk. kpyowyok.. .kkkkkk..."),
    # Fuddle bow
    733: ("........k. .......kpk ......krpk .....krkpk ....krkppk "
          "...krkkpwk ..krkkkrk. .krkpprk.. kpppwpk... .kkkkk...."),
    # Cheiron’s bow
    734: (".......kk. ......kwlk ......kblk .....kbkmk ....kbkkwk "
          "...kbk.kwk .kkbk.kork kwbkkkork. kllmwwok.. .kkkkkk..."),
    # Blowy bow, billowing bow, blustery bow
    735: ("......k.k. .....kbkbk .....kwbbk .....kwbbk ....kykwbk "
          ".kkkykkbbk kbwwkkoyk. .kbbwbyk.. kbbbbbk... .kkkkk...."),
    # Great bow
    736: (".......kk. ......kyyk ......klok .....klkyk ....klkyok "
          "...klkkyok .kklkkkrok kylkyyrrk. kyoyoook.. .kkkkkk..."),
    # Purblind bow, blinding bow
    737: ("........k. .......kgk ......kggk .....kgkyk ....kgkyyk "
          "...kgkkok. ..kgkkrk.. .kgkyok... kgyyyk.... .kkkk....."),
    # Oh-no bow
    738: ("........k. .......krk ......kmlk .....kmkmk ....kmkmlk "
          "...kmkkkmk ..kmk.krdk .kmkmkrrk. krlmlmdk.. .kkkkkk..."),
    # Odin’s bow
    739: (".......kk. ......krok ......kpok .....kpkrk ....kbkkok "
          "...kbk.kok .kkpk.kpyk krpkkkpyk. koorooyk.. .kkkkkk..."),
    # Angel’s bow, archangel’s bow, aeon’s bow
    740: ("........k. .......kok ......klok .....klkyk ....klkoyk "
          "...klkkowk ..klkkkbk. .klkoobk.. kooyywk... .kkkkk...."),
    # Seraph’s bow
    741: ("........k. .......kbk ......kpbk .....kpkbk ....kpkbyk "
          "...kpkkbok ..kpkkkrk. .kpkbbrk.. kbbbyok... .kkkkk...."),
}
