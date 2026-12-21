# Historical Water’s Edition patch source. See README.md in this directory.
"""v114 regional alchemy material drop table for 103 zero-material ordinary monsters.

All 103 target monsters are ordinary (`z*`) monsters that had ZERO `subtype=28`
alchemy materials in vanilla/v113 (dropping 2 herbs/medicines, chimaera wings,
or shop-purchasable gear). Nine zero-material ordinary monsters whose slots hold
irreplaceable unique `Species=1` items (or the scripted tutorial battle twin)
are intentionally left untouched in `SKIPPED_V114`.

Every patched row preserves:
  - `1 <= new_r1 <= new_r2 <= 6` (Common at least as frequent as Rare)
  - `new_d1 != new_d2`, both valid bilingual item IDs
  - Exact original step rate on the kept drop (swapping S1/S2 on 4 rows so
    `rate1 <= rate2` holds and unique rare drops roll first in `S2`).
"""

# Schema: (idx, mid, rom_off_v113, old_r1, old_r2, old_d1, old_d2, new_r1, new_r2, new_d1, new_d2)
PATCHES_V114 = [
    # === T1: Angel Falls & The Hexagon (8) ===
    (  3,   4, 0x0D9FD790, 2, 4, 22000, 22019, 2, 3, 22000, 22083),  # dracky / vampivol -> +wing of bat (1/32)
    (  6,   7, 0x0D9FD91C, 3, 5, 22018, 22015, 3, 4, 22018, 22102),  # firespirit / feu follet -> +toad oil (1/64)
    ( 19,  20, 0x0D9FDFD0, 3, 4, 22019, 20100, 3, 4, 22070, 20100),  # mecha-mynah / rouage-gorge -> +iron nails (1/32)
    ( 22,  23, 0x0D9FE15C, 2, 4, 13005, 12498, 3, 4, 22091, 12498),  # bodkin archer / archer vert -> +belle cap (1/32)
    ( 29,  30, 0x0D9FE4F8, 3, 4, 22018, 13305, 3, 4, 22018, 22099),  # spirit / esprit -> +evencloth (1/64)
    ( 55,  56, 0x0D9FF260, 2, 4, 22000, 22018, 3, 4, 22087, 22018),  # teeny sanguini / sanguini vache -> +slimedrop (1/32)
    ( 56,  57, 0x0D9FF2E4, 1, 5, 22004, 22007, 1, 3, 22004, 22092),  # cruelcumber / concombrageur -> +fisticup (1/32)
    ( 62,  63, 0x0D9FF5FC, 3, 4, 22004, 16094, 3, 4, 22105, 16094),  # sacksquatch / sacasable -> +manky mud (1/32)

    # === T2: Stornway Region (4) ===
    (  8,   9, 0x0D9FDA24, 1, 5, 22000, 22023, 2, 5, 22091, 22023),  # funghoul / champigoule -> +belle cap (1/16)
    ( 27,  28, 0x0D9FE3F0, 4, 4, 16095, 19150, 3, 4, 22085, 19150),  # hammerhood / marteleur -> +magic beast hide (1/32)
    ( 34,  35, 0x0D9FE78C, 3, 4, 16213, 20403, 3, 3, 16213, 22088),  # winkster / fée tide -> +butterfly wing (1/32)
    ( 59,  60, 0x0D9FF470, 2, 4, 21296, 20005, 3, 4, 22101, 20005),  # wooper trooper / défamphibien -> +tortoiseshell (1/32)

    # === T3: Zere, Doomingale Forest & Brigadoom (8) ===
    ( 11,  12, 0x0D9FDBB0, 2, 3, 20403, 13305, 3, 3, 22089, 13305),  # meowgician / miaougicien -> +kitty litter (1/32)
    ( 23,  24, 0x0D9FE1E0, 1, 4, 22004, 15200, 1, 3, 22004, 22086),  # bodkin fletcher / dardeur -> +magic beast horn (1/32)
    ( 28,  29, 0x0D9FE474, 3, 6, 16095, 22047, 3, 6, 22103, 22047),  # brownie / martebrun -> +lambswool (1/32)
    ( 35,  36, 0x0D9FE810, 3, 5, 17404, 20494, 3, 5, 22095, 20494),  # blinkster / fée brile -> +flurry feather (1/32)
    ( 40,  41, 0x0D9FEAA4, 3, 4, 20300, 22015, 3, 4, 22104, 22015),  # lunatick / luna-tique -> +snakeskin (1/32)
    ( 44,  45, 0x0D9FECB4, 3, 4, 22022, 22021, 3, 3, 22022, 22094),  # cumaulus / flammulus -> +fresh water (1/32)
    ( 47,  48, 0x0D9FEE40, 2, 5, 21291, 21091, 2, 3, 21291, 22071),  # leery lout / bouclieux -> +iron ore (1/32)
    ( 74,  85, 0x0D9FFC2C, 3, 5, 15003, 20004, 3, 3, 15003, 22070),  # skeleton / squelette -> +iron nails (1/32)

    # === T4: Coffinwell & Quarantomb (9 + 1 twin) ===
    (  2,   3, 0x0D9FD70C, 4, 6, 22001, 22045, 3, 6, 22071, 22045),  # metal slime / gluant de métal -> +iron ore (1/32)
    (  7,   8, 0x0D9FD9A0, 1, 4, 22018, 22010, 1, 3, 22018, 22093),  # lost soul / flammerolle -> +lava lump (1/32)
    ( 30,  31, 0x0D9FE57C, 2, 5, 13305, 12496, 3, 5, 22143, 12496),  # mean spirit / esprit frappeur -> +grubby bandage (1/32)
    ( 37,  38, 0x0D9FE918, 2, 5, 22039, 18004, 2, 4, 22039, 22106),  # cannibox / canniboîte -> +corundum (1/64)
    ( 50,  51, 0x0D9FEFCC, 2, 5, 22000, 13011, 3, 5, 22120, 13011),  # slugger / limasson -> +seashell (1/32)
    ( 67,  78, 0x0D9FF890, 1, 3, 22007, 22001, 1, 2, 22007, 22117),  # leafy larrikin / foufolia -> +slipweed (1/16)
    ( 72,  83, 0x0D9FFB24, 3, 4, 21192, 20005, 3, 3, 21192, 22096),  # earthenwarrior / cavalier de glaise -> +royal soil (1/32)
    (121, 132, 0x0DA01468, 4, 5, 20494, 22015, 4, 5, 18018, 22015),  # magus / mage -> +sorcerer's stone (1/64)
    (136, 147, 0x0DA01C24, 3, 4, 22010, 20503, 3, 3, 22010, 22071),  # chariot chappie / hécatombereau -> +iron ore (1/32)
    (280, 297, 0x0DA06664, 4, 6, 22001, 22045, 3, 6, 22071, 22045),  # metal slime (twin) -> +iron ore (1/32)

    # === T5: Alltrades Abbey & Tower of Trades (3) ===
    ( 24,  25, 0x0D9FE264, 3, 4, 12498, 13203, 3, 4, 22024, 13203),  # bodkin bowyer / tire-flèches -> +wakerobin (1/32)
    ( 36,  37, 0x0D9FE894, 3, 4, 22015, 12496, 3, 3, 22015, 18018),  # jinkster / fée lée -> +sorcerer's stone (1/32)
    (108, 119, 0x0DA00DB4, 4, 5, 20006, 13192, 3, 5, 21297, 13192),  # restless armour / armure errante -> +silver platter (1/32)

    # === T6: Porth Llaffan, Slurry Coast & Tywll Cave (3) ===
    ( 15,  16, 0x0D9FDDC0, 2, 3, 22007, 22008, 2, 3, 22094, 22008),  # man o' war / méduse -> +fresh water (1/16)
    ( 57,  58, 0x0D9FF368, 2, 5, 22001, 20506, 2, 4, 22001, 18016),  # zumeanie / tropiconcombre -> +gold rosary (1/64)
    ( 68,  79, 0x0D9FF914, 3, 4, 22003, 22008, 3, 3, 22003, 22119),  # bud brother / folidaire -> +narspicious (1/32)

    # === T7: Dourbridge & Heights of Loneliness (4) ===
    ( 80,  91, 0x0D9FFF44, 2, 3, 22019, 17405, 3, 3, 22098, 17405),  # beakon / rapastrident -> +thunderball (1/32)
    (112, 123, 0x0DA00FC4, 4, 5, 21004, 12191, 3, 5, 22072, 12191),  # metal slime knight / monte-gluant de métal -> +platinum ore (1/32)
    (127, 138, 0x0DA01780, 3, 4, 22001, 22005, 3, 3, 22001, 22118),  # treeface / tronc-bine -> +thinkincense (1/32)
    (130, 141, 0x0DA0190C, 2, 5, 22019, 18023, 3, 5, 22100, 18023),  # hocus chimaera / archimère -> +brighten rock (1/32)

    # === T8: Bloomingdale, The Bad Cave & Ocean (14 + 2 twins) ===
    ( 41,  42, 0x0D9FEB28, 3, 4, 20301, 22005, 3, 4, 22119, 22005),  # raving lunatick / fana-tique -> +narspicious (1/32)
    ( 49,  50, 0x0D9FEF48, 4, 5, 21004, 20006, 4, 4, 21004, 22075),  # gum shield / rebonclier -> +gold bar (1/64)
    ( 51,  52, 0x0D9FF050, 3, 5, 13012, 17403, 3, 3, 13012, 22117),  # sluggernaut / limassif -> +slipweed (1/32)
    ( 58,  59, 0x0D9FF3EC, 3, 5, 22033, 20506, 3, 4, 22033, 22124),  # scourgette / secourgette -> +aggressence (1/64)
    ( 61,  62, 0x0D9FF578, 3, 4, 12191, 20010, 3, 4, 22093, 20010),  # axolhotl / ardamphibien -> +lava lump (1/32)
    ( 75,  86, 0x0D9FFCB0, 3, 4, 13103, 20012, 2, 4, 22071, 20012),  # skeleton soldier / soldat squelette -> +iron ore (1/16)
    ( 96, 107, 0x0DA00784, 3, 6, 18013, 22041, 2, 6, 22095, 22041),  # whirly girly / typhonphonphon -> +flurry feather (1/16)
    (122, 133, 0x0DA014EC, 4, 4, 13325, 15039, 3, 4, 22118, 15039),  # shaman / shaman -> +thinkincense (1/32)
    (124, 135, 0x0DA015F4, 2, 5, 18006, 13183, 2, 4, 18006, 22123),  # mandrake major / caporal mandragor -> +finessence (1/64)
    (190, 204, 0x0DA037FC, 3, 6, 18007, 18032, 3, 6, 22112, 18032),  # aggrosculpture / rapace-muraille -> +resurrock (1/32)
    (200, 217, 0x0DA03D24, 2, 5, 19150, 13003, 2, 3, 19150, 22115),  # cyclops / cyclope -> +flintstone (1/32)
    (241, 258, 0x0DA05248, 2, 5, 22023, 19053, 2, 3, 22023, 22121),  # king crab / crabsolutiste -> +crimson coral (1/32)
    (243, 260, 0x0DA05350, 3, 4, 18006, 20805, 3, 3, 18006, 22121),  # riptide / rase-marée -> +crimson coral (1/32)
    (246, 263, 0x0DA054DC, 3, 5, 18006, 20408, 3, 3, 18006, 22097),  # abyss diver / abyssaure -> +ice crystal (1/32)
    (257, 274, 0x0DA05A88, 2, 5, 19150, 13003, 2, 3, 19150, 22115),  # cyclops (twin) -> +flintstone (1/32)
    (265, 282, 0x0DA05EA8, 3, 6, 18007, 18032, 3, 6, 22112, 18032),  # aggrosculpture (twin) -> +resurrock (1/32)

    # === T9: Gleeba, Djust Desert & Plumbed Depths (3) ===
    ( 38,  39, 0x0D9FE99C, 2, 4, 22039, 18016, 2, 4, 22039, 22075),  # mimic / imitapeur -> +gold bar (1/64)
    ( 83,  94, 0x0DA000D0, 2, 4, 18016, 13790, 2, 4, 18016, 22077),  # lesionnaire / lésionnaire -> +Hephaestus' flame (1/64)
    (173, 187, 0x0DA02F38, 3, 6, 18007, 22038, 3, 4, 18007, 22075),  # gold golem / golem d'or -> +gold bar (1/64)

    # === T10: Batsureg, Urdus Marshland, Mt Ulzuun & Gerzuun (6) ===
    ( 84,  95, 0x0DA00154, 4, 5, 12790, 20508, 3, 5, 22113, 20508),  # deadcurion / sangturion -> +mirrorstone (1/32)
    (109, 120, 0x0DA00E38, 4, 5, 20010, 13180, 3, 5, 22073, 13180),  # infernal armour / armure infernale -> +mythril ore (1/32)
    (123, 134, 0x0DA01570, 3, 6, 13325, 22046, 3, 6, 22090, 22046),  # sorcerer / sorcier -> +glass frit (1/32)
    (128, 139, 0x0DA01804, 2, 4, 22003, 22021, 2, 3, 22003, 22119),  # treevil / arbomination -> +narspicious (1/32)
    (142, 153, 0x0DA01F3C, 2, 4, 22005, 19057, 3, 4, 22141, 19057),  # peckerel / pirvert -> +nectar (1/32)
    (203, 220, 0x0DA03EB0, 1, 6, 19150, 22047, 3, 6, 22124, 22047),  # troll / troll -> +aggressence (1/32)

    # === T11: Swinedimples, Snowberia & Old School (4) ===
    ( 87,  98, 0x0DA002E0, 2, 6, 12411, 21395, 3, 6, 22118, 21395),  # teaky mask / maskoteck -> +thinkincense (1/32)
    (132, 143, 0x0DA01A14, 4, 5, 12700, 19058, 3, 5, 22099, 19058),  # raving reaper / épouvantaille -> +evencloth (1/32)
    (191, 205, 0x0DA03880, 3, 5, 18016, 13300, 3, 5, 22118, 13300),  # wight priest / prêtre maudit -> +thinkincense (1/32)
    (242, 259, 0x0DA052CC, 2, 4, 13102, 20806, 2, 4, 22097, 20806),  # icikiller / glaciatueur -> +ice crystal (1/16)

    # === T12: Wormwood Creek & The Bowhole (4 + 2 twins) ===
    ( 45,  46, 0x0D9FED38, 3, 5, 22021, 21390, 3, 5, 22077, 21390),  # hell niño / cramulus -> +Hephaestus' flame (1/32)
    ( 48,  49, 0x0D9FEEC4, 4, 4, 20010, 21290, 3, 4, 22113, 21290),  # grim grinner / boucliblindé -> +mirrorstone (1/32)
    (178, 192, 0x0DA031CC, 4, 5, 13180, 12790, 3, 4, 22073, 13180),  # harmour / hauberserker -> +mythril ore (1/32) [SWAP]
    (195, 212, 0x0DA03A90, 4, 5, 20408, 13700, 3, 5, 22108, 13700),  # python priest / vicaire vipère -> +celestial skein (1/32)
    (262, 279, 0x0DA05D1C, 4, 5, 13180, 12790, 3, 4, 22073, 13180),  # harmour (twin) -> +mythril ore (1/32) [SWAP]
    (266, 283, 0x0DA05F2C, 3, 5, 22021, 21390, 3, 5, 22077, 21390),  # hell niño (twin) -> +Hephaestus' flame (1/32)

    # === T13: Upover & The Magmaroo (1) ===
    (125, 136, 0x0DA01678, 2, 5, 18006, 20001, 2, 4, 18006, 22081),  # mandrake marauder / soldat mandragor -> +enchanted stone (1/64)

    # === T14: Gittingham Palace, Oubliette & Realm of the Mighty (13 + 2 twins) ===
    (110, 121, 0x0DA00EBC, 5, 6, 13184, 22050, 3, 6, 22073, 22050),  # lethal armour / armure fatale -> +mythril ore (1/32)
    (126, 137, 0x0DA016FC, 4, 5, 18006, 20013, 4, 4, 18006, 22081),  # mandrake marshal / général mandragor -> +enchanted stone (1/64)
    (154, 168, 0x0DA0256C, 2, 5, 18031, 12180, 2, 4, 18031, 22116),  # barbatos / barbatos -> +malicite (1/64)
    (156, 170, 0x0DA02674, 2, 5, 18006, 20811, 2, 4, 18006, 22114),  # red dragon / dragon rouge -> +sunstone (1/64)
    (181, 195, 0x0DA03358, 4, 6, 19062, 21396, 4, 6, 22116, 21396),  # fright knight / seigneur malheur -> +malicite (1/64)
    (182, 196, 0x0DA033DC, 4, 6, 21396, 12184, 4, 4, 21396, 22074),  # night knight / seigneur terreur -> +densinium (1/64)
    (184, 198, 0x0DA034E4, 3, 6, 22009, 13604, 3, 4, 22009, 22144),  # prism peacock / dark-en-ciel -> +technicolour dreamcloth (1/64)
    (196, 213, 0x0DA03B14, 5, 6, 13600, 22017, 4, 5, 22116, 13600),  # cobra cardinal / cardinal crotale -> +malicite (1/64) [SWAP]
    (201, 218, 0x0DA03DA8, 4, 5, 18000, 19151, 4, 4, 18000, 22074),  # gigantes / géant -> +densinium (1/64)
    (204, 221, 0x0DA03F34, 2, 4, 19150, 16216, 2, 4, 19150, 22074),  # boss troll / chef troll -> +densinium (1/64)
    (205, 222, 0x0DA03FB8, 3, 5, 22002, 19159, 4, 5, 22075, 19159),  # great troll / grand troll -> +gold bar (1/64)
    (226, 243, 0x0DA04A8C, 3, 5, 13184, 20512, 3, 4, 13184, 22082),  # charmour / heaumage -> +ethereal stone (1/64)
    (244, 261, 0x0DA053D4, 4, 5, 20804, 13187, 3, 5, 22084, 13187),  # claws / griffeur -> +astral plume (1/32)
    (264, 281, 0x0DA05E24, 4, 6, 19062, 21396, 4, 6, 22116, 21396),  # fright knight (twin) -> +malicite (1/64)
    (281, 298, 0x0DA066E8, 5, 6, 13184, 22050, 3, 6, 22073, 22050),  # lethal armour (twin) -> +mythril ore (1/32)

    # === T16: High-Level Post-Game Grottoes (12) ===
    ( 52,  53, 0x0D9FF0D4, 4, 5, 15032, 17116, 4, 4, 15032, 22109),  # sluggerslaught / limastard -> +sainted soma (1/64)
    (162, 176, 0x0DA0298C, 1, 4, 18006, 20811, 1, 4, 18006, 22080),  # drakulord / draculord -> +saint's ashes (1/64)
    (180, 194, 0x0DA032D4, 4, 6, 12790, 21393, 3, 6, 22082, 21393),  # alarmour / alarmure -> +ethereal stone (1/32)
    (185, 199, 0x0DA03568, 4, 5, 20111, 21390, 4, 4, 20111, 22114),  # bird of terrordise / oiseau de peuradis -> +sunstone (1/64)
    (209, 226, 0x0DA041C8, 5, 6, 20015, 13209, 4, 6, 22076, 13209),  # slionheart / monte-gluancêtre -> +orichalcum (1/64)
    (222, 239, 0x0DA0487C, 3, 5, 18031, 21392, 3, 4, 18031, 22082),  # freaky tiki / traumasque -> +ethereal stone (1/64)
    (223, 240, 0x0DA04900, 2, 5, 18006, 12183, 3, 5, 22074, 12183),  # mandrake monarch / commandragor -> +densinium (1/32)
    (224, 241, 0x0DA04984, 3, 4, 20611, 13329, 3, 3, 20611, 22110),  # cumulus hex / cumulus rex -> +lucida shard (1/32)
    (227, 244, 0x0DA04B10, 4, 5, 12184, 12183, 4, 5, 22076, 12183),  # blight knight / seigneur saigneur -> +orichalcum (1/64)
    (236, 253, 0x0DA04FB4, 3, 5, 15032, 20814, 4, 5, 22107, 20814),  # hammer horror / vilerequin marteau -> +reset stone (1/64)
    (237, 254, 0x0DA05038, 4, 6, 12499, 13390, 4, 4, 22080, 12499),  # boa bishop / prélat boa -> +saint's ashes (1/64) [SWAP]
    (251, 268, 0x0DA05770, 4, 5, 20002, 20015, 4, 5, 22080, 20015),  # prime slime / monte-gluantique -> +saint's ashes (1/64)
]

SKIPPED_V114 = [
    ( 26,  27, "z014b", "liquid metal slime / gluant de mercure", "D2 depressing shoes [17188] unique Species=1; D1 agility ring [18013] iconic metal-slime alchemy base"),
    (107, 118, "z006c", "bomboulder / vulcanobombe", "D2 Yggdrasil dew [22014] unique Species=1; D1 rockbomb shard [22033] high-demand alchemy ingredient"),
    (192, 206, "z057b", "wight king / roi maudit", "Both slots unique Species=1 non-shop/non-craft items"),
    (214, 231, "z081b", "vermil lion / vermilion", "Both slots unique Species=1 non-shop/non-craft equipment"),
    (230, 247, "z057c", "wight emperor / empereur maudit", "Both slots unique Species=1 non-shop/non-craft equipment"),
    (233, 250, "z066c", "grim reaper / glauque-mitaine", "Both slots unique Species=1 non-shop/non-craft equipment"),
    (260, 277, "z081b", "vermil lion / vermilion (twin)", "Event twin of #231; both slots unique Species=1"),
    (275, 292, "z063a", "cruelcumber / concombrageur (intro twin)", "Scripted first tutorial battle with Aquila; roaming #57 is patched"),
    (277, 294, "z014b", "liquid metal slime / gluant de mercure (twin)", "Event twin of #27"),
]
