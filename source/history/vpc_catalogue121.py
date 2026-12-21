# Historical Water’s Edition patch source. See README.md in this directory.
"""Complete 512-item (100% official DQVC) stat-calibrated 12-level cumulative catalogue for Water Mod v121.

Every single one of the 512 official DQVC listings is preserved (zero items dropped!),
and mapped onto the 12 Reputation Levels (matching v118's exact badge & gauge thresholds)
according to REAL ROM equipment stats (ATK, DEF, Deftness, Agility, Magical Might,
Magical Mending, Evasion, Block, MP Absorb from data/prm/itemdt_{w,s,h,b,a,u,l,d}.gp2)
AND vanilla town shop progression (data/bin/menu/shopdata1.bin):

  Lv.1  (   0+ pts) -> T1-T3  Angel Falls / Stornway / Zere
  Lv.2  ( 105+ pts) -> T4-T5  Coffinwell / Alltrades Abbey
  Lv.3  ( 195+ pts) -> T6-T7  Porth Llaffan / Slurry Quay / Dourbridge
  Lv.4  ( 285+ pts) -> T8-T9  Bloomingdale / Gleeba (first DQVC weapons unlock!)
  Lv.5  ( 375+ pts) -> T10-11 Batsureg / Swinedimples Academy
  Lv.6  ( 450+ pts) -> T12    Wormwood Creek / Gittingham
  Lv.7  ( 500+ pts) -> T13    Upover / Ultimate Key / Story Finale (+ Q155 Cake)
  Lv.8  ( 750+ pts) -> Postgame 1 (Early Grottos, Falcon Blade, Sage's Staff, Legacy Wave 1)
  Lv.9  (1000+ pts) -> Postgame 2 (Mid Grottos, Goddess Ring, Ruinous Shield, Legacy Wave 2)
  Lv.10 (1500+ pts) -> Postgame 3 (Advanced Grottos, Rusty/Erdrick bases, Orichalcum, Legacy Wave 3)
  Lv.11 (2000+ pts) -> Postgame 4 (High Grottos, Metal Slime set, Meteorite Bracer, Chronocrystal, -10% VIP)
  Lv.12 (3000+ pts) -> Postgame MAX (Ultimate 5-star gear, 6 Legendary Orbs, -10% VIP)

Strict balance contract enforced at build time:
  - At every story Reputation Level (Lv.1..Lv.7), no VPC weapon or armour exceeds the
    corresponding vanilla town shop ATK/DEF envelope.
  - All 512 official DQVC items are present, unique, localized FR+EN, and satisfy
    (price * 9) // 10 > sell_price (zero buy/sell gold exploits even with -10% VIP).
"""
import re
import struct
from collections import defaultdict
from pathlib import Path

from build_loot_rates import ROOT
from build_v115 import parse_cfgbin
from extract_skill_text import archive
from party6_solo import listings
import recipes_v117

GOALS = [105, 195, 285, 375, 450, 500, 750, 1000, 1500, 2000, 3000]
VIP_DISCOUNT_REP = 2000
Q155_CAKE_ID = 22031
Q155_CAKE_PRICE = 4800

CAT_ITEM = 1
CAT_WEAPON = 2
CAT_ARMOUR = 3
CAT_ACC = 4

ARMOUR_SUB_ORDER = {
    "SHIELD": 0,
    "HEAD": 1,
    "TORSO": 2,
    "ARM": 3,
    "LEGS": 4,
    "FEET": 5,
}

# Story town shop tier (T1..T14) -> natural Reputation Level (Lv.1..Lv.8)
SHOP_TO_REP = {
    1: 1, 2: 1, 3: 1,       # T1-T3: Angel Falls, Stornway, Zere
    4: 2, 5: 2,             # T4-T5: Coffinwell, Alltrades Abbey
    6: 3, 7: 3,             # T6-T7: Porth Llaffan, Dourbridge
    8: 4, 9: 4,             # T8-T9: Bloomingdale, Gleeba
    10: 5, 11: 5,           # T10-T11: Batsureg, Swinedimples
    12: 6,                  # T12: Wormwood Creek
    13: 7,                  # T13: Upover / Ultimate Key
    14: 8,                  # T14: Postgame
}

# Exact vanilla town shop max ATK/DEF envelopes for story Reputation Levels Lv.1..Lv.7
# (excludes Dourbridge Ultimate-Key secret shop #35, which belongs to T13 / Lv.7)
STORY_STAT_CAPS = {
    1: dict(WEAPON=19, SHIELD=6,  HEAD=4,  TORSO=11, ARM=2,  LEGS=5,  FEET=2,  ACCESSORY=2),
    2: dict(WEAPON=29, SHIELD=10, HEAD=11, TORSO=18, ARM=5,  LEGS=9,  FEET=7,  ACCESSORY=2),
    3: dict(WEAPON=43, SHIELD=10, HEAD=13, TORSO=35, ARM=7,  LEGS=12, FEET=9,  ACCESSORY=4),
    4: dict(WEAPON=61, SHIELD=17, HEAD=19, TORSO=37, ARM=9,  LEGS=16, FEET=13, ACCESSORY=6),
    5: dict(WEAPON=70, SHIELD=18, HEAD=21, TORSO=40, ARM=11, LEGS=17, FEET=13, ACCESSORY=6),
    6: dict(WEAPON=82, SHIELD=24, HEAD=22, TORSO=44, ARM=16, LEGS=17, FEET=14, ACCESSORY=10),
    7: dict(WEAPON=99, SHIELD=31, HEAD=25, TORSO=52, ARM=16, LEGS=18, FEET=18, ACCESSORY=10),
}

# Explicit progression placement for all 94 consumables/alchemy materials,
# all 35 accessories (whose real power is status immunity, ATK/AGI/MAG, HP/MP regen),
# and special-effect equipment (multi-hit weapons, walk MP regen, cursed/Erdrick alchemy bases).
ITEM_TIER_OVERRIDE = {
    # === 94 CONSUMABLES & ALCHEMY MATERIALS ===
    # Lv.1 (T1-T3: Angel Falls / Stornway / Zere basic alchemy & herbs)
    22079: 1, 22078: 1, 22088: 1, 22087: 1, 22083: 1, 22089: 1, 22070: 1,
    22119: 1, 22118: 1, 22117: 1, 22143: 1, 22122: 1, 22092: 1, 22010: 1,
    22115: 1, 22104: 1,
    # Lv.2 (T4-T5: Coffinwell / Alltrades Abbey mats & Magic water)
    22086: 2, 22085: 2, 22102: 2, 22091: 2, 22009: 2, 22071: 2, 22101: 2,
    22141: 2, 22015: 2, 22090: 2, 22120: 2, 22121: 2, 22094: 2,
    # Lv.3 (T6-T7: Porth Llaffan / Dourbridge mid medicines & snacks)
    22001: 3, 22005: 3, 22024: 3, 22023: 3, 22008: 3, 22113: 3, 22103: 3,
    22025: 3, 22027: 3, 22029: 3,
    # Lv.4 (T8-T9: Bloomingdale / Gleeba elemental mats & superior meds)
    22003: 4, 22006: 4, 22002: 4, 22022: 4, 22021: 4, 22112: 4, 22020: 4,
    22106: 4, 22096: 4, 22093: 4, 22098: 4, 22095: 4, 22097: 4,
    # Lv.5 (T10-T11: Batsureg / Swinedimples catalysts & mini medal)
    22011: 5, 22084: 5, 22099: 5, 22100: 5, 22077: 5, 22081: 5, 22116: 5,
    22039: 5,
    # Lv.6 (T12: Wormwood Creek high catalysts & Sage's elixir)
    22012: 6, 22016: 6, 22072: 6, 22124: 6, 22123: 6, 22032: 6, 22026: 6,
    # Lv.7 (T13: Upover / Story Finale + Q155 Christmas Cake)
    22110: 7, 22142: 7, 22108: 7, 22074: 7, 22013: 7, 22028: 7, 22030: 7,
    22073: 7, 22031: 7,
    # Lv.8 (Postgame 1: Elfin elixir, Yggdrasil dew, Reset stone, Sunstone)
    22017: 8, 22014: 8, 22107: 8, 22114: 8,
    # Lv.9 (Postgame 2: Seed of skill, Saint's ashes, Gold bar)
    22053: 9, 22080: 9, 22075: 9,
    # Lv.10 (Postgame 3: Ethereal stone, Dreamcloth, Sainted soma, Orichalcum)
    22082: 10, 22144: 10, 22109: 10, 22076: 10,
    # Lv.11 (Postgame 4 + VIP: Chronocrystal)
    22258: 11,
    # Lv.12 (Postgame MAX + VIP: 6 Legendary Orbs)
    22259: 12, 22260: 12, 22261: 12, 22262: 12, 22263: 12, 22264: 12,

    # === SPECIAL-EFFECT / MECHANICAL OVERRIDE EQUIPMENT ===
    20015: 8,   # falcon blade (double-hit T14 postgame!)
    20024: 10,  # rusty sword (Erdrick alchemy base)
    21009: 10,  # rusty shield (Erdrick alchemy base)
    21393: 9,   # ruinous shield (cursed endgame alchemy base)
    20400: 9,   # hieroglyph staff (postgame 25k wand)
    20410: 6,   # rune staff (T12, casts Buff)
    20310: 6,   # dragontail whip (T12)
    20712: 8,   # flametang boomerang (T14 AoE)
    20401: 8,   # sage's staff (T14 Midheal)
    12420: 5,   # unhappy hat (cursed)
    12421: 7,   # happy hat (walk MP regen -> Story Finale!)
    13608: 7,   # dangerous bikini top (T13 vanity/alchemy base)
    13612: 8,   # dangerous bustier (postgame alchemy base)
    16303: 7,   # dangerous midriff wrap (T13 vanity/alchemy base)
    16304: 8,   # hot bikini bottoms (postgame alchemy base)
    17187: 7,   # safest shoes (DEF 15 + 3% evasion -> matches T13!)
    13312: 12,  # angel's robe (36k prestige endgame robe)

    # === ALL 35 ACCESSORIES (CALIBRATED BY DEF/ATK/AGI/MAG + PASSIVES) ===
    # Lv.1 (T1-T3: max DEF 2)
    18007: 1,   # gold ring (T2, DEF 2)
    # Lv.2 (T4-T5: max DEF 2 + modest utility)
    18016: 2,   # gold rosary (DEF 2, MagH +7)
    18031: 2,   # terrible tattoo (Agi +8)
    18018: 2,   # sorcerer's stone (Mag +2/+2)
    18000: 2,   # strength ring (ATK +4)
    # Lv.3 (T6-T7: max DEF 4 + mid-early stat rings)
    18005: 3,   # slime earrings (T6, DEF 4)
    18010: 3,   # pink pearl (T7, DEF 3)
    18019: 3,   # brainy bracer (Mag +8/+8)
    18002: 3,   # raging ruby (ATK +9)
    18013: 3,   # agility ring (Agi +20)
    # Lv.4 (T8-T9: DEF 5-6 + status resistance rings)
    18006: 4,   # dragon scale (DEF 5)
    18039: 4,   # lucky pendant (DEF 5 + evasion)
    18023: 4,   # prayer ring (DEF 3 + MP restore)
    18027: 4,   # full moon ring (DEF 5, paralysis resist)
    18028: 4,   # rousing ring (DEF 5, sleep resist)
    18026: 4,   # contra band (DEF 5, poison resist)
    18025: 4,   # sober ring (DEF 5, confusion resist)
    18029: 4,   # ring of clarity (DEF 5, dazzle resist)
    18032: 4,   # skull ring (DEF 6, cursed)
    18024: 4,   # holy talisman (DEF 6, Whack resist)
    # Lv.5 (T10-T11: strong stat rings + HP regen)
    18003: 5,   # mighty armlet (ATK +12)
    18017: 5,   # rosary (MagH +15)
    18015: 5,   # sorcerer's ring (MagM +15)
    18020: 5,   # life bracer (DEF 4 + HP regen)
    18038: 5,   # reckless necklace (DEF 6, cursed)
    # Lv.6 (T12: DEF 10 Ruby of protection + high utility)
    18008: 6,   # ruby of protection (DEF 10)
    18033: 6,   # elfin charm (DEF 5, strong status resist)
    18034: 6,   # life ring (DEF 6 + walk HP regen)
    # Lv.7 (T13: Monarchic mark)
    18022: 7,   # monarchic mark (DEF 5, Mag +10/+10, Coup de Grace!)
    # Lv.8 (Postgame 1)
    18040: 8,   # Venus' tear (elemental resist)
    18021: 8,   # spirit bracer (DEF 4 + MP regen)
    # Lv.9 (Postgame 2)
    18035: 9,   # Goddess ring (MagH +15 + walk MP regen + resist)
    # Lv.10 (Postgame 3)
    18030: 10,  # catholicon ring (all-status resist)
    # Lv.11 (Postgame 4 - VIP)
    18014: 11,  # meteorite bracer (+100 Agility!)
    # Lv.12 (Postgame MAX - VIP)
    18055: 12,  # wedding ring (50,000 G prestige)
}


def _round_nice(val: int) -> int:
    if val <= 20:
        return val
    if val <= 100:
        return ((val + 4) // 5) * 5
    if val <= 1000:
        return ((val + 9) // 10) * 10
    if val <= 10000:
        return ((val + 49) // 50) * 50
    return ((val + 99) // 100) * 100


def _safe_price(official_price: int, sell_price: int) -> int:
    if (official_price * 9) // 10 > sell_price:
        return official_price
    min_safe = ((sell_price + 1) * 10 + 8) // 9 + 1
    p = _round_nice(max(official_price, min_safe))
    while (p * 9) // 10 <= sell_price:
        p += 10
    return p


def _bucket(val: int, limits: list[int]) -> int:
    for lv, hi in enumerate(limits, 1):
        if val <= hi:
            return lv
    return len(limits) + 1


def load_equip_stats(rom) -> dict[int, dict]:
    """Decode exact ARM9 equipment stat records from data/prm/itemdt_{w,s,h,b,a,u,l,d}.gp2."""
    eq = {}
    for tag, slot in (
        ("w", "WEAPON"),
        ("s", "SHIELD"),
        ("h", "HEAD"),
        ("b", "TORSO"),
        ("a", "ARM"),
        ("u", "LEGS"),
        ("l", "FEET"),
        ("d", "ACCESSORY"),
    ):
        _, mems = archive(rom.getFileByName(f"data/prm/itemdt_{tag}.gp2"))
        b = dict(mems)[f"itemdt_{tag}_en.nat"]
        n = struct.unpack_from("<H", b, 0)[0]
        rec1_base = 0x0C
        rec2_base = rec1_base + n * 32
        for i in range(n):
            r1 = b[rec1_base + i * 32 : rec1_base + (i + 1) * 32]
            r2_idx = struct.unpack_from("<I", r1, 0)[0]
            iid = struct.unpack_from("<H", r1, 0x18)[0]
            sell = struct.unpack_from("<H", r1, 0x1A)[0]
            if r2_idx == 0xFFFFFFFF or r2_idx >= n:
                continue
            r2 = b[rec2_base + r2_idx * 32 : rec2_base + (r2_idx + 1) * 32]
            w2, w3, w4, w5, _ = struct.unpack_from("<5I", r2, 8)
            eq[iid] = dict(
                slot=slot,
                atk=w2 & 0x3FF,
                dfn=(w2 >> 10) & 0x3FF,
                mp_abs=(w2 >> 20) & 0x3FF,
                block=w3 & 0x3FF,
                evas=(w3 >> 10) & 0x3FF,
                deft=w4 & 0x3FF,
                agi=(w4 >> 10) & 0x3FF,
                mag_m=(w4 >> 20) & 0x3FF,
                mag_h=w5 & 0x3FF,
                charm=(w5 >> 10) & 0x3FF,
                sell=sell,
            )
    return eq


def load_shop_tiers(rom) -> dict[int, int]:
    """Parse data/bin/menu/shopdata1.bin -> {item_id: earliest_story_shop_tier (1..14)}."""
    sd = rom.getFileByName("data/bin/menu/shopdata1.bin")
    item_shop_tier = {}
    for k, _, v in parse_cfgbin(sd):
        if k == 103:
            sid = v[0]
            # Dourbridge secret shop #35 requires Ultimate Key -> T13!
            t = 13 if sid == 35 else recipes_v117.SHOP_TIER[sid]
            for x in v[2:]:
                if x > 0:
                    item_shop_tier[x] = min(item_shop_tier.get(x, 99), t)
    return item_shop_tier


def _assign_tier(iid: int, en: str, raw_price: int, eq_stat: dict | None, shop_tier: int) -> int:
    if iid in ITEM_TIER_OVERRIDE:
        return ITEM_TIER_OVERRIDE[iid]
    assert eq_stat is not None, f"Missing stat or explicit override for item {iid} ({en})"

    sl = eq_stat["slot"]
    en_l = en.lower()

    # Iconic postgame / collector sets
    if "rusty " in en_l:
        return 10
    if "metal slime " in en_l:
        return 11
    if "elevating" in en_l:
        return 11
    if any(
        k in en_l
        for k in (
            "wedding ",
            "victorious armour",
            "hallowed helm",
            "brain drainer",
            "vesta gauntlets",
            "hero<1>s boots",
            "impregnable leggings",
        )
    ):
        return 12

    # Stat-bucketed tier matched strictly to vanilla town shop envelopes (Lv.1..Lv.7) + 5 Postgame tiers (Lv.8..Lv.12)
    if sl == "WEAPON":
        lv = _bucket(eq_stat["atk"], [19, 29, 43, 61, 70, 82, 99, 112, 122, 133, 142])
        if raw_price >= 35000:
            lv = max(lv, 9)
        if raw_price >= 40000 and eq_stat["atk"] >= 135:
            lv = max(lv, 11)
        if eq_stat["atk"] >= 143:
            lv = 12
    elif sl == "SHIELD":
        lv = _bucket(eq_stat["dfn"], [6, 10, 10, 17, 18, 24, 31, 31, 32, 32, 33])
    elif sl == "HEAD":
        lv = max(
            _bucket(eq_stat["dfn"], [4, 11, 13, 19, 21, 22, 25, 27, 30, 32, 34]),
            _bucket(max(eq_stat["mag_m"], eq_stat["mag_h"]), [4, 8, 12, 18, 20, 24, 30, 35, 40, 45, 55]),
            _bucket(eq_stat["agi"], [0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 99]),
        )
    elif sl == "TORSO":
        lv = max(
            _bucket(eq_stat["dfn"], [10, 18, 26, 37, 40, 44, 52, 55, 58, 61, 65]),
            _bucket(max(eq_stat["mag_m"], eq_stat["mag_h"]), [4, 8, 12, 18, 20, 24, 30, 35, 40, 45, 55]),
        )
    elif sl == "ARM":
        lv = max(
            _bucket(eq_stat["dfn"], [2, 5, 7, 9, 11, 16, 16, 18, 19, 20, 22]),
            _bucket(eq_stat["deft"], [12, 20, 40, 58, 60, 62, 76, 85, 95, 105, 120]),
            _bucket(max(eq_stat["mag_m"], eq_stat["mag_h"]), [4, 8, 12, 18, 20, 24, 30, 35, 40, 45, 55]),
        )
    elif sl == "LEGS":
        lv = max(
            _bucket(eq_stat["dfn"], [5, 9, 12, 16, 17, 17, 18, 20, 20, 21, 22]),
            _bucket(max(eq_stat["mag_m"], eq_stat["mag_h"]), [4, 8, 12, 18, 20, 24, 30, 35, 40, 45, 55]),
        )
    elif sl == "FEET":
        lv = max(
            _bucket(eq_stat["dfn"], [2, 7, 9, 13, 13, 14, 18, 19, 20, 21, 22]),
            _bucket(eq_stat["evas"], [10, 15, 20, 20, 25, 30, 40, 40, 45, 50, 60]),
            _bucket(max(eq_stat["mag_m"], eq_stat["mag_h"]), [4, 8, 12, 18, 20, 24, 30, 35, 40, 45, 55]),
        )
    else:
        raise ValueError(f"Unhandled slot {sl} for {iid}")

    # Vanilla town shop floor (keeps shop gear aligned with when its town unlocks;
    # vanity-only bunny ears/suit & cat ears use their actual modest stats).
    if shop_tier > 0 and iid not in (12800, 12801, 13606):
        lv = max(lv, SHOP_TO_REP[shop_tier])

    # Legacy DQ I-VIII Hero cosplay collector pieces (10k..30k official DQVC prices)
    if sl != "WEAPON":
        if raw_price >= 30000:
            lv = max(lv, 11)
        elif raw_price >= 25000:
            lv = max(lv, 10)
        elif raw_price >= 20000:
            lv = max(lv, 9)
        elif raw_price >= 15000:
            lv = max(lv, 8)
        elif raw_price == 10000:
            lv = max(lv, 7)

    return min(12, max(1, lv))


def _load_item_meta() -> dict:
    data_js = (ROOT / "references/editor/src/game/data.js").read_text(encoding="utf-8")
    meta = {}
    for line in data_js.splitlines():
        if "ITEM_TYPE_" not in line:
            continue
        mid = re.search(r"id:\s*(\d+)", line)
        mt = re.search(r"item_type:\s*ITEM_TYPE_(\w+)", line)
        mw = re.search(r"weapon_type:\s*WEAPON_TYPE_(\w+)", line)
        if mid and mt:
            meta[int(mid.group(1))] = (mt.group(1), mw.group(1) if mw else "")
    return meta


def build_catalogue(rom) -> list[dict]:
    """Build and strictly audit the complete 512-item stat-calibrated catalogue from ROM."""
    names = recipes_v117.load_itemnames(rom.getFileByName("data/prm/itemname.gp2"))
    _, m = archive(rom.getFileByName("data/prm/itemdt.gp2"))
    b = dict(m)["itemdt_en.nat"]
    n = struct.unpack_from("<I", b, 0)[0] & 0xFFF
    sell_map = {}
    for i in range(n):
        iid, sell = struct.unpack_from("<HH", b, 4 + i * 32)
        if iid in names["en"]:
            sell_map[iid] = sell

    eq_stats = load_equip_stats(rom)
    shop_tiers = load_shop_tiers(rom)
    meta = _load_item_meta()
    _, dqvc_raw = listings()
    dqvc512 = dqvc_raw[:512]
    assert len(dqvc512) == 512 and len({g["id"] for g in dqvc512}) == 512

    rows = []
    for g in dqvc512:
        iid = g["id"]
        assert iid in names["fr"] and iid in names["en"] and iid in sell_map
        itype, wtype = meta[iid]
        if itype == "COMMON":
            cat = CAT_ITEM
            sub_ord = 0
            qty = 9
        elif itype == "WEAPON":
            cat = CAT_WEAPON
            sub_ord = 0
            qty = 6
        elif itype == "ACCESSORY":
            cat = CAT_ACC
            sub_ord = 0
            qty = 6
        else:
            cat = CAT_ARMOUR
            sub_ord = ARMOUR_SUB_ORDER[itype]
            qty = 6

        raw_price = g["price"]
        sell = sell_map[iid]
        eq = eq_stats.get(iid)
        st = shop_tiers.get(iid, 0)
        tier = _assign_tier(iid, names["en"][iid][0], raw_price, eq, st)
        price = _safe_price(raw_price, sell)
        vip = (price * 9) // 10
        assert 1 <= tier <= 12
        assert 1 <= qty <= 99
        assert vip > sell, f"Exploit on {iid}: vip={vip} <= sell={sell}"

        # Power sort metric within each tier & slot (weakest -> strongest!)
        if eq is None:
            power = price
        elif eq["slot"] == "WEAPON":
            power = eq["atk"]
        else:
            power = eq["dfn"] * 100 + max(eq["deft"], eq["agi"], eq["evas"], eq["mag_m"], eq["mag_h"], eq["atk"])

        rows.append(
            dict(
                id=iid,
                tier=tier,
                cat=cat,
                itype=itype,
                wtype=wtype,
                sub_ord=sub_ord,
                qty=qty,
                raw_price=raw_price,
                price=price,
                vip_price=vip,
                sell=sell,
                shop_tier=st,
                atk=eq["atk"] if eq else 0,
                dfn=eq["dfn"] if eq else 0,
                deft=eq["deft"] if eq else 0,
                agi=eq["agi"] if eq else 0,
                evas=eq["evas"] if eq else 0,
                mag=max(eq["mag_m"], eq["mag_h"]) if eq else 0,
                power=power,
                fr=names["fr"][iid][0],
                en=names["en"][iid][0],
            )
        )

    # Strict balance audit: for EVERY story Reputation Level Lv.1..Lv.7, verify NO equipment
    # exceeds the vanilla town shop ATK/DEF cap of that story segment!
    for lv in range(1, 8):
        caps = STORY_STAT_CAPS[lv]
        for r in rows:
            if r["tier"] <= lv and r["cat"] != CAT_ITEM:
                sl = r["itype"]
                val = r["atk"] if sl == "WEAPON" else r["dfn"]
                assert val <= caps[sl], (
                    f"Balance violation at Lv.{lv}: {r['en']} ({sl}) stat={val} > town cap {caps[sl]}!"
                )

    # Natural progression order: Tier asc -> Category -> Armour slot -> Power asc -> Price asc -> ID
    rows.sort(key=lambda r: (r["tier"], r["cat"], r["sub_ord"], r["power"], r["price"], r["id"]))
    assert len(rows) == 512 and len({r["id"] for r in rows}) == 512
    assert any(r["id"] == Q155_CAKE_ID for r in rows)
    return rows


def summarize(rows: list[dict]) -> dict:
    per_tier = {}
    cum = 0
    vcum = defaultdict(int)
    for lv in range(1, 13):
        t_rows = [r for r in rows if r["tier"] == lv]
        cum += len(t_rows)
        for r in t_rows:
            if r["cat"] != CAT_ITEM:
                val = r["atk"] if r["itype"] == "WEAPON" else r["dfn"]
                vcum[r["itype"]] = max(vcum[r["itype"]], val)
        by_cat = {
            "item": sum(1 for r in t_rows if r["cat"] == CAT_ITEM),
            "weapon": sum(1 for r in t_rows if r["cat"] == CAT_WEAPON),
            "armour": sum(1 for r in t_rows if r["cat"] == CAT_ARMOUR),
            "acc": sum(1 for r in t_rows if r["cat"] == CAT_ACC),
        }
        per_tier[lv] = dict(
            added=len(t_rows),
            cumulative=cum,
            pages=(cum + 5) // 6,
            by_cat=by_cat,
            max_stats=dict(vcum),
        )
    return dict(total=len(rows), per_tier=per_tier)


def write_header(path: Path, rows: list[dict]) -> None:
    lines = [
        "/* Auto-generated by vpc_catalogue121.py - do not edit by hand. */",
        "#ifndef VPC_TABLES121_H",
        "#define VPC_TABLES121_H",
        "",
        "typedef struct { u16 item; u8 tier; u8 cat_qty; u32 price; } VpcGood121;",
        "/* cat_qty layout: high 4 bits = category (1..4), low 4 bits = stock qty (1..15) */",
        "",
        f"#define VPC121_TOTAL_ITEMS {len(rows)}u",
        "#define VPC121_MAX_TIER 12u",
        "#define VPC121_NUM_CATS 5u",
        f"#define VPC121_VIP_REP {VIP_DISCOUNT_REP}u",
        f"#define VPC121_Q155_CAKE_ID {Q155_CAKE_ID}u",
        f"#define VPC121_Q155_CAKE_PRICE {Q155_CAKE_PRICE}u",
        "",
        "static const u16 vpc121_goals[11] = {"
        + ", ".join(str(g) for g in GOALS)
        + "};",
        "",
        f"static const VpcGood121 vpc121_goods[{len(rows)}] = {{",
    ]
    for idx, r in enumerate(rows):
        cat_qty = ((r["cat"] & 0xF) << 4) | (r["qty"] & 0xF)
        comma = "," if idx + 1 < len(rows) else ""
        lines.append(f"    {{{r['id']}u, {r['tier']}u, 0x{cat_qty:02x}u, {r['price']}u}}{comma}")
    lines.extend(["};", "", "#endif", ""])
    path.write_text("\n".join(lines), encoding="ascii")
