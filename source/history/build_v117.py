# Historical Water’s Edition patch source. See README.md in this directory.
"""v117: Fix Battle Records/Bestiary 3D Party Palette Wipe, Inn Guest Hair Overflow,
Bookshelf Rebalance/Re-read/Text Sync, and Collision-Free Top-Right World Map Badges.

1) 3D Palette Pool Party-Protection Fix (`SET_PLTT_STATE_V114` at 0x027cb480):
   - Clamp `POOL_FREE_RANGE` upper bound to `<= 0xD590` (permanent 6-party boundary
     `[FieldMgr + 0x2ad4]`), so `OV17_FAC_EXIT_V114` (Battle Records/Bestiary/Wardrobe)
     and `OV03_MENU_EXIT_V114` (Equipment/Menus) NEVER wipe `[0xD590..0x10000)` (all 6
     party members + persistent UI/font/speech bubbles) when `GetPlttState` happened to
     snapshot `desc[13]` (`0xF9B0`), while still freeing 100% of transient `< 0xD590`
     palettes with zero Observatory/Starflight Express leak.
2) Stornway Inn `reputation58` `rem()` Overflow Fix + Existing-Guest Sanitizer:
   - Patch all 13 inlined `cmpls r?, #0x40000000` -> `#0x80000000` in `water/qmark.bin`
     (`0x0278534c..0x02785f88`), fixing `p[47]` hair color, `roll`, and `birth_month`
     for all `h >= 0x80000000`.
   - `sanitize_inn_guests_v117()` inside `qmark117.c` repairs any pre-v117 `0x58D9`
     guest in RAM with `p[47] >= 10` or invalid birth month on load (no `.dsv` mutation).
3) World Map (`Y`) Crisp Top-Right Quest Count Badges (`qmark117.c` / `qmark_v117.py`):
   - Move `!1..!9` tiles from `0x06602C20` (`0x161`, collided with `obj_mm.NCGR` map
     name bar) to verified-free `0x06603900` (`0x1C8..0x1EB`, all-zero in BOTH Minimap
     and World Map modes).
   - Place crisp rounded dark count pill + bold white digit on the TOP-RIGHT
     (`x=9..15, y=0..8`) of every World Map `!` icon, uploaded unconditionally.
4) Bookshelf Recipe Rebalance (`recipes_v117.py` + `v69` Table Sync + `ov17` Check + FR/EN Texts):
   - Reclassify Coffinwell Red Door (`1302`) to `T13` (Ultimate Key); zero early recipes
     behind locked doors, zero late T5..T14 recipes, 100% bijective & slot-preserving
     across all 50 story shelves in all 5 languages (`htana{C,D,H,M,S}.gp2`).
   - Update FR & EN `v[5]` bookshelf descriptions on all 26 modified shelves using
     official vanilla `itemname_{fr,en}.nat` item names and native grammar flags.
   - Re-sync `v69` overhead parchment recipe table (`0x02789180..0x0278951A`, 922 B).
   - Hook `ov17:0x021ac734` and `ov17:0x021ac848` (`bl 0x0206dfc0` -> `CHECK_SHELF_COMPLETE_V117`
     at `0x027cb6f0`) to check Alchenomicon (`gs + 0x7ac4`) directly so modified shelves
     remain readable and teach missing recipes idempotently even on existing saves.
"""
from build_v116 import (
    ROOT, TARGET, original, ORIGINAL_SHA, Reader, pack32, stream, STAGE,
    worker, safe_dir, stats, sha, read, write, U, MARK, fetch, asm,
    resident, SEC8_BASE, WORLDMAP_RELAY_V116, V116_SEC8_END, LOADED_FLAG_ADDR,
    PHASE0_TRAMP_ADDR,
)
from build_v114 import SET_PLTT_STATE_V114, STB_TEARDOWN_V114, POOL_FREE_RANGE, POOL_MODE
from build_v101 import compact101, pad
from extract_skill_text import archive
from party6_indoor_quests import parse_cfgbin
from recipes_v117 import (
    SHOP_TIER, SHELF_TIER, SHELF_OVERRIDES,
    load_itemnames, build_shelf_v5_text, verify_overrides,
)
from qmark_v117 import V117_BASE, V117_LIMIT, QMARK_BASE, build_v117_blob
from pathlib import Path
import gc
import os
import struct
import ndspy.rom

V116 = 'f6ff7e25ee207f4fa720764c7ae843dc67ce41d0c5a629dc8ddb69cb91def11b'
OUT = safe_dir(STAGE / 'v117')
QA = safe_dir(STAGE / 'qa' / 'v117')
CANDIDATE = OUT / TARGET.name
MANIFEST = OUT / 'candidate.json'
REPORT = ROOT / 'build/party6/v117_release'
PREV = ROOT / 'build/rollback/Dragon Quest IX - Water Mod v116.nds'
PRIOR = ROOT / 'build/party6/v116_release/manifest.json'
SOURCES = [
    'build_v117.py', 'recipes_v117.py', 'qmark_v117.py', 'qmark117.c',
    'qmark_v116.py', 'build_v116.py', 'build_v115.py', 'build_v114.py',
]

CHECK_SHELF_COMPLETE_V117 = V116_SEC8_END   # 0x027CB6F0
V117_SEC8_END             = 0x027CB7F0      # 256 B (216 B helper + headroom)
PARTY_ARENA_CEILING       = 0xD590          # FieldMgr + 0x2ad4 in 8 MiB 6-party mode

V69_TABLE_VA              = 0x02789180
V69_TABLE_SIZE            = 922
V69_SHELF_VA              = 0x02784240

REP58_REM_SITES = (
    0x0278534C, 0x02785864, 0x02785918, 0x02785964, 0x027859E8,
    0x02785B50, 0x02785BA4, 0x02785C64, 0x02785D58, 0x02785D9C,
    0x02785DF4, 0x02785E8C, 0x02785F88,
)


def patch_htana_bin_v117(raw_bin, overrides, lang, recipes, itemnames):
    """Rebuild an unpacked htana*_xx.bin with updated tag-102 recipe IDs (all 5 langs)
    and compactly updated FR/EN `v[5]` descriptions for modified shelves."""
    entry_count, str_off, str_sz, _ = struct.unpack_from('<4I', raw_bin, 0)
    old_pool = raw_bin[str_off : str_off + str_sz]

    def get_old_str(off):
        if off == 0xFFFFFFFF:
            return None
        end = old_pool.index(0, off)
        return old_pool[off:end].decode('ascii')

    # Rebuild entries + compact deduplicated string pool
    new_pool = bytearray()
    str_cache = {}
    str_cnt = 0

    def intern_str(s):
        nonlocal str_cnt
        if s is None:
            return 0xFFFFFFFF
        if s in str_cache:
            return str_cache[s]
        off = len(new_pool)
        new_pool.extend(s.encode('ascii') + b'\x00')
        str_cache[s] = off
        str_cnt += 1
        return off

    out_entries = bytearray(raw_bin[:str_off])
    pos = 16
    hit = set()
    for _ in range(entry_count):
        cmd, n = struct.unpack_from('<HB', raw_bin, pos)
        tpos = pos + 3
        tlen = (n + 3) // 4
        tbytes = raw_bin[tpos : tpos + tlen]
        vstart = tpos + tlen
        if vstart & 3:
            vstart = (vstart + 3) & ~3
        vals = list(struct.unpack_from(f'<{n}I', raw_bin, vstart))
        types = [(tbytes[j // 4] >> (2 * (j % 4))) & 3 for j in range(n)]

        is_mod = False
        new_rids = None
        if cmd == 102 and n > 7:
            m = struct.unpack('<i', struct.pack('<I', vals[0]))[0]
            s = struct.unpack('<i', struct.pack('<I', vals[1]))[0]
            kind = struct.unpack('<i', struct.pack('<I', vals[2]))[0]
            if kind == 1 and (m, s) in overrides:
                is_mod = True
                new_rids = overrides[(m, s)]
                assert len(new_rids) == n - 7, ((m, s), len(new_rids), n - 7)
                hit.add((m, s))

        # Re-intern every string field (type == 0) in order, updating v[5] for FR/EN modified shelves
        for j in range(n):
            if types[j] == 0:
                sval = get_old_str(vals[j])
                if is_mod and j == 5 and lang in ('fr', 'en') and sval is not None:
                    sval = build_shelf_v5_text(sval, new_rids, recipes, itemnames, lang)
                vals[j] = intern_str(sval)

        if is_mod:
            for idx, rid in enumerate(new_rids):
                vals[7 + idx] = rid & 0xFFFFFFFF

        struct.pack_into(f'<{n}I', out_entries, vstart, *vals)
        pos = vstart + 4 * n

    # Pad string pool to 16-byte file boundary with 0xFF (exact Level-5 cfg.bin convention)
    new_str_sz = len(new_pool)
    struct.pack_into('<4I', out_entries, 0, entry_count, str_off, new_str_sz, str_cnt)
    body = bytes(out_entries) + bytes(new_pool)
    rem = len(body) & 15
    if rem:
        body += b'\xff' * (16 - rem)
    return body, hit


def repack_htana_gp2_v117(orig_gp, overrides, recipes, itemnames):
    """Repack a vanilla htana*.gp2 archive with updated recipe IDs (all 5 langs)
    and updated FR/EN v[5] book descriptions."""
    codec, members = archive(orig_gp)
    assert codec == 0 and len(members) == 5
    start = struct.unpack_from('<H', orig_gp, 10)[0] * 4
    prefix = bytearray(orig_gp[:start])
    body = bytearray()
    hits_per_lang = []
    expected_members = []
    for i, (name, raw_bin) in enumerate(members):
        lang = name.rsplit('_', 1)[1].split('.')[0]
        assert lang in ('it', 'fr', 'en', 'de', 'es'), name
        a, b = struct.unpack_from('<II', prefix, 28 + 12 * i)
        patched, hit = patch_htana_bin_v117(raw_bin, overrides, lang, recipes, itemnames)
        hits_per_lang.append(hit)
        expected_members.append((name, patched))
        if hit:
            chunk = compact101(patched)
        else:
            pos = start + 4 * (a & 0xFFFFFF)
            chunk = orig_gp[pos : pos + (b & 0xFFFFFF)]
        struct.pack_into(
            '<II', prefix, 28 + 12 * i,
            (a & 0xFF000000) | (len(body) // 4),
            (b & 0xFF000000) | len(chunk),
        )
        body.extend(pad(chunk))
    assert all(h == hits_per_lang[0] for h in hits_per_lang[1:])
    struct.pack_into('<I', prefix, 16, len(body) // 4)
    out = bytes(prefix + body)
    c2, m2 = archive(out)
    assert c2 == 0 and len(m2) == 5
    for (n1, d1), (n2, d2) in zip(expected_members, m2):
        assert n1 == n2 and d1 == d2, n1
    return out, hits_per_lang[0]


def build_v69_shelf_table(orig_rom, patched_htana_gps):
    """Recompute the exact 922-byte v69 parchment-icon recipe table (0x02789180)
    in the exact shelf order used by party6_books.shelves()."""
    from build_v69 import payload as v69_payload
    maps = {v[0]: v[4] for k, _, v in parse_cfgbin(orig_rom.getFileByName('data/map/maplist9.bin')) if k == 103}
    books = {}
    for ch in 'CDHMRSX':
        gp = patched_htana_gps.get(ch) or orig_rom.getFileByName(f'data/scenario/htana{ch}.gp2')
        members = dict(archive(gp)[1])
        def table(lang):
            return {
                (v[0], v[1]): tuple(v[7:])
                for k, _, v in parse_cfgbin(members[f'htana{ch}_{lang}.bin'])
                if k == 102 and v[2] == 1 and len(v) > 7
            }
        assert table('fr') == table('en') == table('it') == table('de') == table('es')
        books.update(table('fr'))
    assert len(books) == 58
    records = []
    for mid in sorted({k[0] for k in books}):
        for (m, key), rids in books.items():
            if m == mid:
                records.append(dict(map=m, code=maps[mid], shelf=key, recipes=rids))
    assert len(records) == 58
    tbl = v69_payload(records)
    assert len(tbl) == V69_TABLE_SIZE, len(tbl)
    return tbl, records


def build_set_pltt_state_v117():
    """Clamped SET_PLTT_STATE_V114 (0x027cb480..0x027cb500):
    Never frees logical leases >= 0xD590 (all 6 party members + permanent HUD/UI/font)."""
    blob = asm(
        f"""
        ldr r2, [r0]
        ldr r1, =0x0207dfb8
        cmp lr, r1
        beq 0x020bb940
        ldr r1, =0x023dc000
        sub r1, lr, r1
        cmp r1, #0x2000
        blo 0x020bb940
        push {{r0, r2, lr}}
        bl {POOL_MODE}
        cmp r0, #8
        pop {{r0, r2, lr}}
        bne 0x020bb940
        ldr r1, [r0, #4]
        cmp r1, #0x10000
        bhi sps_exit
        ldr r3, =0x{PARTY_ARENA_CEILING:04X}
        cmp r1, r3
        movhi r1, r3
        cmp r1, r2
        bls sps_exit
        push {{r0, r2, lr}}
        mov r0, r2
        sub r1, r1, r2
        bl {POOL_FREE_RANGE}
        pop {{r0, r2, lr}}
      sps_exit:
        b 0x020bb940
        .ltorg
        """,
        SET_PLTT_STATE_V114,
    )
    assert SET_PLTT_STATE_V114 + len(blob) <= STB_TEARDOWN_V114, len(blob)
    return blob


def build_check_shelf_complete_v117():
    """Alchenomicon-backed bookshelf completion check (0x027cb6f0), hooked from
    ov17:0x021ac734 (text choice) and ov17:0x021ac848 (recipe learning gate).
    Returns 1 iff ALL recipes on shelf [r4+0xc] are already known/made in gs+0x7ac4;
    returns 0 if ANY recipe is unlearned so modified shelves remain readable."""
    blob = asm(
        """
        push {r4, r5, r6, r7, r8, lr}
        ldr r5, [r4, #0xc]
        cmp r5, #0
        beq fallback
        ldrb r6, [r5, #0x16]
        cmp r6, #0
        beq fallback
        ldr r7, [r5, #0xc]
        cmp r7, #0
        beq fallback
        ldr r3, =0x0200f3a0
        ldr r3, [r3]
        cmp r3, #0
        beq fallback
        sub sp, sp, #64
        mov r1, #64
        mov r2, #0
      zero_bm:
        subs r1, r1, #4
        str r2, [sp, r1]
        bne zero_bm
        add r3, r3, #0x7800
        add r3, r3, #0x2c4
        mov r2, #1
        ldr r8, =471
      fill_bm:
        ldrh r1, [r3], #2
        tst r1, #3
        beq next_alch
        mov r1, r1, lsr #2
        cmp r1, #512
        bhs next_alch
        mov r0, r1, lsr #3
        and r1, r1, #7
        ldrb r4, [sp, r0]
        orr r4, r4, r2, lsl r1
        strb r4, [sp, r0]
      next_alch:
        subs r8, r8, #1
        bne fill_bm
        mov r0, #1
      check_rid:
        ldrh r1, [r7], #2
        cmp r1, #512
        bhs next_rid
        ldrb r3, [sp, r1, lsr #3]
        and r1, r1, #7
        tst r3, r2, lsl r1
        moveq r0, #0
        beq done_bm
      next_rid:
        subs r6, r6, #1
        bne check_rid
      done_bm:
        add sp, sp, #64
        pop {r4, r5, r6, r7, r8, pc}
      fallback:
        pop {r4, r5, r6, r7, r8, lr}
        b 0x0206dfc0
        .ltorg
        """,
        CHECK_SHELF_COMPLETE_V117,
    )
    assert CHECK_SHELF_COMPLETE_V117 + len(blob) <= V117_SEC8_END, len(blob)
    return blob


def edits(source):
    assert sha(source) == V116 and sha(original()) == ORIGINAL_SHA

    # 1) Build v117 qmark117 blob from src_rom, then immediately release src_rom to keep RAM low
    src_rom = ndspy.rom.NintendoDSRom.fromFile(str(source))
    v117_blob, syms, _, v117_qstats = build_v117_blob(src_rom, V117_BASE)
    del src_rom
    gc.collect()
    refresh_va = syms['refresh_cache_v116']
    phase0_va = syms['get_phase0_count_v116']
    worldmap_va = syms['draw_worldmap_v116']

    # 2) Build v117 htana{C,D,H,M,S}.gp2 directly from VANILLA ROM (bijective + FR/EN v[5] text sync)
    orig_rom = ndspy.rom.NintendoDSRom.fromFile(str(original()))
    _, r_members = archive(orig_rom.getFileByName('data/bin/recipe.gp2'))
    recipes = {v[0]: v[1] for k, _, v in parse_cfgbin(dict(r_members)['recipe_fr.bin']) if k == 103}
    item_shop_tier = {}
    for k, _, v in parse_cfgbin(orig_rom.getFileByName('data/bin/menu/shopdata1.bin')):
        if k == 103:
            t = SHOP_TIER[v[0]]
            for x in v[2:]:
                if x > 0:
                    item_shop_tier[x] = min(item_shop_tier.get(x, 99), t)
    itemnames = load_itemnames(orig_rom.getFileByName('data/prm/itemname.gp2'))

    orig_shelves = {}
    for ch in 'CDHMRSX':
        _, mems = archive(orig_rom.getFileByName(f'data/scenario/htana{ch}.gp2'))
        orig_shelves.update(
            {(v[0], v[1]): list(v[7:]) for k, _, v in parse_cfgbin(dict(mems)[f'htana{ch}_fr.bin'])
             if k == 102 and v[2] == 1 and len(v) > 7}
        )
    verify_overrides(orig_shelves, recipes, item_shop_tier)

    patched_gps = {}
    all_hits = set()
    for ch in 'CDHMS':
        orig_gp = orig_rom.getFileByName(f'data/scenario/htana{ch}.gp2')
        out_gp, hit = repack_htana_gp2_v117(orig_gp, SHELF_OVERRIDES, recipes, itemnames)
        assert hit, ch
        all_hits |= hit
        patched_gps[ch] = out_gp
    assert all_hits == set(SHELF_OVERRIDES), (all_hits ^ set(SHELF_OVERRIDES))

    new_v69_table, shelf_records = build_v69_shelf_table(orig_rom, patched_gps)
    del orig_rom
    gc.collect()
    new_sps = build_set_pltt_state_v117()
    new_shelf_chk = build_check_shelf_complete_v117()

    changes = []
    with source.open('rb') as f:
        r = Reader(f)
        sec8_pos, sec8_block = resident(f, r)
        qmark_lo, qmark_hi = r.spans[r.fs.idOf(MARK)]
        assert qmark_hi - qmark_lo == 0x30000
        assert fetch(f, qmark_lo + 0xFFFC, 4) == pack32(0x514D3650)
        assert fetch(f, qmark_hi - 4, 4) == pack32(0x64000000)

        sec8_rel = sec8_pos - SEC8_BASE
        qm_rel = qmark_lo - QMARK_BASE

        def put(at, old, new, desc):
            got = fetch(f, at, len(old))
            assert got == old and len(new) == len(old) > 0, (
                desc, hex(at), got[:16].hex(), old[:16].hex()
            )
            if old != new:
                changes.append((at, len(old), new))

        # 1. Replace SET_PLTT_STATE_V114 (0x027cb480..0x027cb500) with 0xD590-clamped version
        sps_slot_len = STB_TEARDOWN_V114 - SET_PLTT_STATE_V114
        old_sps = sec8_block[SET_PLTT_STATE_V114 - SEC8_BASE : STB_TEARDOWN_V114 - SEC8_BASE]
        put(sec8_rel + SET_PLTT_STATE_V114, old_sps, new_sps.ljust(sps_slot_len, b'\x00'), 'SET_PLTT_STATE_V117')

        # 2. Patch all 13 reputation58 rem() sites: cmpls r?, #0x40000000 -> #0x80000000
        for va in REP58_REM_SITES:
            old_w = struct.unpack('<I', fetch(f, qm_rel + va, 4))[0]
            assert (old_w & 0xFFF0FFFF) == 0x93500101, (hex(va), hex(old_w))
            new_w = (old_w & 0xFFFFFF00) | 0x02
            put(qm_rel + va, pack32(old_w), pack32(new_w), f'reputation58 rem @ {hex(va)}')

        # 3. Sync v69 parchment-icon recipe table (0x02789180..0x0278951A, 922 B)
        shelf_raw = fetch(f, qm_rel + V69_SHELF_VA, 58 * 16)
        shelf_keys = [struct.unpack_from('<HH', shelf_raw, 16 * i) for i in range(58)]
        assert [(e['map'], e['shelf']) for e in shelf_records] == shelf_keys, 'SHELF order mismatch'
        assert fetch(f, qm_rel + V69_TABLE_VA + V69_TABLE_SIZE, V117_BASE - (V69_TABLE_VA + V69_TABLE_SIZE)) == bytes(V117_BASE - (V69_TABLE_VA + V69_TABLE_SIZE))
        old_v69_table = fetch(f, qm_rel + V69_TABLE_VA, V69_TABLE_SIZE)
        put(qm_rel + V69_TABLE_VA, old_v69_table, new_v69_table, 'v69 parchment shelf table sync')

        # 4. Replace v116 unified quest/worldmap blob at 0x02789520..0x0278F000
        qwin_len = V117_LIMIT - V117_BASE
        old_qwin = fetch(f, qm_rel + V117_BASE, qwin_len)
        new_qwin = v117_blob.ljust(qwin_len, b'\x00')
        put(qm_rel + V117_BASE, old_qwin, new_qwin, 'v117 qmark blob (top-right badges + guest sanitizer)')

        # Update REFRESH_CACHE redirect + Phase-0 trampoline (0x027803A0) & WORLDMAP_RELAY_V116 (0x027CB6C0)
        old_rc_head = fetch(f, qm_rel + 0x027803A0, 20)
        new_rc_head = asm(
            f"""
            b 0x{refresh_va:08X}
            push {{r0, r1, r2, r3, ip, lr}}
            bl 0x{phase0_va:08X}
            mov r5, r0
            pop {{r0, r1, r2, r3, ip, pc}}
            """,
            0x027803A0,
        )
        assert len(new_rc_head) == 20
        put(qm_rel + 0x027803A0, old_rc_head, new_rc_head, 'REFRESH_CACHE redirect v117')

        wm_slot_len = V116_SEC8_END - WORLDMAP_RELAY_V116
        old_wm_relay = sec8_block[WORLDMAP_RELAY_V116 - SEC8_BASE : V116_SEC8_END - SEC8_BASE]
        new_wm_relay = asm(
            f"""
            ldr r0, =0x{LOADED_FLAG_ADDR:08X}
            ldr r0, [r0]
            cmp r0, #0
            beq wm_done
            mov r0, r10
            mov r1, r11
            bl 0x{worldmap_va:08X}
          wm_done:
            add sp, sp, #0x40
            pop {{r3, r4, r5, r6, r7, r8, r9, r10, r11, pc}}
            .ltorg
            """,
            WORLDMAP_RELAY_V116,
        )
        assert len(new_wm_relay) <= wm_slot_len
        put(sec8_rel + WORLDMAP_RELAY_V116, old_wm_relay, new_wm_relay.ljust(wm_slot_len, b'\x00'), 'WORLDMAP_RELAY_V117')

        # 5. Place CHECK_SHELF_COMPLETE_V117 (0x027CB6F0) + hook ov17:0x021ac734 and 0x021ac848
        assert not any(sec8_block[CHECK_SHELF_COMPLETE_V117 - SEC8_BASE : V117_SEC8_END - SEC8_BASE])
        put(sec8_rel + CHECK_SHELF_COMPLETE_V117, bytes(len(new_shelf_chk)), new_shelf_chk, 'CHECK_SHELF_COMPLETE_V117')

        ov17_tbl = U(r.head, 0x50) + 32 * 17
        inf17 = struct.unpack('<8I', fetch(f, ov17_tbl, 32))
        lo17, hi17 = r.spans[inf17[6]]
        assert hi17 - lo17 == inf17[2] == inf17[7]
        ov17_rel = lo17 - inf17[1]
        for site in (0x021AC734, 0x021AC848):
            put(
                ov17_rel + site,
                asm('bl 0x0206dfc0', site),
                asm(f'bl 0x{CHECK_SHELF_COMPLETE_V117:08X}', site),
                f'ov17 bookshelf Alchenomicon check @ {hex(site)}',
            )

        # 6. Write repacked htana{C,D,H,M,S}.gp2 (recipes + FR/EN v[5] book texts) within existing ROM spans
        htana_sizes = {}
        for ch in 'CDHMS':
            fn = f'data/scenario/htana{ch}.gp2'
            fid = r.fs.idOf(fn)
            lo, hi = r.spans[fid]
            next_lo = min(a for a, b in r.spans if a >= hi)
            out_gp = patched_gps[ch]
            room = max(hi - lo, len(out_gp))
            assert lo + room <= next_lo, (fn, len(out_gp), next_lo - lo)
            orig_slice = fetch(f, lo, room)
            assert orig_slice[hi - lo :] == b'\xff' * (room - (hi - lo))
            put(lo, orig_slice, out_gp.ljust(room, b'\xff'), fn)
            if (hi - lo) != len(out_gp):
                put(r.t + 8 * fid + 4, pack32(hi), pack32(lo + len(out_gp)), f'{fn} FAT end')
            htana_sizes[fn] = dict(old=hi - lo, new=len(out_gp), max=next_lo - lo)

    changes.sort()
    assert all(a + n <= b for (a, n, _), (b, _, _) in zip(changes, changes[1:]))
    extra = dict(
        qmark_v117=v117_qstats,
        modified_shelves=len(all_hits),
        rep58_rem_sites=len(REP58_REM_SITES),
        check_shelf_va=hex(CHECK_SHELF_COMPLETE_V117),
        check_shelf_bytes=len(new_shelf_chk),
        set_pltt_state_bytes=len(new_sps),
        htana_sizes=htana_sizes,
    )
    return changes, syms, extra
