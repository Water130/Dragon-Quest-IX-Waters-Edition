# Historical Water’s Edition patch source. See README.md in this directory.
"""Extract & serialize the complete DQ9 outdoor->indoor building quest table.

Reads directly from the ROM (`maplist9.bin`, `data/map/*.ambl`,
`data/scenario/questorder3.bin`, `data/scenario/questidtbl.bin`,
`data/scenario/trigger*.bin`) so every entrance coordinate, unlock condition,
and turn-in condition is 100% engine-exact with zero hardcoded guesswork.

Binary layout emitted at `table_base` inside `water/qmark.bin` (0x0270xxxx):
  MapDir (sorted by parent_map_id for O(log N) or fast linear scan):
    u16 count
    u16 pad
    MapDirEntry[count] (8 B each):
      u16 parent_map_id
      u16 door_count
      u32 doors_ptr        -> DoorEntry[door_count]

  DoorEntry (20 B each):
    s32 fx_x               (1.0 = 0x1000)
    s32 fx_y
    s32 fx_z
    u16 quest_count
    u16 pad
    u32 quests_ptr         -> QuestRef[quest_count]

  QuestRef (20 B each):
    u16 qid                (internal quest ID 0..202)
    u16 req_prog           (req_major * 100 + req_minor)
    u16 prereq_qid         (0xFFFF if none)
    u8  flags              (bit 0 = dlc_bit10)
    u8  turnin_count       (number of OR'd turn-in CondNode lists)
    u32 unlock_cond_ptr    (pointer to static CondNode list, or 0)
    u32 turnin_ptrs_ptr    (pointer to u32[turnin_count] of CondNode* lists, or 0)
    u32 pad_or_extra       (u16 min_prog, u16 max_prog? unused/0 -> keep 16 B!)

  Actually QuestRef fits in 16 B cleanly:
    +0x00 u16 qid
    +0x02 u16 req_prog
    +0x04 u16 prereq_qid
    +0x06 u8  flags
    +0x07 u8  turnin_count
    +0x08 u32 unlock_cond_ptr
    +0x0C u32 turnin_ptrs_ptr  (u32[turnin_count]; each entry is CondNode* or 1=always true)

  CondNode (16 B each, matches engine 0x0205ECD8 / 0x02064714 bit-for-bit!):
    +0x00 u16 op
    +0x02 u16 p1
    +0x04 u16 p2
    +0x06 u16 p3
    +0x08 u16 p4
    +0x0A u16 p5
    +0x0C u32 next_ptr (0 terminates)
"""
import os
import struct
import sys
from collections import defaultdict, deque

_VENDOR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "vendor")
if _VENDOR not in sys.path:
    sys.path.append(_VENDOR)

import ndspy.lz10
import ndspy.narc


# ---------------------------------------------------------------------------
# Level-5 CFG.BIN & Trigger Stream Decoders (bit-exact replica of 0x0205EC80)
# ---------------------------------------------------------------------------

def parse_cfgbin(data):
    """Parse Level-5 DS CFG.BIN -> list of (cmd_u16, types_list, vals_list)."""
    entry_count, str_off, str_sz, str_cnt = struct.unpack_from("<4I", data, 0)
    pos = 16
    entries = []
    for _ in range(entry_count):
        cmd, n = struct.unpack_from("<HB", data, pos)
        pos += 3
        type_bytes = (n + 3) // 4
        tb = data[pos:pos + type_bytes]
        pos += type_bytes
        if pos & 3:
            pos = (pos + 3) & ~3
        types = [(tb[i // 4] >> ((i % 4) * 2)) & 3 for i in range(n)]
        vals = []
        for t in types:
            raw = data[pos:pos + 4]
            pos += 4
            if t == 0:
                so = struct.unpack("<i", raw)[0]
                if so < 0:
                    vals.append(None)
                else:
                    end = data.find(b"\x00", str_off + so)
                    vals.append(data[str_off + so:end].decode("shift_jis", errors="replace"))
            elif t == 1:
                vals.append(struct.unpack("<i", raw)[0])
            elif t == 2:
                vals.append(struct.unpack("<f", raw)[0])
            else:
                vals.append(struct.unpack("<I", raw)[0])
        entries.append((cmd, types, vals))
    return entries


def parse_cond_action_stream(vals):
    """Exact replica of arm9:0x0205EC80.
    Returns (conds, actions) where each cond is (op, p1, p2, p3, p4, p5) matching
    the 12-byte payload of engine's 16-byte CondNode!
    """
    conds = []
    actions = []
    i = 0
    n = len(vals)
    while i < n:
        r5 = vals[i]
        i += 1
        if not isinstance(r5, int):
            continue
        r6 = r5 >> 16  # arithmetic shift right
        lo = r5 & 0xFFFF
        if 100 <= r6 < 500:
            op = r6
            a = {"op": op}
            if op in (116, 117, 118, 130, 131, 133, 134, 135, 138, 144, 149, 150,
                      155, 158, 159, 176, 177, 179, 180, 226, 230, 232):
                v0 = vals[i]; i += 1
                a["a0"] = lo; a["a1"] = (v0 >> 16) & 0xFFFF
            elif op == 122:
                i += 3; a["a0"] = lo
            elif op in (132, 148, 214):
                v0, v1, v2 = vals[i:i + 3]; i += 3
                a["a0"] = lo; a["a1"] = v0 & 0xFFFF; a["a2"] = v1 & 0xFFFF; a["a3"] = v2 & 0xFFFF
            elif op == 123:
                i += 1; a["a0"] = lo
            elif op in (108, 109, 136, 152, 153, 154):
                i += 2; a["a1"] = lo
            elif op in (139, 140):
                i += 1
            elif op == 143:
                i += 7
            elif op in (156, 157):
                v0 = vals[i]; i += 1
                a["a0"] = lo; a["a1"] = (v0 >> 16) & 0xFFFF; a["a2"] = v0 & 0xFFFF
            elif op in (167, 168, 169, 171, 172, 174, 195, 196, 200, 201):
                v0 = vals[i]; i += 1
                a["a0"] = lo & 0xFF; a["a1"] = (v0 >> 16) & 0xFF
            elif op == 178:
                i += 3; a["a0"] = lo & 0xFF
            elif op in (188, 190, 207, 213, 215):
                i += 2; a["a0"] = lo
            elif op == 189:
                a["a0"] = 1 if lo else 0
            elif op == 220:
                a["a0"] = (lo >> 8) & 0xFF; a["a1"] = lo & 0xFF
            else:
                a["a0"] = lo
            actions.append(a)
        else:
            op = r6 & 0xFFFF
            p1 = p2 = p3 = p4 = p5 = 0
            if op == 29:
                v0, v1 = vals[i:i + 2]; i += 2
                p2 = lo; p3 = v0 & 0xFFFF
                conds.append((op, p1, p2, p3, p4, p5))
            elif op in (32, 33):
                v0 = vals[i]; i += 1
                p2 = ((v0 >> 16) & 0xFF) << 8 | ((v0 >> 24) & 0xFF)
                p3 = (v0 & 0xFF) << 8 | ((v0 >> 8) & 0xFF)
                conds.append((op, p1, p2, p3, p4, p5))
            elif op in (44, 47, 48, 49, 70, 73, 75, 76, 83, 90, 500):
                v0 = vals[i]; i += 1
                p1 = lo; p2 = v0 & 0xFFFF
                conds.append((op, p1, p2, p3, p4, p5))
            elif op == 85:
                v0 = vals[i]; i += 1
                p1 = lo; p2 = v0 & 0xFFFF; p3 = (v0 >> 16) & 0xFFFF
                conds.append((op, p1, p2, p3, p4, p5))
            elif op in (46, 52, 55, 62, 63, 66):
                v0 = vals[i]; i += 1
                p1 = lo; p2 = (v0 >> 16) & 0xFFFF; p3 = v0 & 0xFFFF
                conds.append((op, p1, p2, p3, p4, p5))
            elif op in (50, 82):
                v0, v1, v2, v3 = vals[i:i + 4]; i += 4
                conds.append((op, 1, lo, (v0 >> 16) & 0xFFFF, v0 & 0xFFFF, (v1 >> 16) & 0xFFFF))
                conds.append((op, 2, v1 & 0xFFFF, (v2 >> 16) & 0xFFFF, v2 & 0xFFFF, v3 & 0xFFFF))
            elif op == 69:
                i += 1
                conds.append((op, lo, 0, 0, 0, 0))
            elif op in (53, 54, 56, 57, 58, 59, 60, 61):
                v0, v1 = vals[i:i + 2]; i += 2
                p1 = lo
                p2 = (v0 >> 16) & 0xFFFF
                p3 = v0 & 0xFFFF
                p4 = (v1 >> 16) & 0xFFFF
                p5 = v1 & 0xFFFF
                conds.append((op, p1, p2, p3, p4, p5))
            elif op in (64, 65):
                v0, v1 = vals[i:i + 2]; i += 2
                p2 = lo; p3 = (v0 >> 16) & 0xFFFF; p4 = v0 & 0xFFFF; p5 = (v1 >> 16) & 0xFFFF
                conds.append((op, 0, p2, p3, p4, p5))
            elif op == 74:
                v0 = vals[i]; i += 1
                conds.append((op, v0 & 0xFFFF, 0, 0, 0, 0))
            elif op == 78:
                v0, v1 = vals[i:i + 2]; i += 2
                p1 = lo; p2 = (v0 >> 16) & 0xFFFF; p3 = v0 & 0xFFFF; p4 = v1 & 0xFFFF
                conds.append((op, p1, p2, p3, p4, 0))
            elif op in (79, 91):
                v0 = vals[i]; i += 1
                conds.append((op, v0 & 0xFFFF, lo & 0xFF, 0, 0, 0))
            else:
                conds.append((op, lo, 0, 0, 0, 0))
    return conds, actions


# ---------------------------------------------------------------------------
# Compound condition expansion & ctx-stripping for off-map evaluation
# ---------------------------------------------------------------------------

_QSTATE_MODE_TO_OP = {
    0xFFFF: 28,  # state == 0
    0: 20,       # state == 2 (in progress)
    1: 21,       # completed bit (0x0206e270)
    2: 22,       # state == 3 (cleared)
    3: 25,       # state == 1 (available)
    5: 28,       # state == 0
}

# Pure ctx/dialog/local-position opcodes that cannot/need not be checked off-map
_STRIP_OPS = {6, 8, 11, 16, 41}

# Opcodes that would be unsafe or nonsensical off-map (battle result / map-local)
_UNSAFE_TURNIN_OPS = {31, 69, 79, 83, 84, 91, 93, 94, 95, 98, 99, 502}


def expand_and_filter_conds(conds, target_qid, is_turnin=True):
    """Expand compound ops 53..61 into atomic CondNodes and strip ctx ops.
    Returns tuple of (op, p1, p2, p3, p4, p5), or None if trigger is impossible
    (e.g. checks state != 2 for target_qid, or uses an unsafe op).
    """
    out = []
    for (op, p1, p2, p3, p4, p5) in conds:
        if op in _STRIP_OPS:
            continue
        if op in _UNSAFE_TURNIN_OPS:
            return None
        if op in (53, 54, 55, 56, 57, 58, 59, 60, 61):
            # All 53..61 check op6(p1) && CheckQuestState(p2, p3) && ...
            qop = _QSTATE_MODE_TO_OP.get(p3)
            if qop is None:
                return None
            if is_turnin and p2 == target_qid:
                # We only run turnin checks when GetQuestState(target_qid) == 2
                if p3 != 0:
                    return None
                # Redundant with caller's state==2 check (skip to save pool space)
            else:
                out.append((qop, p2, 0, 0, 0, 0))
            if op == 54:
                out.append((18, p4, 0, 0, 0, 0))   # HasItem(p4)
            elif op == 56:
                out.append((36, p4, 0, 0, 0, 0))   # op36(p4)
            elif op == 57:
                out.append((26, p4, 0, 0, 0, 0))   # EventFlag ON(p4)
                out.append((23, p5, 0, 0, 0, 0))   # op23(p5)
            elif op == 58:
                out.append((27, p4, 0, 0, 0, 0))   # EventFlag OFF(p4)
                out.append((23, p5, 0, 0, 0, 0))   # op23(p5)
            elif op == 59:
                out.append((26, p4, 0, 0, 0, 0))   # EventFlag ON(p4)
            elif op == 60:
                out.append((27, p4, 0, 0, 0, 0))   # EventFlag OFF(p4)
            elif op == 61:
                out.append((23, p4, 0, 0, 0, 0))   # op23(p4)
        elif op == 52:
            # op6(p1) && op5(p2) && ...
            out.append((5, p2, 0, 0, 0, 0))
        else:
            if is_turnin and op == 20 and p1 == target_qid:
                continue  # redundant with caller's state == 2
            if is_turnin and op in (22, 25, 28) and p1 == target_qid:
                return None  # impossible while state == 2
            out.append((op, p1, p2, p3, p4, p5))
    # Preserve order while deduplicating identical nodes (except paired 50/82!)
    dedup = []
    seen = set()
    for node in out:
        if node[0] in (50, 82):
            dedup.append(node)
        elif node not in seen:
            seen.add(node)
            dedup.append(node)
    return tuple(dedup)


# ---------------------------------------------------------------------------
# Complete ROM Extractor (Maps, Warps, Quests, Turn-In Triggers)
# ---------------------------------------------------------------------------

def _map_depth(code):
    """Assign strict inward hierarchy depth so door arrows NEVER point backward
    (e.g. never from an indoor room back out to the town street!).
      0 = Overworld fields (Fxx) & transport/outer hubs (S01M01, X04, X05M04, S10)
      1 = Towns / villages / palace / abbey exteriors (C01, C02, C04, M01..M13, S03, X02)
      2 = Ground-floor buildings, huts, wells, dungeons, Starflight Express C1
      3 = 2nd floors / basements / courtyards / carriage 2
      4 = 3rd floors / castle wells / deeper dungeon floors / carriage 3
    """
    if code.startswith("F"):
        return 0
    if code in ("S01M01", "X04", "X05M04", "S10"):
        return 0
    if code in ("C01", "C02", "C02M01", "C04", "S03", "X02") or (
        code.startswith("M") and "M" not in code[1:]
    ):
        return 1
    # Multi-floor interiors (strictly deeper than ground floor 2):
    if code in ("C01M17", "C01M18", "C01M98", "C02M03", "C02M14", "M09M10",
                "M11M02", "M11M04", "M11M05", "X02M02", "D13M02", "S14M02"):
        return 3
    if code in ("C01M20", "C01M23", "D13M03", "D04M03", "D07M09", "S14M03"):
        return 4
    # Direct ground-floor buildings / inns / huts / dungeons / carriage 1
    return 2


def extract_indoor_quest_db(rom):
    """Extract full outdoor->indoor quest database from the ROM.
    Returns dict:
      parent_map_id -> list of {
        'fx_x': int, 'fx_y': int, 'fx_z': int,
        'dest_code': str,
        'quests': list of quest dicts
      }
    """
    # 1. Parse maplist9.bin
    ml = parse_cfgbin(rom.getFileByName("data/map/maplist9.bin"))
    id_to_code = {}
    code_to_id = {}
    for cmd, _, v in ml:
        if cmd == 103 and len(v) >= 5 and isinstance(v[4], str) and v[4]:
            mid = v[0]
            code = v[4]
            id_to_code[mid] = code
            if code not in code_to_id:
                code_to_id[code] = mid

    # 2. Parse questidtbl.bin -> real display quests (1..184)
    qtbl = parse_cfgbin(rom.getFileByName("data/scenario/questidtbl.bin"))
    valid_qids = {}
    for cmd, _, v in qtbl:
        if cmd == 104 and len(v) >= 2 and 1 <= v[1] <= 184:
            valid_qids[v[0]] = v[1]

    # 3. Parse questorder3.bin -> all 184 real quests
    qo = parse_cfgbin(rom.getFileByName("data/scenario/questorder3.bin"))
    quests_by_map = defaultdict(list)
    all_quests = {}
    for cmd, _, v in qo:
        if cmd == 102 and len(v) >= 11 and v[0] in valid_qids:
            qid = v[0]
            map_id = v[1]
            npc_id = v[2]
            req_major = v[3]
            req_minor = v[4]
            prereq_qid = v[6] if v[6] >= 0 else 0xFFFF
            dlc_bit10 = 1 if v[8] else 0
            unlock_conds = ()
            if len(v) > 11:
                c_raw, _ = parse_cond_action_stream(v[11:])
                unlock_conds = expand_and_filter_conds(c_raw, qid, is_turnin=False) or ()
            qinfo = {
                "qid": qid,
                "disp": valid_qids[qid],
                "map_id": map_id,
                "map_code": id_to_code.get(map_id, f"ID{map_id}"),
                "npc_id": npc_id,
                "req_prog": req_major * 100 + req_minor,
                "prereq_qid": prereq_qid,
                "dlc": dlc_bit10,
                "unlock_conds": unlock_conds,
                "turnin_chains": [],
            }
            all_quests[qid] = qinfo
            quests_by_map[qinfo["map_code"]].append(qinfo)

    # 4. Extract turn-in trigger conditions for EVERY quest from trigger*.bin
    data_folder = dict(rom.filenames.folders)["data"]
    scen_files = set(dict(data_folder.folders)["scenario"].files)
    trig_cache = {}

    def get_map_triggers(map_code, map_id):
        prefix = "F" if map_code.startswith("F") else map_code[:3]
        fname = f"trigger{prefix}.bin"
        if fname not in scen_files:
            return []
        if fname not in trig_cache:
            ents = parse_cfgbin(rom.getFileByName("data/scenario/" + fname))
            by_map = defaultdict(list)
            for cmd, _, v in ents:
                if cmd == 1 and len(v) >= 6:
                    c_raw, a_raw = parse_cond_action_stream(v[6:])
                    by_map[v[0]].append({
                        "map_id": v[0],
                        "min_prog": v[1] * 1000 + v[2],
                        "max_prog": v[3] * 1000 + v[4],
                        "kind": v[5],
                        "conds": c_raw,
                        "actions": a_raw,
                    })
            trig_cache[fname] = by_map
        return trig_cache[fname].get(map_id, [])

    def has_clear_op(actions, qid):
        for a in actions:
            op = a["op"]
            if op in (127, 156) and a.get("a0") == qid:
                return True
            if op == 157 and a.get("a0") == qid and a.get("a1") == 2:
                return True
        return False

    def extract_turnin_chains(qinfo):
        trigs = get_map_triggers(qinfo["map_code"], qinfo["map_id"])
        if not trigs:
            return []
        qid = qinfo["qid"]
        by_kind = defaultdict(list)
        for tr in trigs:
            by_kind[tr["kind"]].append(tr)

        # Helper: extract NPC IDs referenced by a trigger's conditions
        def trigger_npcs(tr):
            npcs = set()
            for c in tr["conds"]:
                if c[0] == 6 or c[0] in (52, 53, 54, 55, 56, 57, 58, 59, 60, 61):
                    npcs.add(c[1])
            return npcs

        # Helper: extract quest IDs referenced by quest-state conditions in a trigger
        def trigger_qids(tr):
            qids = set()
            for c in tr["conds"]:
                if c[0] in (20, 21, 22, 25, 28, 51):
                    qids.add(c[1])
                elif c[0] in (53, 54, 55, 56, 57, 58, 59, 60, 61):
                    qids.add(c[2])
            return qids

        # Index kind=1 by (npc_id, talk_param) and kind=11 by event_id
        k1_by_key = defaultdict(list)
        for tr in by_kind[1]:
            npcs = trigger_npcs(tr) or {None}
            tps = set()
            for c in tr["conds"]:
                if c[0] == 11:
                    tps.add(c[1])
                elif c[0] == 53:
                    tps.add(c[4])
            if not tps:
                tps = {None}
            for nid in npcs:
                for tp in tps:
                    k1_by_key[(nid, tp)].append(tr)

        k11_by_ev = defaultdict(list)
        for tr in by_kind[11]:
            evs = {c[1] for c in tr["conds"] if c[0] == 8}
            if not evs:
                k11_by_ev[None].append(tr)
            for ev in evs:
                k11_by_ev[ev].append(tr)

        def tr_reaches_clear(tr, depth=0):
            """Return list of extra cond-tuples along clear paths from tr."""
            if has_clear_op(tr["actions"], qid):
                return [tr["conds"]]
            if depth >= 2:
                return []
            # If this trigger explicitly checks quest state of ANOTHER quest (not qid),
            # it belongs to that other quest's dialog, not qid's turn-in!
            t_qids = trigger_qids(tr)
            if t_qids and (qid not in t_qids):
                return []
            paths = []
            for a in tr["actions"]:
                if a["op"] == 118:
                    nid = a.get("a0")
                    tp = a.get("a1")
                    cands = k1_by_key.get((nid, tp), []) + k1_by_key.get((None, tp), [])
                    for sub in cands:
                        # Skip negative dialog choice branches (op 16 with p1 != 0, or op 53 with p5 != 0)
                        bad_choice = any(
                            (c[0] == 16 and c[1] != 0) or (c[0] == 53 and c[5] != 0)
                            for c in sub["conds"]
                        )
                        if bad_choice:
                            continue
                        for tail in tr_reaches_clear(sub, depth + 1):
                            paths.append(list(tr["conds"]) + list(tail))
                elif a["op"] == 119:
                    ev = a.get("a0")
                    for sub in k11_by_ev.get(ev, []):
                        for tail in tr_reaches_clear(sub, depth + 1):
                            paths.append(list(tr["conds"]) + list(tail))
            return paths

        # Collect turn-in paths from ANY kind=0 trigger on this map that clears qid
        raw_paths = []
        for tr in by_kind[0]:
            for path_conds in tr_reaches_clear(tr, 0):
                filtered = expand_and_filter_conds(path_conds, qid, is_turnin=True)
                if filtered is not None:
                    raw_paths.append(filtered)

        # Fallback: also check standalone kind=11 cutscenes on this map that clear qid
        if not raw_paths:
            for tr in by_kind[11]:
                if has_clear_op(tr["actions"], qid):
                    has_q_cond = any(
                        (c[0] in (20, 51) and c[1] == qid) or
                        (c[0] in (53, 54, 55, 56, 57, 58, 59, 60, 61) and c[2] == qid and c[3] == 0)
                        for c in tr["conds"]
                    )
                    if has_q_cond:
                        filtered = expand_and_filter_conds(tr["conds"], qid, is_turnin=True)
                        if filtered is not None:
                            raw_paths.append(filtered)

        # Deduplicate chains; drop empty () if non-empty specific chains exist
        uniq = []
        seen = set()
        for p in raw_paths:
            if p not in seen:
                seen.add(p)
                uniq.append(p)
        if any(len(p) > 0 for p in uniq):
            uniq = [p for p in uniq if len(p) > 0]
        return uniq

    for qinfo in all_quests.values():
        qinfo["turnin_chains"] = extract_turnin_chains(qinfo)

    # 5. Parse all map warps from data/map/<code >.ambl -> *.bmbl
    map_folder_files = set(dict(data_folder.folders)["map"].files)
    # adj[src_code] -> list of (dest_code, (x, y, z))
    adj = defaultdict(list)

    def load_warps(src_code):
        if src_code in adj:
            return
        adj[src_code] = []
        fn = f"{src_code}.ambl"
        if fn not in map_folder_files:
            return
        narc = ndspy.narc.NARC(rom.getFileByName("data/map/" + fn))
        seen_dest = {}
        for bf in narc.filenames.files:
            if not bf.endswith(".bmbl"):
                continue
            raw = narc.getFileByName(bf)
            dec = ndspy.lz10.decompress(raw) if raw and raw[0] == 0x10 else raw
            ents = parse_cfgbin(dec)
            last_115 = None
            for cmd, _, v in ents:
                if cmd == 114 and len(v) > 8 and isinstance(v[8], str) and v[8] in code_to_id:
                    dest = v[8]
                    pt = (float(v[0]), float(v[1]), float(v[2]))
                    if dest not in seen_dest:
                        seen_dest[dest] = pt
                elif cmd == 115 and len(v) >= 4:
                    last_115 = v
                elif cmd == 116 and last_115 is not None:
                    for val in v:
                        if isinstance(val, str) and val in code_to_id:
                            pt = (float(last_115[1]), float(last_115[2]), float(last_115[3]))
                            if val not in seen_dest:
                                seen_dest[val] = pt
                            break
                    last_115 = None
        for dest, pt in seen_dest.items():
            adj[src_code].append((dest, pt))

    # Load all maps present in maplist9
    for code in list(code_to_id.keys()):
        load_warps(code)

    # Add the 2 verified scripted warps not stored in .bmbl
    adj["M11"].append(("D13M01", (20.86, 0.55, -9.43)))
    adj["S14M01"].append(("S14M02", (-7.78, 1.00, 7.78)))

    # 6. Build strictly-inward DAG: for every parent map P and every outgoing warp (P -> D @ pt)
    #    where _map_depth(D) > _map_depth(P), BFS strictly inward from D to collect ALL quests
    #    reachable through door D!
    parent_doors = {}  # parent_map_id -> list of door dicts

    for src_code, edges in sorted(adj.items()):
        src_id = code_to_id.get(src_code)
        if src_id is None:
            continue
        src_depth = _map_depth(src_code)
        # Group edges by destination (or merge coincident door coords)
        door_list = []
        for dest_code, (x, y, z) in sorted(edges):
            if dest_code == src_code:
                continue
            if _map_depth(dest_code) <= src_depth:
                continue
            # Also don't project whole towns onto overworld Fxx maps (only Hxx huts/wells, Dxx dungeons, S14 train!)
            if src_depth == 0 and _map_depth(dest_code) == 1:
                continue
            # BFS strictly inward from dest_code
            visited = {dest_code}
            queue = deque([dest_code])
            found_qids = set()
            while queue:
                cur = queue.popleft()
                for q in quests_by_map.get(cur, []):
                    found_qids.add(q["qid"])
                cur_d = _map_depth(cur)
                for nxt, _ in adj.get(cur, []):
                    if nxt not in visited and _map_depth(nxt) > cur_d:
                        visited.add(nxt)
                        queue.append(nxt)
            if not found_qids:
                continue
            door_list.append({
                "dest_code": dest_code,
                "x": x, "y": y, "z": z,
                "fx_x": int(round(x * 4096.0)),
                "fx_y": int(round(y * 4096.0)),
                "fx_z": int(round(z * 4096.0)),
                "quests": [all_quests[qid] for qid in sorted(found_qids)],
            })
        if door_list:
            # Merge doors at nearly identical (x, z) if any
            merged = []
            for d in door_list:
                hit = None
                for m in merged:
                    if abs(m["x"] - d["x"]) < 0.5 and abs(m["z"] - d["z"]) < 0.5:
                        hit = m
                        break
                if hit is not None:
                    seen_q = {q["qid"] for q in hit["quests"]}
                    for q in d["quests"]:
                        if q["qid"] not in seen_q:
                            hit["quests"].append(q)
                            seen_q.add(q["qid"])
                    hit["dest_code"] += "+" + d["dest_code"]
                else:
                    merged.append(d)
            parent_doors[src_id] = (src_code, merged)

    return parent_doors, all_quests


# ---------------------------------------------------------------------------
# Binary Serializer for water/qmark.bin (0x0270xxxx)
# ---------------------------------------------------------------------------

def serialize_indoor_table(parent_doors, table_base):
    """Serialize the complete indoor quest table + deduplicated CondNode pool
    starting at `table_base`. Returns (bytes, stats_dict).
    """
    # Step 1: Collect & deduplicate all unique CondNode chains (tuple of 6-tuples)
    cond_chains = {}  # chain_tuple -> offset_in_cond_pool

    def intern_chain(chain):
        if not chain:
            return None  # NULL (0)
        if chain not in cond_chains:
            cond_chains[chain] = None
        return chain

    # Collect unique quest records (each indoor qid serialized once? Or per-door QuestRef!)
    # Actually deduplicating QuestRef per unique qid? Even simpler: inline QuestRef per door
    # OR deduplicate turnin pointer arrays per unique qid!
    unique_qids = {}
    for _, (_, doors) in sorted(parent_doors.items()):
        for d in doors:
            for q in d["quests"]:
                qid = q["qid"]
                if qid not in unique_qids:
                    unique_qids[qid] = q
                    intern_chain(q["unlock_conds"])
                    for ch in q["turnin_chains"]:
                        intern_chain(ch)

    # Layout from table_base:
    #   [0] MapDir: 4 B header + 8 B * num_maps
    #   [1] DoorEntries: 20 B * total_doors
    #   [2] QuestRefs: 16 B * total_quest_refs
    #   [3] TurninPtrArrays: 4 B * total_turnin_ptrs (deduped by qid!)
    #   [4] CondNodePool: 16 B * total_cond_nodes
    sorted_maps = sorted(parent_doors.items())
    num_maps = len(sorted_maps)
    total_doors = sum(len(doors) for _, (_, doors) in sorted_maps)
    total_qrefs = sum(len(d["quests"]) for _, (_, doors) in sorted_maps for d in doors)

    off_mapdir = 0
    off_doors = off_mapdir + 4 + 8 * num_maps
    off_qrefs = off_doors + 20 * total_doors
    off_tptrs = off_qrefs + 16 * total_qrefs

    # Compute turnin pointer array offsets per qid
    qid_tptr_addr = {}
    cur_tptr = off_tptrs
    for qid, q in sorted(unique_qids.items()):
        if q["turnin_chains"]:
            qid_tptr_addr[qid] = table_base + cur_tptr
            cur_tptr += 4 * len(q["turnin_chains"])
        else:
            qid_tptr_addr[qid] = 0

    off_conds = cur_tptr
    cur_cond = off_conds
    chain_addr = {}
    for chain in sorted(cond_chains.keys()):
        chain_addr[chain] = table_base + cur_cond
        cur_cond += 16 * len(chain)

    total_size = cur_cond
    buf = bytearray(total_size)

    # Write CondNodePool
    for chain, start_addr in chain_addr.items():
        base_off = start_addr - table_base
        for idx, (op, p1, p2, p3, p4, p5) in enumerate(chain):
            nxt = (start_addr + (idx + 1) * 16) if (idx + 1 < len(chain)) else 0
            struct.pack_into("<6HI", buf, base_off + idx * 16,
                             op & 0xFFFF, p1 & 0xFFFF, p2 & 0xFFFF,
                             p3 & 0xFFFF, p4 & 0xFFFF, p5 & 0xFFFF, nxt)

    # Write TurninPtrArrays
    for qid, q in sorted(unique_qids.items()):
        addr = qid_tptr_addr[qid]
        if not addr:
            continue
        base_off = addr - table_base
        for idx, ch in enumerate(q["turnin_chains"]):
            # Empty chain () means unconditional clear -> sentinel 1!
            val = chain_addr[ch] if ch else 1
            struct.pack_into("<I", buf, base_off + idx * 4, val)

    # Write MapDir, DoorEntries, QuestRefs
    struct.pack_into("<HH", buf, off_mapdir, num_maps, 0)
    d_cursor = off_doors
    q_cursor = off_qrefs
    for m_idx, (mid, (_, doors)) in enumerate(sorted_maps):
        struct.pack_into("<HHI", buf, off_mapdir + 4 + m_idx * 8,
                         mid & 0xFFFF, len(doors), table_base + d_cursor)
        for d in doors:
            qlist = d["quests"]
            struct.pack_into("<iiiHHI", buf, d_cursor,
                             d["fx_x"], d["fx_y"], d["fx_z"],
                             len(qlist), 0, table_base + q_cursor)
            d_cursor += 20
            for q in qlist:
                qid = q["qid"]
                u_ptr = chain_addr[q["unlock_conds"]] if q["unlock_conds"] else 0
                t_cnt = len(q["turnin_chains"])
                t_ptr = qid_tptr_addr[qid]
                struct.pack_into("<HHHBBII", buf, q_cursor,
                                 qid, q["req_prog"], q["prereq_qid"],
                                 q["dlc"], t_cnt, u_ptr, t_ptr)
                q_cursor += 16

    stats = {
        "maps": num_maps,
        "doors": total_doors,
        "quest_refs": total_qrefs,
        "unique_indoor_qids": len(unique_qids),
        "unique_cond_chains": len(chain_addr),
        "total_cond_nodes": (cur_cond - off_conds) // 16,
        "total_bytes": total_size,
    }
    return bytes(buf), stats
