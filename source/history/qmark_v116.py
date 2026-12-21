# Historical Water’s Edition patch source. See README.md in this directory.
"""DQIX Water's Edition v116: Unified 184-Quest Engine, Parent-BMMP Fix & World Map Badges.

Extracts 100% engine-exact quest availability, true talk NPCs, .bmmp parent/building
coordinates, and World Map town/landmark clusters directly from the ROM, compiles
`qmark116.c` with Zig ARM9 toolchain, and serializes a single self-contained blob
into verified-free `water/qmark.bin` RAM (`0x02789520..0x0278F000`, 23,272 B).
"""
import os
import re
import struct
import subprocess
import sys
import tempfile
from collections import defaultdict, deque
from pathlib import Path

_TOOLS = os.path.dirname(os.path.abspath(__file__))
_VENDOR = os.path.join(os.path.dirname(_TOOLS), "vendor")
for p in (_TOOLS, _VENDOR):
    if p not in sys.path:
        sys.path.append(p)

import ndspy.lz10
import ndspy.narc
import ndspy.rom
from extract_skill_text import archive
from party6_indoor_quests import (
    _map_depth,
    expand_and_filter_conds,
    parse_cfgbin,
    parse_cond_action_stream,
)

V116_BASE = 0x02789520
V116_LIMIT = 0x0278F000  # Strictly below reputation58 Report* R (0x0278F000..0x0278F134)
QMARK_BASE = 0x02780000

# Sub OBJ VRAM tile indices (1D 4bpp, Bank 14)
WM_DIGIT_TILE_BASE = 0x161  # 0x06602C20: 9 x 16x16 (!1..!9), World Map mode only
WM_PLUS_TILE_BASE = 0x1EC   # 0x06603D80: 1 x 16x16 (!+), free in all modes
WM_PAL_BANK = 14

ZIG_EXE = Path(r"zig")
C_SRC = Path(_TOOLS) / "qmark116.c"

# ---------------------------------------------------------------------------
# Crisp 16x16 4bpp World Map Quest Count-Badge Tiles (!1..!9, !+)
# Palette Bank 14: 0=transp, 1=dark outline, 2=pure white, 3..6=vivid blue
# ---------------------------------------------------------------------------

_DIGITS_3X5 = {
    "1": [
        ".W.",
        "WW.",
        ".W.",
        ".W.",
        "WWW",
    ],
    "2": [
        "WWW",
        "..W",
        "WWW",
        "W..",
        "WWW",
    ],
    "3": [
        "WWW",
        "..W",
        "WWW",
        "..W",
        "WWW",
    ],
    "4": [
        "W.W",
        "W.W",
        "WWW",
        "..W",
        "..W",
    ],
    "5": [
        "WWW",
        "W..",
        "WWW",
        "..W",
        "WWW",
    ],
    "6": [
        "WWW",
        "W..",
        "WWW",
        "W.W",
        "WWW",
    ],
    "7": [
        "WWW",
        "..W",
        ".W.",
        ".W.",
        ".W.",
    ],
    "8": [
        "WWW",
        "W.W",
        "WWW",
        "W.W",
        "WWW",
    ],
    "9": [
        "WWW",
        "W.W",
        "WWW",
        "..W",
        "WWW",
    ],
    "+": [
        "...",
        ".W.",
        "WWW",
        ".W.",
        "...",
    ],
}

# Bold 8x16 blue '!' positioned on the left (x=0..8) leaving crisp space for the
# dark-pill + pure-white 3x5 digit badge on bottom-right (x=9..15, y=7..15).
_BASE_WM_EXCL = [
    "................",
    "..######........",
    ".#4W3221#.......",
    ".#432211#.......",
    ".#322211#.......",
    "..#3211#........",
    "..#2211#........",
    "..#2111#........",
    "...####.........",
    "................",
    "..######........",
    ".#4W3211#.......",
    ".#322111#.......",
    ".#111111#.......",
    "..######........",
    "................",
]


def _encode_16x16_4bpp(grid):
    out = bytearray()
    for ty in (0, 8):
        for tx in (0, 8):
            for y in range(ty, ty + 8):
                for x in range(tx, tx + 8, 2):
                    out.append((grid[y][x] & 0xF) | ((grid[y][x + 1] & 0xF) << 4))
    assert len(out) == 128
    return bytes(out)


def build_worldmap_badge_tiles():
    """Return (digit_tiles_1152B, plus_tile_128B, oam_cells_80B)."""
    lut = {".": 0, "#": 1, "W": 2, "1": 3, "2": 4, "3": 5, "4": 6}
    digit_tiles = bytearray()
    plus_tile = b""
    for sym in ("1", "2", "3", "4", "5", "6", "7", "8", "9", "+"):
        grid = [[lut[c] for c in row] for row in _BASE_WM_EXCL]
        # Draw crisp rounded dark pill (#1) at x=9..15, y=7..15 (7x9 px)
        # with pure-white (#2) 3x5 digit at x=11..13, y=9..13.
        for by in range(7, 16):
            for bx in range(9, 16):
                # Round the 4 outer corners of the 7x9 badge pill
                if (by in (7, 15)) and (bx in (9, 15)):
                    continue
                # Inner body dark navy/outline (#1), subtle border or solid dark pill
                grid[by][bx] = 1
        # Crisp bright-red (#15) 5x7 interior ring? No, solid dark (#1) with 1px
        # dark-blue (#3) accent top/bottom or pure dark (#1) maximizes contrast for white digit!
        # Let's add a 1px vivid-red (#15) outer highlight? Wait: #15 is bright red used for !R.
        # Keep pill dark (#1) + bright azure rim? Actually solid dark (#1) with 1px pure-white
        # inner digit is the sharpest at 1x DS resolution (zero color bleed!).
        # Let's give the pill a 1px cyan-blue (#5) border? No, dark (#1) outside + #3 deep blue
        # fill + pure-white (#2) digit looks super DQ9-native AND unmistakable!
        # Wait: 3x5 white digit inside 5x7 inner box needs at least 1px dark margin around every
        # white pixel -> x=10..14 (width 5), y=8..14 (height 7) filled with #1 (dark), outer
        # corners cut, plus digit at x=11..13, y=9..13 in #2 (pure white)!
        # To make the pill pop even on dark ocean water, draw a 1px bright cyan (#5) rim?
        # Wait: ocean on DQ9 World Map is warm parchment/pale teal-blue, so a crisp dark (#1)
        # pill with pure white (#2) digit pops against EVERY terrain (parchment, forest, sea)!
        drows = _DIGITS_3X5[sym]
        for dy in range(5):
            for dx in range(3):
                if drows[dy][dx] == "W":
                    grid[9 + dy][11 + dx] = 2
        tile_bytes = _encode_16x16_4bpp(grid)
        if sym == "+":
            plus_tile = tile_bytes
        else:
            digit_tiles += tile_bytes

    assert len(digit_tiles) == 9 * 128 and len(plus_tile) == 128
    cells = bytearray()
    for i in range(9):
        tile = WM_DIGIT_TILE_BASE + i * 4
        cells += struct.pack("<4H", 0x0000, 0x4000, tile | (WM_PAL_BANK << 12), 0x8080)
    cells += struct.pack("<4H", 0x0000, 0x4000, WM_PLUS_TILE_BASE | (WM_PAL_BANK << 12), 0x8080)
    assert len(cells) == 80
    return bytes(digit_tiles), plus_tile, bytes(cells)


# ---------------------------------------------------------------------------
# *place.bin Parser & Spawn Predicate Extractor
# ---------------------------------------------------------------------------

def _parse_place_entry(cmd, v):
    if cmd == 3 and len(v) >= 2:
        pos = (float(v[2]), float(v[3]), float(v[4])) if len(v) >= 5 else None
        return {"cmd": 3, "map": v[0], "npc": v[1], "pos": pos}
    if cmd == 4 and len(v) >= 6:
        pos = (float(v[6]), float(v[7]), float(v[8])) if len(v) >= 9 else None
        p = v[0] * 1000 + v[1] * 10 + v[2]
        return {"cmd": 4, "min": p, "max": p, "time": v[3], "map": v[4], "npc": v[5], "pos": pos}
    if cmd == 5 and len(v) >= 9:
        pos = (float(v[9]), float(v[10]), float(v[11])) if len(v) >= 12 else None
        return {
            "cmd": 5,
            "min": v[0] * 1000 + v[1] * 10 + v[2],
            "max": v[3] * 1000 + v[4] * 10 + v[5],
            "time": v[6],
            "map": v[7],
            "npc": v[8],
            "pos": pos,
        }
    if cmd == 14 and len(v) >= 5:
        pos = (float(v[5]), float(v[6]), float(v[7])) if len(v) >= 8 else None
        return {"cmd": 14, "qid": v[0], "qmode": v[1], "time": v[2], "map": v[3], "npc": v[4], "pos": pos}
    if cmd == 17 and len(v) >= 5:
        i = 0
        conds = []
        while i + 1 < len(v) and isinstance(v[i], int) and v[i] >= 0x10000:
            conds.append((v[i] >> 16, v[i] & 0xFFFF, v[i + 1]))
            i += 2
        if i + 2 < len(v):
            pos = (float(v[i + 3]), float(v[i + 4]), float(v[i + 5])) if i + 5 < len(v) else None
            return {"cmd": 17, "conds": conds, "time": v[i], "map": v[i + 1], "npc": v[i + 2], "pos": pos}
    return None


def _is_visible_pos(pos):
    if pos is None:
        return False
    return not (pos[0] <= -90.0 and pos[2] <= -90.0)


def _flag_to_condnode(kind, fid, expected):
    """Convert *place.bin cmd=17 (kind, fid, expected) to engine CondNode tuple."""
    if kind == 1:
        return (0 if expected else 1, fid, 0, 0, 0, 0)    # EventFlag ON(0) / OFF(1)
    if kind == 2:
        return (26 if expected else 27, fid, 0, 0, 0, 0)  # Flag2 ON(26) / OFF(27)
    raise ValueError(f"Unsupported cmd=17 flag kind={kind} fid={fid}")


def compute_place_spawn_gate(rules, qid):
    """Derive exact (spawn_min_prog, spawn_cond_or_branches, best_pos) from *place.bin rules.

    spawn_cond_or_branches is a list of CondNode-tuples OR'd together:
      - [()] means no flag condition required (always visible once >= spawn_min_prog)
      - [(c1, c2), (c3,)] means (c1 && c2) || (c3)
    """
    if not rules:
        return 0, [()], None

    best_pos = None
    for r in rules:
        if _is_visible_pos(r["pos"]):
            best_pos = r["pos"]

    # Check if cmd=14 explicitly spawns this NPC when THIS quest is state==1 (qmode==3)
    has_q14_avail = any(
        r["cmd"] == 14 and r["qid"] == qid and r["qmode"] == 3 and _is_visible_pos(r["pos"])
        for r in rules
    )

    # Check explicit cmd=17 hide-at-(-100,-100,-100) rules (e.g. X02 npc=100, F57 npc=200)
    hide_neg_conds = []
    for r in rules:
        if r["cmd"] == 17 and r["pos"] is not None and not _is_visible_pos(r["pos"]):
            # If single flag condition hides the NPC, negate it as a required condition
            if len(r["conds"]) == 1:
                k, fid, exp = r["conds"][0]
                hide_neg_conds.append(_flag_to_condnode(k, fid, 0 if exp else 1))

    # Determine default visibility & progress-based spawn
    has_def_vis = any(r["cmd"] == 3 and _is_visible_pos(r["pos"]) for r in rules)
    has_def_hid = any(r["cmd"] == 3 and not _is_visible_pos(r["pos"]) for r in rules)

    cmd5_vis = [r for r in rules if r["cmd"] == 5 and _is_visible_pos(r["pos"])]
    cmd5_hid = [r for r in rules if r["cmd"] == 5 and not _is_visible_pos(r["pos"])]
    cmd17_vis = [r for r in rules if r["cmd"] == 17 and _is_visible_pos(r["pos"])]

    spawn_min = 0
    if not has_q14_avail:
        # Case A: hidden by default (cmd=3 no pos), only spawned by cmd=5 (e.g. Abbey 103/104/105, Batsureg 101/102, S08 101)
        if has_def_hid and cmd5_vis and not cmd17_vis:
            spawn_min = min(r["min"] for r in cmd5_vis)
        # Case B: default visible, but hidden by a low-prog cmd=5 (1.01..X) and re-enabled by a higher cmd=5 (Y..)
        # (e.g. Swinedimples 28 skill NPCs hidden 1.01.1..12.05.4, Coffinwell 1.01.1..19.01.1, Wormwood 1.01.2..19.01.2)
        elif cmd5_hid and cmd5_vis:
            low_hids = [r for r in cmd5_hid if r["min"] <= 1020 and r["max"] < 19900]
            if low_hids:
                max_hid = max(r["max"] for r in low_hids)
                later_vis = [r["min"] for r in cmd5_vis if r["min"] > max_hid]
                if later_vis:
                    spawn_min = min(later_vis)
        # Case C: Q097/Q098 (X02 npc=100) has BOTH cmd=3 hidden, cmd=5 [6.06.1..], AND cmd=17 hide
        if has_def_hid and cmd5_vis and hide_neg_conds:
            spawn_min = max(spawn_min, min(r["min"] for r in cmd5_vis))
    else:
        # Even if cmd=14 [qid, 3] exists, check if cmd=5 [6.06.1..] + cmd=17 hide also gates X02 npc=100!
        if has_def_hid and cmd5_vis and hide_neg_conds:
            spawn_min = min(r["min"] for r in cmd5_vis)

    # Case D: hidden by default (or hidden across 1.01..19.99) and ONLY spawned via cmd=17 visible rules
    # (e.g. M08M04 npc=24, C02M01 npc=210, D07 npc=202, X02 npc=102)
    hidden_all = has_def_hid or any(r["min"] <= 1020 and r["max"] >= 19900 for r in cmd5_hid)
    if hidden_all and not cmd5_vis and not has_q14_avail and cmd17_vis:
        branches = []
        for r in cmd17_vis:
            br = tuple(_flag_to_condnode(k, fid, exp) for k, fid, exp in r["conds"])
            if hide_neg_conds:
                br = tuple(list(br) + hide_neg_conds)
            if br not in branches:
                branches.append(br)
        return spawn_min, branches, best_pos

    if hide_neg_conds:
        return spawn_min, [tuple(hide_neg_conds)], best_pos
    return spawn_min, [()], best_pos


# ---------------------------------------------------------------------------
# Complete Unified ROM Extractor for v116
# ---------------------------------------------------------------------------

def story_slot_for_map(mid):
    """Exact replica of Level-5 arm9:0x02064BA8 parallel story-slot resolver (0..4)."""
    if 4200 <= mid <= 4202 or 9000 <= mid <= 9008:
        return 1  # Alltrades Abbey & Tower of Trades
    if 1700 <= mid <= 1706 or 1800 <= mid <= 1808 or 6000 <= mid <= 6001 or 7700 <= mid <= 7709:
        return 2  # Dourbridge, Slurry Quay, Altura, Zere Rocks
    if 200 <= mid <= 219 or 7802 <= mid <= 7809:
        return 3  # Gleeba & Bad Cave
    if 2100 <= mid <= 2109 or 8301 <= mid <= 8303:
        return 4  # Swinedimples Academy & Old School
    return 0


def extract_v116_data(rom):
    """Extract unified 184-quest table, .bmmp parent/building map pins, and World Map clusters."""
    # 1. maplist9.bin
    ml = parse_cfgbin(rom.getFileByName("data/map/maplist9.bin"))
    id_to_code, code_to_id, map_wpos = {}, {}, {}
    for cmd, _, v in ml:
        if cmd == 103 and len(v) >= 16 and isinstance(v[4], str) and v[4]:
            mid, code = v[0], v[4]
            id_to_code[mid] = code
            code_to_id.setdefault(code, mid)
            map_wpos[mid] = (float(v[14]), float(v[15]))

    # 2. w_offset.bin -> set of World Map town/dungeon map_ids (v[0])
    wo = parse_cfgbin(rom.getFileByName("data/map/w_offset.bin"))
    wo_mids = {v[0] for cmd, _, v in wo if cmd == 103 and len(v) >= 4}

    # 3. ALL .bmmp from minimap.gp2 (NOTE: archive() already decompresses!)
    _, gp2_files = archive(rom.getFileByName("data/pack_lv5/minimap.gp2"))
    bmmp_by_root = {}         # root_map_id -> {"name", "roots", "buildings", "shown"}
    child_to_root = {}        # child_map_id -> root_map_id (for interiors WITHOUT own .bmmp)
    bldg_pos_on_root = {}     # (root_map_id, child_map_id) -> (bx, bz)

    # First pass: collect all own-root .bmmp entries
    all_bmmp_roots = set()
    parsed_bmmps = []
    for fname, raw in gp2_files:
        if not fname.lower().endswith(".bmmp") or len(raw) < 16:
            continue
        ents = parse_cfgbin(raw)
        roots = [v[0] for cmd, _, v in ents if cmd == 107 and len(v) >= 1]
        shown = [x for cmd, _, v in ents if cmd == 112 for x in v if isinstance(x, int) and x > 0]
        blds = [
            (float(v[0]), float(v[1]), [x for x in v[2:] if isinstance(x, int) and x > 0])
            for cmd, _, v in ents if cmd == 108 and len(v) >= 3
        ]
        parsed_bmmps.append((fname, roots, shown, blds))
        all_bmmp_roots.update(roots)

    for fname, roots, shown, blds in parsed_bmmps:
        if not roots:
            continue
        primary_root = roots[0]
        # Prefer the canonical file matching the root code (e.g. F02.bmmp over S03.bmmp)
        for r in roots:
            rc = id_to_code.get(r, "")
            if r not in bmmp_by_root or fname.upper().startswith(rc.upper() + "."):
                bmmp_by_root[r] = {"name": fname, "roots": roots, "buildings": blds, "shown": shown}
            for bx, bz, cids in blds:
                for c in cids:
                    bldg_pos_on_root[(r, c)] = (bx, bz)
        # Child rooms listed in cmd=112 that do NOT have their own .bmmp root
        for m in shown:
            if m not in all_bmmp_roots and m not in child_to_root:
                child_to_root[m] = primary_root

    # Add the 4 verified non-cmd=112 child maps whose top-screen shows parent .bmmp:
    #   S02 (5200) -> F03 (20003), S03M01 (5301) -> F02 (20002), S04 (5400) -> F02 (20002),
    #   and Quester's Rest R01..R05 (50101..50523) -> C01 (100)!
    for cm, rm in ((5200, 20003), (5300, 20002), (5301, 20002), (5400, 20002)):
        if cm not in all_bmmp_roots:
            child_to_root[cm] = rm
    for bx, bz, cids in bmmp_by_root[100]["buildings"]:
        for c in cids:
            if 50100 <= c <= 50599 and c not in all_bmmp_roots:
                child_to_root[c] = 100

    # Also find parent overworld field Fxx for every H01..H20 & Sxx map (for World Map IsMapVisited)
    map_to_parent_field = {}
    for fname, roots, shown, blds in parsed_bmmps:
        field_roots = [r for r in roots if 20000 <= r < 29999]
        if not field_roots:
            continue
        fr = field_roots[0]
        for bx, bz, cids in blds:
            for c in cids:
                map_to_parent_field.setdefault(c, fr)
        for m in shown:
            map_to_parent_field.setdefault(m, fr)

    # 4. Parse questidtbl + questorder3
    qtbl = parse_cfgbin(rom.getFileByName("data/scenario/questidtbl.bin"))
    valid_qids = {v[0]: v[1] for cmd, _, v in qtbl if cmd == 104 and len(v) >= 2 and 1 <= v[1] <= 184}
    qo = parse_cfgbin(rom.getFileByName("data/scenario/questorder3.bin"))
    quests = {}
    for cmd, _, v in qo:
        if cmd == 102 and len(v) >= 11 and v[0] in valid_qids:
            qid = v[0]
            c_raw, _ = parse_cond_action_stream(v[11:]) if len(v) > 11 else ([], [])
            qo_conds = expand_and_filter_conds(c_raw, qid, is_turnin=False) or ()
            quests[qid] = {
                "qid": qid,
                "disp": valid_qids[qid],
                "qo_map": v[1],
                "qo_npc": v[2],
                "qo_prog": v[3] * 1000 + v[4] * 10 + v[5],
                "prereq": v[6] if v[6] >= 0 else 0xFFFF,
                "dlc": 1 if v[8] else 0,
                "qo_conds": qo_conds,
            }
    assert len(quests) == 184

    # 5. Parse ALL *.npc (*place.bin)
    data_dir = dict(rom.filenames.folders)["data"]
    scen_files = dict(data_dir.folders)["scenario"].files
    place_by_mn = defaultdict(list)
    for fn in scen_files:
        if not fn.endswith(".npc"):
            continue
        narc = ndspy.narc.NARC(rom.getFileByName("data/scenario/" + fn))
        for sf in narc.filenames.files:
            if not sf.endswith("place.bin"):
                continue
            raw = narc.getFileByName(sf)
            if len(raw) < 16:
                continue
            for cmd, _, v in parse_cfgbin(raw):
                r = _parse_place_entry(cmd, v)
                if r:
                    place_by_mn[(r["map"], r["npc"])].append(r)

    # 6. Parse ALL trigger*.bin for:
    #    (a) true giver (map_id, npc_id), min_prog, and extra offer conds (op 49 vocation level!)
    #    (b) turn-in chains & separate turn-in (map_id, npc_id)
    trigs_by_map = defaultdict(list)
    for fn in sorted(scen_files):
        if not (fn.startswith("trigger") and fn.endswith(".bin")):
            continue
        raw = rom.getFileByName("data/scenario/" + fn)
        for cmd, _, v in parse_cfgbin(raw):
            if cmd != 1 or len(v) < 6:
                continue
            c_raw, a_raw = parse_cond_action_stream(v[6:])
            trigs_by_map[v[0]].append({
                "file": fn,
                "map": v[0],
                "min_p": v[1] * 1000 + v[2] * 10,
                "max_p": v[3] * 1000 + v[4] * 10 + 9,
                "kind": v[5],
                "conds": c_raw,
                "actions": a_raw,
            })

    def _tr_npcs(tr):
        return {c[1] for c in tr["conds"] if c[0] == 6 or c[0] in (52, 53, 54, 55, 56, 57, 58, 59, 60, 61)}

    def _tr_qids(tr):
        qs = set()
        for c in tr["conds"]:
            if c[0] in (20, 21, 22, 25, 28, 51):
                qs.add(c[1])
            elif c[0] in (53, 54, 55, 56, 57, 58, 59, 60, 61):
                qs.add(c[2])
        return qs

    def _has_clear_op(actions, qid):
        for a in actions:
            if a["op"] in (127, 156) and a.get("a0") == qid:
                return True
            if a["op"] == 157 and a.get("a0") == qid and a.get("a1") == 2:
                return True
        return False

    # Pre-index op125 triggers and k=0 state==1 triggers per qid
    op125_by_q = defaultdict(list)
    k0_st1_by_q = defaultdict(list)
    clear_by_q = defaultdict(list)
    for mid, tlist in trigs_by_map.items():
        for tr in tlist:
            for a in tr["actions"]:
                if a["op"] == 125 and a.get("a0") in valid_qids:
                    op125_by_q[a["a0"]].append(tr)
            for qid in valid_qids:
                if _has_clear_op(tr["actions"], qid):
                    clear_by_q[qid].append(tr)
            if tr["kind"] == 0:
                for c in tr["conds"]:
                    if c[0] == 25 and c[1] in valid_qids:
                        k0_st1_by_q[c[1]].append(tr)
                    elif c[0] in (53, 54, 55, 56, 57, 58, 59, 60, 61) and c[2] in valid_qids and c[3] == 3:
                        k0_st1_by_q[c[2]].append(tr)

    def extract_turnin_chains_on_map(mid, qid):
        trigs = trigs_by_map.get(mid, [])
        if not trigs:
            return []
        by_k = defaultdict(list)
        for tr in trigs:
            by_k[tr["kind"]].append(tr)
        k1 = defaultdict(list)
        for tr in by_k[1]:
            npcs = _tr_npcs(tr) or {None}
            tps = {c[1] for c in tr["conds"] if c[0] == 11} | {c[4] for c in tr["conds"] if c[0] == 53} or {None}
            for nid in npcs:
                for tp in tps:
                    k1[(nid, tp)].append(tr)
        k11 = defaultdict(list)
        for tr in by_k[11]:
            evs = {c[1] for c in tr["conds"] if c[0] == 8} or {None}
            for ev in evs:
                k11[ev].append(tr)

        def walk(tr, depth=0):
            if _has_clear_op(tr["actions"], qid):
                return [tr["conds"]]
            if depth >= 2:
                return []
            tqs = _tr_qids(tr)
            if tqs and qid not in tqs:
                return []
            paths = []
            for a in tr["actions"]:
                if a["op"] == 118:
                    nid, tp = a.get("a0"), a.get("a1")
                    for sub in k1.get((nid, tp), []) + k1.get((None, tp), []):
                        if any((c[0] == 16 and c[1] != 0) or (c[0] == 53 and c[5] != 0) for c in sub["conds"]):
                            continue
                        for tail in walk(sub, depth + 1):
                            paths.append(list(tr["conds"]) + list(tail))
                elif a["op"] == 119:
                    for sub in k11.get(a.get("a0"), []):
                        for tail in walk(sub, depth + 1):
                            paths.append(list(tr["conds"]) + list(tail))
            return paths

        raw_paths = []
        for tr in by_k[0]:
            for pc in walk(tr, 0):
                fc = expand_and_filter_conds(pc, qid, is_turnin=True)
                if fc is not None:
                    raw_paths.append(fc)
        if not raw_paths:
            for tr in by_k[11]:
                if _has_clear_op(tr["actions"], qid):
                    has_q = any(
                        (c[0] in (20, 51) and c[1] == qid)
                        or (c[0] in (53, 54, 55, 56, 57, 58, 59, 60, 61) and c[2] == qid and c[3] == 0)
                        for c in tr["conds"]
                    )
                    if has_q:
                        fc = expand_and_filter_conds(tr["conds"], qid, is_turnin=True)
                        if fc is not None:
                            raw_paths.append(fc)
        uniq = []
        seen = set()
        for p in raw_paths:
            if p not in seen:
                seen.add(p)
                uniq.append(p)
        if any(len(p) > 0 for p in uniq):
            uniq = [p for p in uniq if len(p) > 0]
        return uniq

    # Build final 184 QuestDef116 records (sorted by disp 1..184)
    qlist = []
    turnin_overrides = []
    for qid, q in sorted(quests.items(), key=lambda kv: kv[1]["disp"]):
        qo_map, qo_npc = q["qo_map"], q["qo_npc"]
        k0s = [tr for tr in k0_st1_by_q.get(qid, []) if tr["map"] == qo_map]
        o125 = [tr for tr in op125_by_q.get(qid, []) if tr["map"] == qo_map]

        # Determine true talk NPC on qo_map (fixes all 13 questorder3 NPC mismatches!)
        k0_npcs = sorted({n for tr in k0s for n in _tr_npcs(tr)})
        if qo_npc in k0_npcs or not k0_npcs:
            real_npc = qo_npc
        else:
            # Verify the k0 NPC actually exists in *place.bin on qo_map
            valid_k0 = [n for n in k0_npcs if (qo_map, n) in place_by_mn]
            real_npc = valid_k0[0] if valid_k0 else k0_npcs[0]

        # Trigger progress floor from op125 (and k0) on qo_map
        tr_min_125 = min((tr["min_p"] for tr in o125), default=0)
        tr_min_k0 = min((tr["min_p"] for tr in k0s), default=0)
        # Note: for Q056 (id=114), op125 has 1.01 but qo_prog is 19.02.1; max() handles it cleanly!
        # Note: for Q094 (id=21), op125 has 10.01 (real gate!) while k0 has 7.01 -> max(tr_min_125, qo_prog)!
        # Note: for Q034 (id=49), op125 has 10.07 and *place.bin has 10.08.1 -> max() = 10.08.1!
        # Note: for Q042/043/044/046/127..137/144/169/170/174/182, op125 has 19.02 -> bumps 19.01 -> 19.02!
        # Note: for Q169 (id=153), op125 has 19.02 while k0 has 19.01 -> tr_min_125 = 19020!
        trig_min_p = max(tr_min_125, tr_min_k0) if (tr_min_125 and tr_min_k0) else (tr_min_125 or tr_min_k0)
        # Careful: Q042 (id=94) op125 is in triggerM05/C01? Wait: let's only use op125_min if >= 19020 or > qo_prog
        # Actually tr_min_125 is ALWAYS a lower bound on when op 125(qid) can execute!

        # Extract vocation-level offer gates (op 49) from k=0 state==1 triggers on qo_map
        # (only when ALL non-log-full offer paths for that quest require op 49!)
        k0_voc_conds = []
        offer_k0 = [tr for tr in k0s if not any(c[0] == 87 and c[1] == 1 for c in tr["conds"])]
        if offer_k0:
            # Check if any k=0 branch for this quest requires op 49 (vocation level 15/40/70)
            # Notice on Q110/111, there is a fallback branch without op 49 that says "come back at Lv15/40"
            # (it does NOT lead to op 125!). So extract op 49 directly from the highest-priority
            # matching k=0 branch that HAS op 49!
            voc_ops = set()
            for tr in offer_k0:
                for c in tr["conds"]:
                    if c[0] == 49:
                        voc_ops.add(c)
            if voc_ops:
                # If a quest has multiple voc_ops (shouldn't happen for single quest), keep sorted
                k0_voc_conds = sorted(voc_ops)

        # Extract *place.bin spawn gate for (qo_map, real_npc)
        prules = place_by_mn.get((qo_map, real_npc), [])
        spawn_min, spawn_branches, place_pos = compute_place_spawn_gate(prules, qid)

        # Combine min_prog = max(qo_prog, trig_min_p, spawn_min)
        min_prog = max(q["qo_prog"], trig_min_p, spawn_min)
        max_prog = 20089

        # Combine offer conditions: (qo_conds + k0_voc_conds) AND (each spawn_branch)
        base_conds = list(q["qo_conds"])
        for vc in k0_voc_conds:
            if vc not in base_conds:
                base_conds.append(vc)

        offer_chains = []
        for sbr in spawn_branches:
            merged = list(base_conds)
            for sc in sbr:
                if sc not in merged:
                    merged.append(sc)
            t = tuple(merged)
            if t not in offer_chains:
                offer_chains.append(t)
        # Collapse [()] -> [] (no extra CondNode needed)
        if offer_chains == [()]:
            offer_chains = []

        # Turn-in chains: check qo_map first; if quest turns in to a different talkable NPC (Q028: C02M19 npc=220),
        # extract turn-in chains from that map and record a TurninOverride!
        turnin_chains = extract_turnin_chains_on_map(qo_map, qid)
        turnin_map, turnin_npc = qo_map, real_npc
        if not turnin_chains:
            for ctr in clear_by_q.get(qid, []):
                if ctr["map"] != qo_map and not (qo_map == 50101 and ctr["map"] in (50201, 50301, 50401)):
                    alt_chains = extract_turnin_chains_on_map(ctr["map"], qid)
                    if alt_chains:
                        turnin_chains = alt_chains
                        cnpcs = sorted(_tr_npcs(ctr))
                        if cnpcs:
                            turnin_map = ctr["map"]
                            turnin_npc = cnpcs[0]
                        break

        flags = q["dlc"]
        if qo_map == 50101:
            flags |= 2  # alt_inn_lobby (R01M01..R05M01)

        q_idx = len(qlist)
        qlist.append({
            "idx": q_idx,
            "qid": qid,
            "disp": q["disp"],
            "map_id": qo_map,
            "map_code": id_to_code.get(qo_map, f"ID{qo_map}"),
            "npc_id": real_npc,
            "qo_npc": qo_npc,
            "qo_prog": q["qo_prog"],
            "min_prog": min_prog,
            "max_prog": max_prog,
            "prereq": q["prereq"],
            "flags": flags,
            "story_slot": story_slot_for_map(qo_map),
            "offer_chains": offer_chains,
            "turnin_chains": turnin_chains,
            "place_pos": place_pos,
            "turnin_map": turnin_map,
            "turnin_npc": turnin_npc,
        })
        if turnin_map != qo_map:
            turnin_overrides.append((q_idx, turnin_map, turnin_npc))

    # 7. Build .bmmp-first + .bmbl-fallback Minimap Pin Directory (`map_pins`)
    #    First load .bmbl warps (strictly inward) ONLY as fallback for interior maps
    #    whose .bmmp has no cmd=108 for deeper sub-maps (e.g. C01M14 -> C01M17/18/20, X02M01 -> X02M02).
    map_folder_files = set(dict(data_dir.folders)["map"].files)
    adj = defaultdict(list)
    for code in list(code_to_id.keys()):
        fn = f"{code}.ambl"
        if fn not in map_folder_files:
            continue
        narc = ndspy.narc.NARC(rom.getFileByName("data/map/" + fn))
        seen_dest = {}
        for bf in narc.filenames.files:
            if not bf.endswith(".bmbl"):
                continue
            raw = narc.getFileByName(bf)
            dec = ndspy.lz10.decompress(raw) if raw and raw[0] == 0x10 else raw
            last_115 = None
            for cmd, _, v in parse_cfgbin(dec):
                if cmd == 114 and len(v) > 8 and isinstance(v[8], str) and v[8] in code_to_id:
                    seen_dest.setdefault(v[8], (float(v[0]), float(v[1]), float(v[2])))
                elif cmd == 115 and len(v) >= 4:
                    last_115 = v
                elif cmd == 116 and last_115 is not None:
                    for val in v:
                        if isinstance(val, str) and val in code_to_id:
                            seen_dest.setdefault(val, (float(last_115[1]), float(last_115[2]), float(last_115[3])))
                            break
                    last_115 = None
        for dest, pt in seen_dest.items():
            adj[code].append((dest, pt))
    adj["M11"].append(("D13M01", (20.86, 0.55, -9.43)))
    adj["S14M01"].append(("S14M02", (-7.78, 1.00, 7.78)))

    # Group quests by their map_id (including turnin_map for separate turn-in quests like Q028)
    quests_on_map = defaultdict(list)
    for q in qlist:
        quests_on_map[q["map_id"]].append(q)
        if q["turnin_map"] != q["map_id"]:
            quests_on_map[q["turnin_map"]].append(q)

    map_pins = defaultdict(list)  # root_map_id -> list of {"x", "y", "z", "flags", "q_indices"}

    # (A) For every .bmmp root that has cmd=108 building centers: emit exact cmd=108 pins!
    covered_by_bmmp = defaultdict(set)  # root_id -> set of child_ids covered by cmd=108
    for root_id, binfo in sorted(bmmp_by_root.items()):
        root_code = id_to_code.get(root_id, "")
        root_d = _map_depth(root_code) if root_code else 0
        for bx, bz, cids in binfo["buildings"]:
            # Only point strictly inward (never point from a town back out to overworld Fxx!)
            inward_cids = []
            for c in cids:
                cc = id_to_code.get(c, "")
                if not cc:
                    continue
                if _map_depth(cc) > root_d:
                    inward_cids.append(c)
            if not inward_cids:
                continue
            # Also BFS inward from each inward_cid so multi-floor buildings (e.g. Castle) include all floors
            reach = set(inward_cids)
            dq = deque(inward_cids)
            while dq:
                cur = dq.popleft()
                cc = id_to_code.get(cur, "")
                cd = _map_depth(cc)
                for nxt_c, _ in adj.get(cc, []):
                    nid = code_to_id.get(nxt_c)
                    if nid and nid not in reach and _map_depth(nxt_c) > cd:
                        reach.add(nid)
                        dq.append(nid)
            q_idxs = sorted({q["idx"] for m in reach for q in quests_on_map.get(m, [])})
            if q_idxs:
                map_pins[root_id].append({
                    "x": bx, "y": 0.0, "z": bz, "flags": 0, "q_indices": q_idxs,
                    "label": f"bmmp:{[id_to_code.get(c,str(c)) for c in inward_cids[:2]]}",
                })
                covered_by_bmmp[root_id].update(reach)

    # (B) Fallback .bmbl inward warps for roots (e.g. C01M14, C02M01, X02, X02M01, M11, D07, S14M01)
    #     covering any reachable indoor quest map NOT already covered by cmd=108 on that root!
    for src_code, edges in sorted(adj.items()):
        src_id = code_to_id.get(src_code)
        if src_id is None or src_id not in all_bmmp_roots:
            continue
        src_d = _map_depth(src_code)
        for dest_code, pt in edges:
            if _map_depth(dest_code) <= src_d:
                continue
            dest_id = code_to_id.get(dest_code)
            if dest_id is None or dest_id in covered_by_bmmp[src_id]:
                continue
            reach = {dest_id}
            dq = deque([dest_code])
            while dq:
                cur_c = dq.popleft()
                cd = _map_depth(cur_c)
                for nxt_c, _ in adj.get(cur_c, []):
                    nid = code_to_id.get(nxt_c)
                    if nid and nid not in reach and _map_depth(nxt_c) > cd:
                        reach.add(nid)
                        dq.append(nxt_c)
            q_idxs = sorted({
                q["idx"] for m in reach
                if m not in covered_by_bmmp[src_id]
                for q in quests_on_map.get(m, [])
            })
            if q_idxs:
                map_pins[src_id].append({
                    "x": pt[0], "y": pt[1], "z": pt[2], "flags": 0, "q_indices": q_idxs,
                    "label": f"bmbl:{dest_code}",
                })

    # (C) For any root_id that has child rooms in child_to_root: ALSO emit root's own outdoor
    #     quest NPCs with flags=1 (outdoor_when_child_only) so walking into a church/house keeps
    #     showing the town's outdoor quest markers accurately while Phase 0 is skipped!
    roots_with_children = set(child_to_root.values())
    for root_id in sorted(roots_with_children):
        # Group outdoor quests on root_id by npc_id
        by_npc = defaultdict(list)
        for q in quests_on_map.get(root_id, []):
            if q["map_id"] == root_id and q["place_pos"] is not None:
                by_npc[q["npc_id"]].append(q)
        for nid, qs in sorted(by_npc.items()):
            px, py, pz = qs[0]["place_pos"]
            map_pins[root_id].append({
                "x": px, "y": py, "z": pz, "flags": 1,
                "q_indices": sorted({q["idx"] for q in qs}),
                "label": f"outdoor:npc{nid}",
            })

    # Deduplicate overlapping pins (within 1.5 world units & same flags) on each map
    for mid, plist in list(map_pins.items()):
        merged = []
        for p in plist:
            hit = None
            for m in merged:
                if m["flags"] == p["flags"] and (m["x"] - p["x"]) ** 2 + (m["z"] - p["z"]) ** 2 < 2.25:
                    hit = m
                    break
            if hit:
                hit["q_indices"] = sorted(set(hit["q_indices"]) | set(p["q_indices"]))
            else:
                merged.append(dict(p))
        assert len(merged) <= 16, f"Too many pins ({len(merged)}) on map {mid}"
        map_pins[mid] = merged

    # 8. Build World Map Location Clusters (exact coordinates from maplist9.bin + WorldMap_Draw!)
    wm_clusters = defaultdict(lambda: {"q_indices": set(), "maps": set()})
    for q in qlist:
        mid = q["map_id"]
        wx, wy = map_wpos.get(mid, (0.0, 0.0))
        if wx == 0.0 and wy == 0.0:
            continue  # Starflight Express carriages (S14M01/S14M03) have no fixed World Map dot
        if 20000 <= mid < 29999 and q["place_pos"] is not None:
            # Exact WorldMap_Draw overworld formula (0x02026118): (npc_pos + offset) / 6.0
            px, _, pz = q["place_pos"]
            wx = (px + wx) / 6.0
            wy = (pz + wy) / 6.0
        # Cluster key rounded to nearest 0.5 px
        key = (round(wx * 2) / 2.0, round(wy * 2) / 2.0)
        wm_clusters[key]["q_indices"].add(q["idx"])
        wm_clusters[key]["maps"].add(mid)

    # Also attach Q028's turn-in (C02M19 -> Gleeba)? No, Q028 is in F15 (49.1, 6.9) right beside Gleeba (51.3, 0.8),
    # and we only count quests at their giver location (or if we also want Q028 turn-in in Gleeba, wait:
    # on World Map we want each quest counted in ONE location so total counts never double-count!).
    # Build sorted WorldLoc list, merging any 2 tiny adjacent wells within 4px (like H11 & H12 at (110.8,-54.1) & (110.7,-51.9))
    raw_wlocs = []
    for (wx, wy), info in sorted(wm_clusters.items()):
        # Top-left of 16x16 icon centered on (wx + 128, wy + 96), nudged 3px up so golden town dot peeks below!
        sx = int(round(wx)) + 120
        sy = int(round(wy)) + 85
        # Determine best visit_map_id for IsMapVisited (0x0201BB88)
        mids = sorted(info["maps"])
        visit_id = 0xFFFF
        # Prefer town/dungeon ID directly present in w_offset.bin (e.g. 100, 200, 1100, 4200, 7700)
        wo_hits = [m for m in mids if (m // 100) * 100 in wo_mids]
        if wo_hits:
            visit_id = (wo_hits[0] // 100) * 100
        elif any(20000 <= m < 29999 for m in mids):
            visit_id = next(m for m in mids if 20000 <= m < 29999)
        else:
            # Check parent field Fxx (works for ALL H01..H20, S01..S08, T02!)
            for m in mids:
                if m in map_to_parent_field:
                    visit_id = map_to_parent_field[m]
                    break
            if visit_id == 0xFFFF and mids and 100 <= mids[0] <= 9999:
                visit_id = mids[0]
        raw_wlocs.append({
            "wx": wx, "wy": wy, "scr_x": sx, "scr_y": sy,
            "visit_map_id": visit_id,
            "q_indices": sorted(info["q_indices"]),
            "codes": sorted({id_to_code.get(m, str(m)) for m in mids}),
        })

    # Merge any clusters closer than 5px (e.g. H11/H12 and H17/H18) so badges never stack on top of each other
    world_locs = []
    for w in raw_wlocs:
        hit = None
        for e in world_locs:
            if (e["scr_x"] - w["scr_x"]) ** 2 + (e["scr_y"] - w["scr_y"]) ** 2 < 25:
                hit = e
                break
        if hit:
            hit["q_indices"] = sorted(set(hit["q_indices"]) | set(w["q_indices"]))
            hit["codes"] = sorted(set(hit["codes"]) | set(w["codes"]))
        else:
            world_locs.append(w)

    return {
        "quests": qlist,
        "turnin_overrides": turnin_overrides,
        "child_to_root": sorted(child_to_root.items()),
        "map_pins": dict(sorted(map_pins.items())),
        "world_locs": world_locs,
    }


# ---------------------------------------------------------------------------
# Compiler (Zig ARM9 Freestanding) & Binary Serializer
# ---------------------------------------------------------------------------

def compile_qmark116_code(base_addr=V116_BASE):
    """Compile tools/qmark116.c into a flat binary linked at `base_addr`.
    Returns (code_bytes, sym_addrs_dict) where sym_addrs includes:
      refresh_cache_v116, get_phase0_count_v116, draw_worldmap_v116,
      eval_quest_v116, g_hdr_placeholder, _end.
    """
    assert ZIG_EXE.exists(), f"Missing Zig compiler: {ZIG_EXE}"
    assert C_SRC.exists(), f"Missing C source: {C_SRC}"

    ld_script = f"""
SECTIONS {{
  . = 0x{base_addr:08X};
  .text : {{
    KEEP(*(.text.entry0))
    KEEP(*(.text.entry1))
    KEEP(*(.text.entry2))
    *(.text*)
  }}
  . = ALIGN(4);
  .rodata : {{
    *(.rodata*)
  }}
  . = ALIGN(4);
  .data : {{
    KEEP(*(.data.hdr))
    *(.data*)
  }}
  . = ALIGN(4);
  .bss : {{ *(.bss*) *(COMMON) }}
  . = ALIGN(4);
  _v116_end = .;
  /DISCARD/ : {{ *(.ARM.exidx*) *(.ARM.extab*) *(.comment) *(.note*) }}
}}
"""
    with tempfile.TemporaryDirectory() as td:
        td_p = Path(td)
        ld_path = td_p / "link.ld"
        obj_path = td_p / "qmark116.o"
        elf_path = td_p / "qmark116.elf"
        bin_path = td_p / "qmark116.bin"
        ld_path.write_text(ld_script, encoding="ascii")

        # 1. Compile C -> ARMv5TE freestanding .o
        cmd_cc = [
            str(ZIG_EXE), "cc",
            "-target", "arm-freestanding-eabi",
            "-mcpu=arm946e_s", "-marm", "-Os",
            "-ffreestanding", "-fno-builtin", "-fno-stack-protector",
            "-fno-unwind-tables", "-fno-asynchronous-unwind-tables",
            "-ffunction-sections", "-fdata-sections",
            "-Wall", "-Wextra",
            "-c", str(C_SRC), "-o", str(obj_path),
        ]
        r = subprocess.run(cmd_cc, capture_output=True, text=True)
        if r.returncode != 0:
            raise RuntimeError(f"zig cc failed:\n{r.stderr}\n{r.stdout}")

        # 2. Link at exact base_addr
        cmd_ld = [
            str(ZIG_EXE), "ld.lld",
            "-T", str(ld_path), "--gc-sections",
            "-o", str(elf_path), str(obj_path),
        ]
        r = subprocess.run(cmd_ld, capture_output=True, text=True)
        if r.returncode != 0:
            raise RuntimeError(f"zig ld.lld failed:\n{r.stderr}\n{r.stdout}")

        # 3. Extract symbols & PROGBITS sections directly from ELF32 (avoids zig objcopy alignment bug!)
        elf = elf_path.read_bytes()
        syms = _parse_elf32_syms(elf)
        total_len = syms["_v116_end"] - base_addr
        assert total_len > 0
        out = bytearray(total_len)
        e_shoff = struct.unpack_from("<I", elf, 32)[0]
        e_shentsize, e_shnum = struct.unpack_from("<HH", elf, 46)
        for i in range(e_shnum):
            sh = struct.unpack_from("<10I", elf, e_shoff + i * e_shentsize)
            sh_type, sh_flags, sh_addr, sh_off, sh_size = sh[1], sh[2], sh[3], sh[4], sh[5]
            if sh_type == 1 and (sh_flags & 2) and sh_size > 0:  # SHT_PROGBITS + SHF_ALLOC
                rel = sh_addr - base_addr
                assert 0 <= rel and rel + sh_size <= total_len, (hex(sh_addr), sh_size, total_len)
                out[rel : rel + sh_size] = elf[sh_off : sh_off + sh_size]
        return bytes(out), syms


def _parse_elf32_syms(elf):
    e_shoff = struct.unpack_from("<I", elf, 32)[0]
    e_shentsize, e_shnum = struct.unpack_from("<HH", elf, 46)
    shdrs = []
    for i in range(e_shnum):
        off = e_shoff + i * e_shentsize
        shdrs.append(struct.unpack_from("<10I", elf, off))
    syms = {}
    for sh in shdrs:
        sh_type, _, _, sh_off, sh_size, sh_link, _, _, sh_entsize = sh[1:]
        if sh_type == 2:  # SHT_SYMTAB
            strtab_off = shdrs[sh_link][4]
            for pos in range(sh_off, sh_off + sh_size, sh_entsize):
                st_name, st_value, _, _, _, _ = struct.unpack_from("<IIIBBH", elf, pos)
                end = elf.index(0, strtab_off + st_name)
                name = elf[strtab_off + st_name:end].decode("ascii", errors="ignore")
                if name:
                    syms[name] = st_value
    return syms


def build_v116_blob(rom, base_addr=V116_BASE):
    """Compile code + serialize unified DB + badge tiles into a single flat binary at `base_addr`.
    Returns (blob_bytes, syms, data_dict, stats_dict).
    """
    code_padded, syms = compile_qmark116_code(base_addr)
    data = extract_v116_data(rom)
    digit_tiles, plus_tile, world_cells = build_worldmap_badge_tiles()

    buf = bytearray(code_padded)
    while len(buf) & 3:
        buf.append(0)

    def cur_va():
        return base_addr + len(buf)

    def append_aligned(b):
        while len(buf) & 3:
            buf.append(0)
        va = cur_va()
        buf.extend(b)
        while len(buf) & 3:
            buf.append(0)
        return va

    # 1. Static tile & OAM cell assets
    digit_tiles_va = append_aligned(digit_tiles)
    plus_tile_va = append_aligned(plus_tile)
    world_cells_va = append_aligned(world_cells)

    # 2. Deduplicated tail-shared CondNode pool (16 B per node)
    chain_va_cache = {}

    def intern_cond_chain(chain):
        """Intern tuple of (op,p1,p2,p3,p4,p5) -> VA (tail-shared!)."""
        if not chain:
            return 0
        if chain in chain_va_cache:
            return chain_va_cache[chain]
        # Note: never split paired ops (50, 82)
        if chain[0][0] in (50, 82) and len(chain) >= 2:
            tail_va = intern_cond_chain(chain[2:])
            n1 = chain[1]
            va1 = append_aligned(struct.pack("<6HI", *n1, tail_va))
            n0 = chain[0]
            va0 = append_aligned(struct.pack("<6HI", *n0, va1))
            chain_va_cache[chain] = va0
            return va0
        tail_va = intern_cond_chain(chain[1:])
        n0 = chain[0]
        va0 = append_aligned(struct.pack("<6HI", *n0, tail_va))
        chain_va_cache[chain] = va0
        return va0

    # 3. Serialize QuestDef116[184] (first intern cond chains & ptr arrays!)
    q_records = bytearray()
    for q in data["quests"]:
        och = q["offer_chains"]
        if len(och) == 0:
            offer_cnt = 0
            offer_ptr = 0
        elif len(och) == 1:
            offer_cnt = 1
            offer_ptr = intern_cond_chain(och[0])
        else:
            offer_cnt = len(och)
            ptrs = [intern_cond_chain(c) if c else 1 for c in och]
            offer_ptr = append_aligned(struct.pack(f"<{len(ptrs)}I", *ptrs))

        tch = q["turnin_chains"]
        if len(tch) == 0:
            turnin_cnt = 0
            turnin_ptr = 0
        else:
            turnin_cnt = len(tch)
            tptrs = [intern_cond_chain(c) if c else 1 for c in tch]
            turnin_ptr = append_aligned(struct.pack(f"<{len(tptrs)}I", *tptrs))

        q_records += struct.pack(
            "<6H4B2I",
            q["qid"], q["map_id"], q["npc_id"],
            q["min_prog"], q["max_prog"], q["prereq"],
            q["flags"], offer_cnt, turnin_cnt, q["story_slot"],
            offer_ptr, turnin_ptr,
        )
    quests_va = append_aligned(q_records)

    # 4. TurninOverride116[]
    tov_bytes = b"".join(struct.pack("<4H", qi, tm, tn, 0) for qi, tm, tn in data["turnin_overrides"])
    tov_va = append_aligned(tov_bytes) if tov_bytes else 0

    # 5. ChildToRoot116[] (sorted by child_map_id for binary search)
    ctr_bytes = b"".join(struct.pack("<2H", cm, rm) for cm, rm in data["child_to_root"])
    ctr_va = append_aligned(ctr_bytes)

    # 6. MapPinDir116[] + PinDef116[] + pin_q_idx[]
    pin_q_pool = bytearray()
    map_dir_entries = []
    for mid, plist in sorted(data["map_pins"].items()):
        pbytes = bytearray()
        for p in plist:
            qoff = len(pin_q_pool)
            pin_q_pool.extend(p["q_indices"])
            fx_x = int(round(p["x"] * 4096.0))
            fx_y = int(round(p["y"] * 4096.0))
            fx_z = int(round(p["z"] * 4096.0))
            pbytes += struct.pack("<3i2BH", fx_x, fx_y, fx_z, p["flags"], len(p["q_indices"]), qoff)
        pins_va = append_aligned(pbytes)
        map_dir_entries.append((mid, len(plist), pins_va))
    pin_q_idx_va = append_aligned(pin_q_pool)
    map_dir_va = append_aligned(b"".join(struct.pack("<2HI", m, c, vp) for m, c, vp in map_dir_entries))

    # 7. WorldLoc116[] + world_q_idx[]
    wm_q_pool = bytearray()
    wm_bytes = bytearray()
    for w in data["world_locs"]:
        qoff = len(wm_q_pool)
        wm_q_pool.extend(w["q_indices"])
        wm_bytes += struct.pack(
            "<2hH2B2H",
            w["scr_x"], w["scr_y"], w["visit_map_id"],
            len(w["q_indices"]), 0, qoff, 0,
        )
    world_q_idx_va = append_aligned(wm_q_pool)
    world_loc_va = append_aligned(wm_bytes)

    # 8. Patch Header116 in-place at g_hdr_placeholder
    hdr_off = syms["g_hdr_placeholder"] - base_addr
    assert struct.unpack_from("<I", buf, hdr_off)[0] == 0x36314D51
    hdr_packed = struct.pack(
        "<16I",
        0x36314D51,
        len(data["quests"]), quests_va,
        len(data["turnin_overrides"]), tov_va,
        len(data["child_to_root"]), ctr_va,
        len(map_dir_entries), map_dir_va,
        pin_q_idx_va,
        len(data["world_locs"]), world_loc_va,
        world_q_idx_va,
        digit_tiles_va, plus_tile_va, world_cells_va,
    )
    buf[hdr_off:hdr_off + len(hdr_packed)] = hdr_packed

    end_va = base_addr + len(buf)
    assert end_va <= V116_LIMIT, f"v116 blob overflow: 0x{end_va:08X} > 0x{V116_LIMIT:08X} (+{end_va - V116_LIMIT} B)"

    stats = {
        "base": base_addr,
        "end": end_va,
        "total_bytes": len(buf),
        "headroom_bytes": V116_LIMIT - end_va,
        "code_bss_bytes": len(code_padded),
        "quests": len(data["quests"]),
        "turnin_overrides": len(data["turnin_overrides"]),
        "child_maps": len(data["child_to_root"]),
        "map_dirs": len(map_dir_entries),
        "world_locs": len(data["world_locs"]),
        "unique_cond_chains": len(chain_va_cache),
    }
    return bytes(buf), syms, data, stats
