# Historical Water’s Edition patch source. See README.md in this directory.
"""v117 bookshelf recipe redistribution across the 50 story bookshelves.

Fixes v115's Coffinwell Red Door (`1302`, Ultimate Key = T13) misclassification so:
  - ZERO early recipes sit behind locked doors (`1302.0` holds T13 endgame upgrades).
  - Every recipe whose output is sold in a T1..T4 shop sits on an UNLOCKED
    Coffinwell (`T4`) shelf (`1312.4`, `1303.0`, `1311.0`, `1310.2`).
  - Every recipe whose output is sold in a T5..T14 shop unlocks strictly BEFORE
    that town's shop (`new_shelf_tier < item_shop_tier`).
  - Strictly bijective and slot-count preserving across all 50 story shelves
    (`htana{C,D,H,M,S,X}.gp2`), starting cleanly from the vanilla ROM layout.
  - Provides official vanilla FR & EN item names (from `data/prm/itemname.gp2`)
    so `build_v117.py` updates both FR and EN bookshelf `v[5]` texts in lockstep
    with the actual recipes each modified shelf teaches.
"""
from collections import Counter
import struct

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
# 1302 (M03M02 Coffinwell Red Door) requires Ultimate Key -> T13!
SHELF_TIER = {
    1303: 4, 1305: 4, 1310: 4, 1311: 4, 1312: 4,            # T4: Coffinwell (all UNLOCKED!)
    50306: 4, 50406: 4,                                     # T4+: Stornway Inn Lv3/4 (untouched)
    4202: 5,                                                # T5: Alltrades Abbey
    1505: 6, 1701: 6,                                       # T6: Porth Llaffan / Slurry Quay
    1803: 7, 1805: 7,                                       # T7: Dourbridge (1805 secret shop unlocked)
    1902: 8, 1907: 8,                                       # T8: Bloomingdale
    203: 9, 209: 9, 7804: 9,                                # T9: Gleeba / Plumbed Depths
    5902: 10, 6001: 10,                                     # T10: Ship Cabin (unlocked) / Lonely Plains
    2103: 11, 2105: 11,                                     # T11: Swinedimples Academy
    2203: 12, 2204: 12, 2205: 12, 407: 12, 408: 12,         # T12: Wormwood / Gittingham
    1302: 13, 2301: 13, 2308: 13, 5704: 13, 8302: 13, 8703: 13,  # T13: Ultimate Key / Upover / Gittish / Realm
    16000: 14, 16500: 14, 16600: 14, 16900: 14,             # T14: Postgame grottos/houses
}

# Exact slot-preserving bijective overrides relative to the VANILLA 50 story shelves:
# (map_id, shelf_id) -> new ordered list of recipe IDs (same length as vanilla).
SHELF_OVERRIDES = {
    # === T4: Coffinwell (ALL UNLOCKED — houses all T4 + T6 early craftables!) ===
    # 1303.0 (5): Keep Fur Poncho/Hood & Leather gear; move Fur Vest (248, T10) to T8, add Pointy Hat (337, T6)
    (1303, 0): [240, 337, 336, 374, 285],
    # 1310.2 (6): Keep early cloaks/robes/bottoms; move Majestic Mantle (243) to T9, add Feathered Cap (333, T6)
    (1310, 2): [241, 242, 333, 265, 339, 293],
    # 1311.0 (5): Keep Tracksuit/Tussler gear; move Finessence (469) to T9, add Boomer Briefs (287, T6)
    (1311, 0): [239, 244, 286, 294, 287],
    # 1312.4 (5): Phlegming's Lab: keep Lunaria (446) + Magic Water (451, T1);
    #             replace late catalysts (454/458/470) with Staff of Sentencing (52, T4), Shell Shield (188, T4), Tortoise Shell (220, T6)
    (1312, 4): [446, 451, 52, 188, 220],

    # === T6: Porth Llaffan (All 6 T7 shop-beaters: 22, 349, 205, 98, 113, 346!) ===
    # 1505.1 (6): Keep Pioneer/Mercury/Feather bandanas; replace late 334/338/343 with Holy Lance (22), Canny Cap (349), Silver Shield (205)
    (1505, 1): [331, 332, 340, 22, 349, 205],
    # 1505.2 (5): Keep Tortoiseshell Fan (115) & Armour (221); add Sacred Claws (98, T7), Foehn Fan (113, T7), Thief's Turban (346, T7)
    (1505, 2): [115, 221, 98, 113, 346],

    # === T7: Dourbridge (All 5 T8 shop-beaters: Platinum Set 6/198, Watermaul 57, Pillar 84, Falcon Earring 45!) ===
    # 1803.1 (6): Keep Hunter/Ear/Tricky/Musketeer hats; replace 337/346 with Watermaul Wand (57, T8) & Falcon Earring (45, T8)
    (1803, 1): [57, 341, 342, 345, 45, 350],
    # 1805.1 (6): Complete Platinum Set (6, 187, 198, 311, 223) + Pillar of Strength (84, T8)!
    #             (ex-1805.1 endgame items 449/450/452/461/465/462 move cleanly to T13/T14)
    (1805, 1): [6, 187, 198, 311, 223, 84],

    # === T8: Bloomingdale (All 3 T9 shop-beaters: Sandstorm 26, Crucerang 158, Lightning Staff 54 + Fur Vest 248!) ===
    # 1902.0 (5): Sandstorm Spear (26, T9), Reinforced/Edged/Crucerang (156, 157, 158 T9), Lightning Staff (54, T9)
    (1902, 0): [26, 156, 157, 158, 54],
    # 1907.0 (5): Keep Bird claws/fan/rang (99, 100, 119, 161); replace 333 (moved to T4) with Fur Vest (248, T10 shop!)
    (1907, 0): [99, 100, 119, 161, 248],

    # === T9: Gleeba (Both T10 shop-beaters: Flame Shield 196 & Ice Shield 197 + catalysts & displaced mid-game items!) ===
    # 203.4 (6): Keep Warrior/Spellward/Halberd/Sleepy/Driller (1, 4, 25, 85, 101); replace 26 with Flame Shield (196, T10)
    (203, 4): [1, 4, 25, 196, 85, 101],
    # 203.6 (6): Ice Shield (197, T10), Longbow (172), Hunter/Sharpshooter Bows (173, 174), Hephaestus Flame (458), Aggressence (470)
    (203, 6): [197, 172, 173, 174, 458, 470],

    # === T10: Ship Cabin & Lonely Plains (T11..T12 shop-beaters: Thinking Cap, Magma Staff, Moon Axe, Bull Helm, Pumps, Blowy Bow!) ===
    # 5902.0 (6): Thinking Cap (313, T11), Magma Staff (56, T11), Moon Axe (133, T12), Full Moon Axe (134),
    #             Raging Bull Helm (315, T12), Payback Pumps (388, T12)
    (5902, 0): [313, 56, 133, 134, 315, 388],
    # 6001.0 (6): Blowy Bow (175, T12), Gust/Tempest Bows (176, 177), Trident/Tsunami/Super Slip (23, 24, 58)
    (6001, 0): [175, 176, 177, 23, 24, 58],

    # === T11: Swinedimples Academy (Complete Dragon Set BEFORE T12 Wormwood + displaced mid-game items!) ===
    # 2103.3 (9): Keep Rune/Futhark/Scholar/Magic/Wisdom/Bracer; replace 313/349 with Gold Tiara (338) & Gold Circlet (343)
    (2103, 3): [59, 60, 338, 314, 343, 268, 269, 270, 422],
    # 2103.4 (9): Complete 9-piece Dragon Set (ex-2308.0, now 1 town BEFORE Wormwood T12 Dragon shops!)
    (2103, 4): [7, 72, 90, 199, 226, 245, 280, 253, 301],
    # 2103.10 (9): Keep Ice/Wind/Flowing gear (42,43,87,88,89,138,139,271); replace 197 (moved to T9) with Mythril Coif (312)
    (2103, 10): [42, 43, 87, 88, 89, 312, 138, 139, 271],

    # === T12: Wormwood Creek & Gittingham (All 7 T13 shop-beaters: 10, 27, 102, 318, 146, 162, 230 + Bunny Ears 334!) ===
    # 407.0 (6): Keep Demon/Cobra/Executioner (29,73,74,104,137); replace 45 (moved to T7) with Mirror Armour (230, T13 shop!)
    (407, 0): [29, 230, 73, 74, 104, 137],
    # 2203.0 (6): Fire Blade (10, T13), Lightning Lance (27, T13), Fire Claws (102, T13),
    #             Terra Tamper (146, T13), Gusterang (162, T13), Mythril Helm (318, T13)
    (2203, 0): [10, 27, 102, 146, 162, 318],
    # 2205.0 (6): Keep Soul Breaker (44), King Axe (135, T13), Razor Wing (160), Tempest Shield (200, T13);
    #             replace 315/388 (moved to T10) with Bunny Ears (334, T13) & Lunar Fan (123)
    (2205, 0): [44, 135, 160, 200, 334, 123],

    # === T13: Ultimate Key (`1302.0`), Upover, Mt Ulbaruun, Gittish, Realm (Endgame upgrades + T14 shop-beaters!) ===
    # 1302.0 (12, Coffinwell Red Door = Ultimate Key T13!):
    #   Endgame Fire/Lightning upgrades (11, 28, 55, 103, 164 T14, 165) +
    #   Endgame Holy/Dawn/Sun/Solar upgrades (5, 21, 193, 203, 228, 322)
    (1302, 0): [11, 28, 55, 103, 164, 165, 5, 21, 193, 203, 228, 322],
    # 2308.0 (9): Displaced T10..T13 items: Solar Fan (124), Solar Crown (323), Cutterang (159), Holy Talisman (427),
    #             Mystifying Mixture (454), Finessence (469), Majestic Mantle (243), Staff of Divine Wrath (53), Ace of Clubs (144)
    (2308, 0): [124, 323, 159, 427, 454, 469, 243, 53, 144],
    # 5704.1 (9): Keep Ogre/Boss/Minotaur/Spiked/Heavy/Guard gear; replace 318 (moved to T12) with Friendly Fan (125, T14 shop!)
    (5704, 1): [204, 206, 125, 316, 227, 364, 365, 401, 402],
    # 8302.0 (8): Earthsplitter/Groundshaker (147, 148), Cyclone Boomerang (163), Panacea (449), Yggdrasil Dew (450),
    #             Sage's Elixir (452), Gale Fan / Zephyr (114), Boxer Shorts / Super Slip (288)
    (8302, 0): [147, 148, 163, 449, 450, 452, 114, 288],
    # 8703.1 (6): Keep Empress Whip (76), Emperor Axe (136), Catoptric Armour (231), Celestria Robe (279);
    #             replace 230/205 (moved to T12/T6) with Astral Plume (461) & Lucida Shard (465)
    (8703, 1): [76, 136, 461, 231, 279, 465],

    # === T14: Postgame (replace 125 Friendly Fan moved to T13 with 462 Celestial Skein ex-1805.1!) ===
    (16000, 1): [47, 61, 62, 77, 105, 462, 149, 167],
}


def load_itemnames(itemname_gp2_bytes):
    """Parse data/prm/itemname.gp2 -> {'fr': {iid: (name, flags)}, 'en': {iid: (name, flags)}}."""
    from extract_skill_text import archive
    _, members = archive(itemname_gp2_bytes)
    imd = dict(members)
    out = {}
    for lang in ("fr", "en"):
        b = imd[f"itemname_{lang}.nat"]
        h = struct.unpack_from("<I", b, 0)[0]
        n = h & 0xFFF
        pool = b[4 + 16 * n :]
        table = {}
        for i in range(n):
            so, po, fl, iid = struct.unpack_from("<4I", b, 4 + 16 * i)
            end = pool.index(0, so)
            table[iid] = (pool[so:end].decode("ascii"), fl)
        out[lang] = table
    return out


def _fr_de(name, flags):
    """Format official French DQ9 item name using Level-5's native itemname_fr.nat grammar flags."""
    code = flags & 0xFF
    elide = (flags & 0xF000) == 0x1000
    if code in (0x43, 0x44):
        return f"des {name}"
    if code == 0x46 or elide:
        return f"de l<1>{name}"
    if code in (0x41, 0x45):
        return f"de la {name}"
    return f"du {name}"


def _en_art(name, flags):
    """Format official English DQ9 item name using Level-5's native itemname_en.nat grammar flags."""
    code = flags & 0xFF
    if code == 0x41:
        return f"a {name}"
    if code == 0x42:
        return f"an {name}"
    return name


def build_shelf_v5_text(orig_v5, new_rids, recipes, itemnames, lang):
    """Preserve the book's original title & flavor intro pages from orig_v5,
    and replace the recipe-learning pages with the exact new_rids in FR or EN."""
    pages = orig_v5.split("<PAGE>")
    # Keep all intro pages BEFORE the first page that contains <SE_RECIPE>
    intro = []
    for pg in pages:
        if "<SE_RECIPE>" in pg:
            break
        intro.append(pg)
    if not intro:
        intro = pages[:1]

    names = [itemnames[lang][recipes[rid]] for rid in new_rids]
    # Group 3 recipes per page (matching vanilla DQ9 pacing!)
    chunks = [names[i : i + 3] for i in range(0, len(names), 3)]
    rec_pages = []
    for idx, ch in enumerate(chunks):
        if lang == "fr":
            formatted = [_fr_de(nm, fl) for nm, fl in ch]
            if len(formatted) == 1:
                lst = formatted[0]
            elif len(formatted) == 2:
                lst = f"{formatted[0]} et {formatted[1]}"
            else:
                lst = f"{formatted[0]}<,> {formatted[1]} et {formatted[2]}"
            plural = "les recettes" if len(formatted) > 1 else "la recette"
            if idx == 0:
                pg = f"<Cap><LEADER> d<'e>couvre {plural} {lst}.<SE_RECIPE>"
            elif idx == 1:
                pg = f"<IF_MALE>Il<ELSE_NOT_MALE>Elle<ENDIF_MALE> d<'e>couvre <'e>galement {plural} {lst}.<SE_RECIPE>"
            else:
                pg = f"<IF_MALE>Il<ELSE_NOT_MALE>Elle<ENDIF_MALE> trouve aussi {plural} {lst}.<SE_RECIPE>"
        else:
            formatted = [_en_art(nm, fl) for nm, fl in ch]
            if len(formatted) == 1:
                lst = formatted[0]
            elif len(formatted) == 2:
                lst = f"{formatted[0]} and {formatted[1]}"
            else:
                lst = f"{formatted[0]}<,> {formatted[1]} and {formatted[2]}"
            plural = "recipes" if len(formatted) > 1 else "a recipe"
            if idx == 0:
                pg = f"<Cap><LEADER> finds {plural} for {lst}.<SE_RECIPE>"
            elif idx == 1:
                pg = f"<IF_MALE>He<ELSE_NOT_MALE>She<ENDIF_MALE> also finds {plural} for {lst}.<SE_RECIPE>"
            else:
                pg = f"<IF_MALE>He<ELSE_NOT_MALE>She<ENDIF_MALE> discovers {plural} for {lst} too.<SE_RECIPE>"
        rec_pages.append(pg)

    return "<PAGE>".join(intro + rec_pages)


def verify_overrides(orig_shelves, recipes, item_shop_tier):
    """Assert 100% bijectivity, slot-count preservation, zero locked early shelves,
    and zero late T5..T14 recipes."""
    assert SHELF_TIER[1302] == 13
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

    late = []
    for (m, s), rids in new_shelves.items():
        if m in (50306, 50406):
            continue
        st = SHELF_TIER[m]
        for rid in rids:
            oid = recipes[rid]
            sht = item_shop_tier.get(oid, 99)
            if sht >= 5 and st >= sht:
                late.append((rid, oid, sht, st, m, s))
            if sht <= 4:
                assert st == 4 and m != 1302, f"Early T1..T4 item rid={rid} oid={oid} at T{st} ({m}.{s})!"
    assert not late, f"Remaining late T5..T14 recipes: {late}"
    return new_shelves
