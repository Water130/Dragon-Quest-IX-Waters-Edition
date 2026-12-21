# Historical Water’s Edition patch source. See README.md in this directory.
"""Curated 12-level cumulative DQVC (VPC) catalogue for Water Mod v119.

Each Reputation Level (Lv.1 .. Lv.12, matching v118's exact badge & gauge
thresholds) permanently unlocks one 6-item page in Vanda's offline VPC shop:
  Lv.1  (   0+ pts) ->  6 items ( 1 page )
  Lv.2  ( 105+ pts) -> 12 items ( 2 pages)
  ...
  Lv.11 (2000+ pts) -> 66 items (11 pages) + permanent -10% VIP discount
  Lv.12 (3000+ pts) -> 72 items (12 pages) + permanent -10% VIP discount

Every item is verified against the ROM's itemname.gp2 (FR & EN) and itemdt.gp2
sell prices so that even with the -10% VIP discount, buy_price > sell_price
(zero infinite-gold exploits).
"""
import struct
from pathlib import Path

GOALS = [105, 195, 285, 375, 450, 500, 750, 1000, 1500, 2000, 3000]
VIP_DISCOUNT_REP = 2000
Q155_CAKE_ID = 22031
Q155_CAKE_PRICE = 4800

# 12 cumulative Reputation Tiers x 6 curated items = 72 unique items.
# Tuple format: (item_id, stock_qty, base_price_gold)
# Ordering inside each page: consumables/materials -> equipment -> accessory.
TIERS = [
    # Page 1 - Lv.1 (0+ pts · Ablithia / Stornway · Early adventure)
    [
        (22001, 9,    40),  # Strong medicine / Remede puissant
        (22087, 9,    30),  # Slimedrop / Glugoutte
        (22070, 9,    40),  # Iron nails / Clous de fer
        (22083, 9,    35),  # Wing of bat / Aile de chauve-souris
        (21192, 6,   180),  # Scale shield / Bouclier d'ecailles
        (18005, 6,   400),  # Slime earrings / Boucles d'oreilles
    ],
    # Page 2 - Lv.2 (105+ pts · Bacilli / Alltrades Abbey)
    [
        (22015, 9,   450),  # Magic water / Eau magique
        (22071, 9,   240),  # Iron ore / Minerai de fer
        (22085, 9,   160),  # Magic beast hide / Peau de bete magique
        (22103, 9,   200),  # Lambswool / Laine d'agneau
        (12700, 6,  1200),  # Thief's turban / Turban de voleur
        (18016, 6,   500),  # Gold rosary / Chapelet d'or
    ],
    # Page 3 - Lv.3 (195+ pts · Porth Llaffan / Dourbridge)
    [
        (22011, 9,   180),  # Panacea / Panacee
        (22141, 9,   360),  # Nectar / Nectar
        (22112, 9,   450),  # Resurrock / Lazarite
        (12415, 6,  2200),  # Mercury's bandana / Foulard d'Hermes
        (20408, 6,  3500),  # Watermaul wand / Baton du deluge
        (18006, 6,  1000),  # Dragon scale / Ecaille de dragon
    ],
    # Page 4 - Lv.4 (285+ pts · Bloomingdale / Gleeba)
    [
        (22093, 9,   750),  # Lava lump / Morceau de lave
        (22097, 9,   780),  # Ice crystal / Cristal de glace
        (22098, 9,   760),  # Thunderball / Boule de foudre
        (22099, 9,   820),  # Evencloth / Tissu sombre
        (19058, 6,  5500),  # Assassin's dagger / Dague d'assassin
        (18008, 6,  2100),  # Ruby of protection / Rubis de protection
    ],
    # Page 5 - Lv.5 (375+ pts · Batsureg / Swinedimples)
    [
        (22016, 9,  1400),  # Sage's elixir / Elixir du sage
        (22077, 9,   980),  # Hephaestus' flame / Flamme d'Hephaistos
        (22081, 9,  1100),  # Enchanted stone / Pierre enchantee
        (20013, 6,  8000),  # Dragonsbane / Fleau des dragons
        (21391, 6,  7200),  # Dragon shield / Bouclier du Dragon
        (18023, 6,  4200),  # Prayer ring / Bague de priere
    ],
    # Page 6 - Lv.6 (450+ pts · Wormwood / Inn Rank 6 MAX)
    [
        (22039, 9,  2500),  # Mini medal / Mini medaille
        (22072, 9,  2500),  # Platinum ore / Minerai de platine
        (22110, 9,  3000),  # Lucida shard / Eclat d'etoile
        (20410, 6,  9200),  # Rune staff / Baton runique
        (13187, 6,  8800),  # Dragon mail / Cuirasse du Dragon
        (12421, 6,  9500),  # Happy hat / Chapeau de felicite
    ],
    # Page 7 - Lv.7 (500+ pts · Gittish Empire / Endgame)
    [
        (22013, 9,  4500),  # Yggdrasil leaf / Feuille d'Yggdrasil
        (22073, 9,  4500),  # Mythril ore / Minerai de mithril
        (22108, 9,  3800),  # Celestial skein / Echeveau celeste
        (20014, 6, 16500),  # Dragon slayer / Tueuse de dragons
        (20905, 6, 16000),  # Cheiron's bow / Arc de Chiron
        (18033, 6,  8500),  # Elfin charm / Amulette elfique
    ],
    # Page 8 - Lv.8 (750+ pts · Early Postgame / Grottoes)
    [
        (22017, 9,  3500),  # Elfin elixir / Elixir elfique
        (22074, 9,  4500),  # Densinium / Densinium
        (22114, 9,  5500),  # Sunstone / Solarite
        (20015, 6, 24000),  # Falcon blade / Lame du Faucon
        (20515, 6, 24000),  # Demon spear / Lance de demon
        (21294, 6, 21000),  # Silver shield / Bouclier d'argent
    ],
    # Page 9 - Lv.9 (1000+ pts · Mid Grottoes / Legacy)
    [
        (22014, 9,  6000),  # Yggdrasil dew / Rosee d'Yggdrasil
        (22075, 9,  7500),  # Gold bar / Lingot d'or
        (22080, 9,  7500),  # Saint's ashes / Cendres sacrees
        (20017, 6, 26000),  # Miracle sword / Epee miracle
        (13189, 6, 23000),  # Sacred armour / Armure sacree
        (18035, 6, 19000),  # Goddess ring / Bague de la Deesse
    ],
    # Page 10 - Lv.10 (1500+ pts · High Grottoes)
    [
        (22082, 9,  9500),  # Ethereal stone / Pierre esoterique
        (22144, 9, 10000),  # Technicolour dreamcloth / Etoffe arc-en-ciel
        (22109, 9, 11000),  # Sainted soma / Solute sacre
        (20818, 6, 36000),  # Orichalcum claws / Griffes d'orichalque
        (12197, 6, 32000),  # Metal slime helm / Heaume gluant de metal
        (18030, 6, 25000),  # Catholicon ring / Anneau medicinal
    ],
    # Page 11 - Lv.11 (2000+ pts · Master · -10% VIP discount)
    [
        (22053, 9, 15000),  # Seed of skill / Graine de Competence
        (22076, 9, 15000),  # Orichalcum / Orichalque
        (22258, 9, 38000),  # Chronocrystal / Chronocristal
        (20021, 6, 52000),  # Metal slime sword / Epee de gluant de metal
        (21190, 6, 38000),  # Metal slime shield / Ecu de gluant de metal
        (18014, 6, 35000),  # Meteorite bracer / Brassard de meteore
    ],
    # Page 12 - Lv.12 MAX (3000+ pts · Legend · 6 Orbs · -10% VIP discount)
    [
        (22259, 9, 50000),  # Red orb / Orbe rouge
        (22260, 9, 50000),  # Blue orb / Orbe bleu
        (22261, 9, 50000),  # Yellow orb / Orbe jaune
        (22262, 9, 50000),  # Green orb / Orbe vert
        (22263, 9, 50000),  # Purple orb / Orbe violet
        (22264, 9, 50000),  # Silver orb / Orbe argent
    ],
]

assert len(TIERS) == 12 and all(len(t) == 6 for t in TIERS)
FLAT_ITEMS = [entry for tier in TIERS for entry in tier]
assert len(FLAT_ITEMS) == 72


def rep_level(rep: int) -> int:
    lvl = 1
    for g in GOALS:
        if rep >= g:
            lvl += 1
        else:
            break
    return lvl


def verify_catalogue(rom) -> dict:
    """Validate all 72 items + Q155 Christmas cake against ROM itemname/itemdt."""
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

    seen = set()
    rows = []
    for idx, (iid, qty, price) in enumerate(FLAT_ITEMS):
        assert iid not in seen, f"Duplicate item ID {iid}"
        seen.add(iid)
        assert 1 <= qty <= 99, f"Bad qty {qty} for {iid}"
        assert 1 <= price <= 999999, f"Bad price {price} for {iid}"
        assert iid in names["fr"] and iid in names["en"], f"Missing name for {iid}"
        assert iid in sell_map, f"Missing itemdt entry for {iid}"
        sell = sell_map[iid]
        vip = (price * 9) // 10
        assert vip > sell, f"Gold exploit for {iid}: vip={vip} <= sell={sell}"
        rows.append(
            dict(
                tier=idx // 6 + 1,
                slot=idx % 6,
                id=iid,
                qty=qty,
                price=price,
                vip_price=vip,
                sell=sell,
                fr=names["fr"][iid][0],
                en=names["en"][iid][0],
            )
        )

    # Also validate Q155 Christmas cake safeguard
    assert Q155_CAKE_ID in names["fr"] and Q155_CAKE_ID in names["en"]
    assert Q155_CAKE_ID in sell_map
    assert (Q155_CAKE_PRICE * 9) // 10 > sell_map[Q155_CAKE_ID]
    return dict(count=len(rows), tiers=len(TIERS), items=rows)


def write_header(path: Path) -> None:
    lines = [
        "/* Auto-generated by vpc_catalogue119.py - do not edit by hand. */",
        "#ifndef VPC_TABLES119_H",
        "#define VPC_TABLES119_H",
        "",
        "typedef struct { u16 item; u16 qty; u32 price; } VpcGood119;",
        "",
        f"#define VPC119_MAX_PAGES {len(TIERS)}u",
        f"#define VPC119_MAX_ITEMS {len(FLAT_ITEMS)}u",
        f"#define VPC119_VIP_REP {VIP_DISCOUNT_REP}u",
        f"#define VPC119_Q155_CAKE_ID {Q155_CAKE_ID}u",
        f"#define VPC119_Q155_CAKE_PRICE {Q155_CAKE_PRICE}u",
        "",
        "static const u16 vpc119_goals[11] = {"
        + ", ".join(str(g) for g in GOALS)
        + "};",
        "",
        "static const VpcGood119 vpc119_goods[72] = {",
    ]
    for idx, (iid, qty, price) in enumerate(FLAT_ITEMS):
        comma = "," if idx + 1 < len(FLAT_ITEMS) else ""
        lines.append(f"    {{{iid}u, {qty}u, {price}u}}{comma}")
    lines.extend(["};", "", "#endif", ""])
    path.write_text("\n".join(lines), encoding="ascii")
