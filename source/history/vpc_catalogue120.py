# Historical Water’s Edition patch source. See README.md in this directory.
"""Complete 512-item (100% official DQVC) 12-level cumulative catalogue for Water Mod v120.

Every single one of the 512 official DQVC listings is preserved (zero items dropped!)
and mapped cumulatively onto the 12 Reputation Levels (matching v118's exact badge &
gauge thresholds):
  Lv.1  (   0+ pts) -> Early consumables, basic alchemy mats, starter gear/accessories
  Lv.2  ( 105+ pts) -> + Coffinwell/Alltrades mats, early armor/acc, first 2 weapons (Wand + Fan!)
  Lv.3  ( 195+ pts) -> + Mid-early elemental mats, weapons, shields/armour/acc
  ...
  Lv.11 (2000+ pts) -> + Ultimate weapons, Chronocrystal, Metal Slime / Legacy wave + -10% VIP discount
  Lv.12 (3000+ pts) -> All 512/512 items including all 6 Legendary Orbs & prestige gear (-10% VIP discount)

Categories (switchable live with Y / X in the shop):
  0 = All / Tous
  1 = Items / Objets      (94 items: consumables, alchemy mats, seeds, cakes, orbs)
  2 = Weapons / Armes     (64 items: all 12 weapon types!)
  3 = Armour / Armures    (319 items: shields, head, torso, arms, legs, feet)
  4 = Accessories / Acces.(35 items)

Every item price is audited against ROM itemdt.gp2 sell_price so that even with
the -10% VIP discount (price * 9 // 10), discounted buy price > sell price (zero exploits).
"""
import re
import struct
from pathlib import Path

from build_loot_rates import ROOT
from party6_solo import listings

GOALS = [105, 195, 285, 375, 450, 500, 750, 1000, 1500, 2000, 3000]
VIP_DISCOUNT_REP = 2000
Q155_CAKE_ID = 22031
Q155_CAKE_PRICE = 4800

CAT_ITEM = 1
CAT_WEAPON = 2
CAT_ARMOUR = 3
CAT_ACC = 4

# Sub-sort order inside ARMOUR so shields/head/torso/arms/legs/feet stay neatly grouped
ARMOUR_SUB_ORDER = {
    "SHIELD": 0,
    "HEAD": 1,
    "TORSO": 2,
    "ARM": 3,
    "LEGS": 4,
    "FEET": 5,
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
    """Keep official DQVC price whenever safe at -10% VIP; otherwise bump minimally
    so (price * 9) // 10 > sell_price (zero infinite-gold buy/sell exploits)."""
    if (official_price * 9) // 10 > sell_price:
        return official_price
    # Minimum integer p such that (p * 9) // 10 > sell_price is floor((sell_price + 1) * 10 / 9) + 1
    min_safe = ((sell_price + 1) * 10 + 8) // 9 + 1
    p = _round_nice(max(official_price, min_safe))
    while (p * 9) // 10 <= sell_price:
        p += 10
    return p


def _assign_tier(iid: int, cat: int, raw_price: int) -> int:
    """Assign each of the 512 official DQVC items a progression-coherent Reputation Level (1..12)."""
    # Special iconic endgame anchors
    if iid in (22259, 22260, 22261, 22262, 22263, 22264):  # 6 Legendary Orbs
        return 12
    if iid == 22258:  # Chronocrystal
        return 11
    if iid == 22076:  # Orichalcum
        return 9

    if cat == CAT_ITEM:
        if raw_price <= 65:
            return 1
        if raw_price <= 260:
            return 2
        if raw_price <= 480:
            return 3
        if raw_price <= 1000:
            return 4
        if raw_price <= 2500:
            return 5
        if raw_price <= 3600:
            return 6
        if raw_price <= 5000:
            return 7
        if raw_price <= 7500:
            return 8
        return 9

    if cat == CAT_WEAPON:
        # First 2 DQVC weapons (Watermaul wand 2350 + Gale force fan 3150) unlock at Lv.2!
        if raw_price <= 3200:
            return 2
        if raw_price <= 6500:
            return 3
        if raw_price <= 10000:
            return 4
        if raw_price <= 15600:
            return 5
        if raw_price <= 19000:
            return 6
        if raw_price <= 26000:
            return 7
        if raw_price <= 38000:
            return 8
        if raw_price <= 40000:
            # Split the 13 iconic 39k-40k postgame weapons evenly across Lv.9 and Lv.10
            return 9 if iid < 20300 else 10
        return 11

    if cat == CAT_ACC:
        if raw_price <= 450:
            return 1
        if raw_price <= 1100:
            return 2
        if raw_price <= 2500:
            return 3
        if raw_price <= 3400:
            return 4
        if raw_price <= 5600:
            return 5
        if raw_price <= 10000:
            return 6
        if raw_price <= 13000:
            return 7
        if raw_price <= 16500:
            return 8
        if raw_price <= 26000:
            return 10
        return 12  # Wedding ring (50,000 G)

    # CAT_ARMOUR (Shields, Head, Torso, Arm, Legs, Feet - 319 items)
    if raw_price <= 650:
        return 1
    if raw_price <= 1800:
        return 2
    if raw_price <= 4200:
        return 3
    if raw_price <= 6500:
        return 4
    if raw_price <= 9999:
        return 5
    if raw_price == 10000:
        return 6   # Classic DQ I-VIII Hero Legacy Wave 1 (10k pieces)
    if raw_price <= 14999:
        return 7   # High-tier & Metal Slime gauntlets/sollerets
    if raw_price == 15000:
        return 8   # Legacy Wave 2 (15k gloves/boots/hats)
    if raw_price <= 20000:
        return 9   # High armours & Legacy trousers (15k..20k)
    if raw_price <= 25999:
        return 10  # Metal Slime helm, Legacy hats/hair (21k..25.8k)
    if raw_price <= 35000:
        return 11  # Metal Slime shield, Legacy torsos, Rusty set (26k..35k)
    return 12      # Metal Slime armour, Victorious armour, Angel's robe, Wedding dress (36k..90k)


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
    """Build and verify the complete 512-item progression-ordered catalogue from ROM."""
    from extract_skill_text import archive
    import recipes_v117

    names = recipes_v117.load_itemnames(rom.getFileByName("data/prm/itemname.gp2"))
    _, m = archive(rom.getFileByName("data/prm/itemdt.gp2"))
    b = dict(m)["itemdt_en.nat"]
    n = struct.unpack_from("<I", b, 0)[0] & 0xFFF
    sell_map = {}
    for i in range(n):
        iid, sell = struct.unpack_from("<HH", b, 4 + i * 32)
        if iid in names["en"]:
            sell_map[iid] = sell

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
        tier = _assign_tier(iid, cat, raw_price)
        price = _safe_price(raw_price, sell)
        vip = (price * 9) // 10
        assert 1 <= tier <= 12
        assert 1 <= qty <= 99
        assert vip > sell, f"Exploit on {iid}: vip={vip} <= sell={sell}"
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
                fr=names["fr"][iid][0],
                en=names["en"][iid][0],
            )
        )

    # Progression-coherent sort:
    #   Primary: Reputation tier (Lv.1 -> Lv.12), so newly unlocked tiers always appear
    #            at the end (pressing L from Page 1 jumps straight to your newest unlocks!)
    #   Secondary: Category (Items -> Weapons -> Armour -> Accessories), then Armour slot,
    #              then price ascending, then item ID.
    rows.sort(key=lambda r: (r["tier"], r["cat"], r["sub_ord"], r["price"], r["id"]))
    assert len(rows) == 512 and len({r["id"] for r in rows}) == 512
    assert any(r["id"] == Q155_CAKE_ID for r in rows)
    return rows


def summarize(rows: list[dict]) -> dict:
    per_tier = {}
    cum = 0
    for lv in range(1, 13):
        t_rows = [r for r in rows if r["tier"] == lv]
        cum += len(t_rows)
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
        )
    return dict(total=len(rows), per_tier=per_tier)


def write_header(path: Path, rows: list[dict]) -> None:
    lines = [
        "/* Auto-generated by vpc_catalogue120.py - do not edit by hand. */",
        "#ifndef VPC_TABLES120_H",
        "#define VPC_TABLES120_H",
        "",
        "typedef struct { u16 item; u8 tier; u8 cat_qty; u32 price; } VpcGood120;",
        "/* cat_qty layout: high 4 bits = category (1..4), low 4 bits = stock qty (1..15) */",
        "",
        f"#define VPC120_TOTAL_ITEMS {len(rows)}u",
        f"#define VPC120_MAX_TIER 12u",
        f"#define VPC120_NUM_CATS 5u",
        f"#define VPC120_VIP_REP {VIP_DISCOUNT_REP}u",
        f"#define VPC120_Q155_CAKE_ID {Q155_CAKE_ID}u",
        f"#define VPC120_Q155_CAKE_PRICE {Q155_CAKE_PRICE}u",
        "",
        "static const u16 vpc120_goals[11] = {"
        + ", ".join(str(g) for g in GOALS)
        + "};",
        "",
        f"static const VpcGood120 vpc120_goods[{len(rows)}] = {{",
    ]
    for idx, r in enumerate(rows):
        cat_qty = ((r["cat"] & 0xF) << 4) | (r["qty"] & 0xF)
        comma = "," if idx + 1 < len(rows) else ""
        lines.append(f"    {{{r['id']}u, {r['tier']}u, 0x{cat_qty:02x}u, {r['price']}u}}{comma}")
    lines.extend(["};", "", "#endif", ""])
    path.write_text("\n".join(lines), encoding="ascii")
