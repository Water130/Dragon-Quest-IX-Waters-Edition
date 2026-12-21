# Historical Water’s Edition patch source. See README.md in this directory.
"""v115 bookshelf recipe redistribution across the 50 story bookshelves.

Moves all incoherent late alchemy recipes earlier so that:
  - Every recipe whose output is sold in a T5..T14 shop unlocks strictly BEFORE
    that town's shop (`new_shelf_tier < item_shop_tier`).
  - Every recipe whose output is sold in T1..T4 shops sits on Coffinwell (`T4`),
    the earliest story bookshelf town after unlocking the Krak Pot.
  - Premature endgame recipes sitting on Coffinwell (`1302.0`, `1312.4`) and
    Dourbridge (`1805.1`) move cleanly onto matching late-game shelves while
    keeping themed equipment sets (Platinum, Gigasteel/Trempacier, Dragon,
    Fire/Lightning, Sacred/Elemental) intact.
  - Strictly bijective and slot-count preserving across all 50 story shelves
    (`htana{C,D,H,M,S,X}.gp2`), leaving the paired Stornway Inn Lv.3/4 shelves
    (`htanaR.gp2` 50306/50406) untouched and `water/qmark.bin` 100% unchanged.
  - Identical 32-bit recipe ID edits apply in-place to all 5 language `.bin`
    members (`it, fr, en, de, es`) in each affected `.gp2` archive.
"""
from collections import Counter

# Story progression tiers for all 37 shops in data/bin/menu/shopdata1.bin
SHOP_TIER = {
    32: 1, 34: 1,                  # T1: Angel Falls
    0: 2, 1: 2, 2: 2, 36: 2,       # T2: Stornway
    3: 3,                          # T3: Zere
    4: 4, 5: 4, 6: 4,              # T4: Coffinwell
    7: 5,                          # T5: Alltrades Abbey
    8: 6, 9: 6, 10: 6,             # T6: Porth Llaffan / Slurry Quay
    11: 7, 12: 7, 15: 7, 35: 7,    # T7: Dourbridge
    13: 8, 14: 8, 16: 8,           # T8: Bloomingdale
    17: 9, 18: 9, 19: 9,           # T9: Gleeba
    20: 10, 21: 10, 22: 10,        # T10: Batsureg
    23: 11,                        # T11: Swinedimples
    24: 12, 25: 12, 26: 12,        # T12: Wormwood Creek
    27: 13, 28: 13, 29: 13, 33: 13,# T13: Upover / Ultimate Key
    30: 14, 37: 14,                # T14: Postgame
}

# Story progression tiers for all 58 recipe bookshelves (map_id -> tier)
SHELF_TIER = {
    1302: 4, 1303: 4, 1305: 4, 1310: 4, 1311: 4, 1312: 4,  # T4: Coffinwell
    50306: 4, 50406: 4,                                     # T4+: Stornway Inn Lv3/4 (untouched)
    4202: 5,                                                # T5: Alltrades Abbey
    1505: 6, 1701: 6,                                       # T6: Porth Llaffan / Slurry Quay
    1803: 7, 1805: 7,                                       # T7: Dourbridge
    1902: 8, 1907: 8,                                       # T8: Bloomingdale
    203: 9, 209: 9, 7804: 9,                                # T9: Gleeba / Plumbed Depths
    5902: 10, 6001: 10,                                     # T10: Khaalag / Lonely Plains
    2103: 11, 2105: 11,                                     # T11: Swinedimples Academy
    2203: 12, 2204: 12, 2205: 12, 407: 12, 408: 12,         # T12: Wormwood / Gittingham
    2301: 13, 2308: 13, 5704: 13, 8302: 13, 8703: 13,       # T13: Upover / Mt Ulbaruun / Gittish / Realm
    16000: 14, 16500: 14, 16600: 14, 16900: 14,             # T14: Postgame grottos/houses
}

# Exact slot-preserving bijective overrides for modified story shelves:
# (map_id, shelf_id) -> new ordered list of recipe IDs (same length as vanilla).
SHELF_OVERRIDES = {
    # === T4: Coffinwell (early craftables replacing misplaced T10..T14 Fire/Lightning & Hephaestus) ===
    # 1302.0 (12): Sacred/Wind/Force set (ex-6001.0) + Tortoise set (ex-1505.2) + Pointy Hat (ex-1803.1)
    (1302, 0): [52, 53, 84, 98, 113, 114, 115, 144, 188, 220, 221, 337],
    # 1312.4 (5): Keep Lunaria + Magic Water; replace late 454/458/470 with early T6..T7 hats/shorts
    (1312, 4): [446, 451, 333, 287, 346],

    # === T6: Porth Llaffan (Platinum Set + T7 shop-beating Holy Lance / Canny Cap / Silver Shield) ===
    # 1505.1 (6): Keep Pioneer/Hermes/Feather Headband; replace late 334/338/343 with 22/349/205
    (1505, 1): [331, 332, 340, 22, 349, 205],
    # 1505.2 (5): Complete Platinum Set (ex-1902.0, 2 towns before Bloomingdale T8 shops!)
    (1505, 2): [6, 187, 198, 311, 223],

    # === T7: Dourbridge (Gigasteel/Trempacier Armour + T8 shop-beating Watermaul / Falcon Earring) ===
    # 1803.1 (6): Keep Hunter/Fur/Talisman/Musketeer hats; replace 337/346 with 57/45
    (1803, 1): [57, 341, 342, 345, 45, 350],
    # 1805.1 (6): Complete Gigasteel/Trempacier Armour Set (ex-203.0; ex-1805.1 endgame items move to T13)
    (1805, 1): [190, 309, 219, 361, 290, 387],

    # === T8: Bloomingdale (T9 shop-beating Sandstorm/Crucerang/Lightning Staff + early Boomerangs/Bows) ===
    # 1902.0 (5): Sandstorm Spear (26), Crucerang (158), Reinforced/Edged Boomerang (156, 157), Lightning Staff (54)
    (1902, 0): [26, 156, 157, 158, 54],
    # 1907.0 (5): Keep Bird claws/fan/rang; replace 333 (moved to T4) with Longbow (172)
    (1907, 0): [99, 100, 119, 161, 172],

    # === T9: Gleeba (T10 shop-beating Fire & Ice Shields + mid weapons/bows/tridents) ===
    # 203.0 (6): Fire Shield (196), Ice Shield (197), Warrior Sword (1), Spellward (4), Halberd (25), Sleepy Stick (85)
    (203, 0): [196, 197, 1, 4, 25, 85],
    # 203.4 (6): Keep Driller Pillar (101) + Hunter/Sharpshooter Bows (173, 174) + Trident/Tsunami/Super Slip (23, 24, 58)
    (203, 4): [101, 173, 174, 23, 24, 58],
    # 203.6 (6): Gold Tiara (338), Gold Circlet (343), Super Slip (288), Strange Potion (454), Hephaestus Flame (458), Aggressence (470)
    (203, 6): [338, 343, 288, 454, 458, 470],

    # === T10: Khaalag Coast & Lonely Plains (T11..T12 shop-beating Thinking Cap, Lava Staff, Moon Axe, Bull Helm, etc.) ===
    # 5902.0 (6): Thinking Cap (313, T11 shop), Lava Staff (56, T11 shop), Moon Axe (133, T12), Full Moon Axe (134),
    #             Raging Bull Helm (315, T12), Payback Pumps (388, T12)
    (5902, 0): [313, 56, 133, 134, 315, 388],
    # 6001.0 (6): Gale Bow (175, T12 shop), Gust/Tempest Bows (176, 177), Lunar/Solar Fans (123, 124), Sun Crown (322)
    (6001, 0): [175, 176, 177, 123, 124, 322],

    # === T11: Swinedimples Academy (Complete Dragon Set BEFORE T12 Wormwood + T12/T13 upgrades) ===
    # 2103.3 (9): Keep Rune/Futhark/Scholar/Saint/Magic/Wisdom/Bracer; replace 313/349 with Solar Crown (323) & King Axe (135)
    (2103, 3): [59, 60, 323, 314, 135, 268, 269, 270, 422],
    # 2103.4 (9): Complete 9-piece Dragon Set (ex-2308.0, now 1 town BEFORE Wormwood T12 Dragon shops!)
    (2103, 4): [7, 72, 90, 199, 226, 245, 280, 253, 301],
    # 2103.10 (9): Keep Ice/Wind/Flowing gear (42,43,87,88,89,138,139,271); replace 197 (moved to T9) with Mythril Coif (312)
    (2103, 10): [42, 43, 87, 88, 89, 312, 138, 139, 271],

    # === T12: Wormwood Creek & Gittingham (T13 shop-beating Fire/Lightning/Geo/Gale/Mirror/Mythril + Dawn/Heavenly) ===
    # 407.0 (6): Keep Demon/Cobra/Executioner (29,73,74,104,137); replace 45 (moved to T7) with Mirror Armour (230, T13 shop!)
    (407, 0): [29, 230, 73, 74, 104, 137],
    # 2203.0 (6): Fire Blade (10, T13), Lightning Lance (27, T13), Fire Claws (102, T13),
    #             Groundbreaker (146, T13), Gale Force (162, T13), Mythril Helm (318, T13)
    (2203, 0): [10, 27, 102, 146, 162, 318],
    # 2205.0 (6): Keep Soul Breaker (44), Razor Wing (160), Tempest Shield (200); replace 135/315/388 with
    #             Dawn Blade (5), Heavenly Spear (21), Rabbit Ears (334, T13 shop!)
    (2205, 0): [44, 5, 160, 200, 21, 334],

    # === T13: Upover / Mt Ulbaruun / Gittish Empire / Realm of the Mighty (Endgame upgrades & T14 shop-beating items) ===
    # 2308.0 (9): Endgame Fire/Lightning/Holy upgrades: Inferno Blade (11), Storm Spear (28), Lightning Conductor (55),
    #             Combusticlaws (103), Flametang (164, T14 shop!), Blazetang (165), White Shield (193), White Knight Shield (203), Holy Mail (228)
    (2308, 0): [11, 28, 55, 103, 164, 165, 193, 203, 228],
    # 5704.1 (9): Keep Ogre/Boss/Minotaur/Spiked/Heavy/Guard gear; replace 318 (moved to T12) with Critical Fan (125, T14 shop!)
    (5704, 1): [204, 206, 125, 316, 227, 364, 365, 401, 402],
    # 8302.0 (8): Earthsplitter/Groundshaker (147, 148), Cyclone Boomerang (163), Holy Talisman (427),
    #             Panacea (449), Yggdrasil Dew (450), Sage's Elixir (452), Cutterang (159)
    (8302, 0): [147, 148, 163, 427, 449, 450, 452, 159],
    # 8703.1 (6): Keep Empress Whip (76), Emperor Axe (136), Catoptric Armour (231), Celestria Robe (279);
    #             replace 230/205 (moved to T12/T6) with Astral Plume (461) & Brighten Rock / Starlight (465)
    (8703, 1): [76, 136, 461, 231, 279, 465],

    # === T14: Postgame (replace 125 Critical Fan moved to T13 with 462 Celestial Skein ex-1805.1!) ===
    (16000, 1): [47, 61, 62, 77, 105, 462, 149, 167],
}


def verify_overrides(orig_shelves, recipes, item_shop_tier):
    """Assert 100% bijectivity, slot-count preservation, and zero late T5..T14 recipes."""
    assert set(SHELF_OVERRIDES).issubset(orig_shelves), sorted(set(SHELF_OVERRIDES) - set(orig_shelves))
    new_shelves = {}
    for key, old_rids in orig_shelves.items():
        new_rids = SHELF_OVERRIDES.get(key, old_rids)
        assert len(new_rids) == len(old_rids), (key, len(new_rids), len(old_rids))
        assert len(set(new_rids)) == len(new_rids), (key, new_rids)
        new_shelves[key] = list(new_rids)

    old_bag = Counter(r for rids in orig_shelves.values() for r in rids)
    new_bag = Counter(r for rids in new_shelves.values() for r in rids)
    assert new_bag == old_bag, (
        "Non-bijective!",
        "missing:", old_bag - new_bag,
        "extra:", new_bag - old_bag,
    )

    late_t5 = []
    for (m, s), rids in new_shelves.items():
        if m in (50306, 50406):
            continue
        st = SHELF_TIER[m]
        for rid in rids:
            oid = recipes[rid]
            sht = item_shop_tier.get(oid, 99)
            if sht >= 5 and st >= sht:
                late_t5.append((rid, oid, sht, st, m, s))
            if sht <= 4:
                assert st == 4, f"Early T1..T4 item rid={rid} oid={oid} at T{st} ({m}.{s})!"
    assert not late_t5, f"Remaining late T5..T14 recipes: {late_t5}"
    return new_shelves
