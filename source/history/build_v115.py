# Historical Water’s Edition patch source. See README.md in this directory.
"""v115.
1) Fix battle soft-lock / ARM9 code corruption when monsters summon/call backup/transform
   (`monster_form` at 0x027b6948 clobbered 3rd arg r2=RNG_CTX with 0x02048944).
2) Fix `SAFE_DMA_PLTT_V114` blocked-DMA return token (`0` -> `-1` at 0x027cb5e8).
3) Fix blank Line-2 target name on lower battle cards when targeting allies 5 & 6
   (233/234/206) in overlay0 (`0x02180e28..0x02180f04` + `CARD_TGT_LOAD_V115`).
4) Sync Bestiary `data/prm/mons_info2.nat` with `data/prm/mon_btldata.nat`
   (11 Metal Slime EXP rows + 103 regional alchemy drop rows; all 438 rows match).
5) Advance incoherent late alchemy recipes onto earlier story bookshelves across
   `data/scenario/htana{C,D,H,M,S}.gp2` (all 5 languages, strictly bijective,
   slot-count preserving, `water/qmark.bin` unchanged).
"""
from build_v114 import *
from build_v101 import compact101, pad
from extract_skill_text import archive
from party6_indoor_quests import parse_cfgbin
import ndspy.codeCompression
from recipes_v115 import SHOP_TIER, SHELF_TIER, SHELF_OVERRIDES, verify_overrides

V114 = 'd1157a450f40d9b2fed7b01f34c890edde09c877b7f613961c20cc8d5f0f936d'
OUT = safe_dir(STAGE / 'v115')
QA = safe_dir(STAGE / 'qa' / 'v115')
CANDIDATE = OUT / TARGET.name
MANIFEST = OUT / 'candidate.json'
REPORT = ROOT / 'build/party6/v115_release'
PREV = ROOT / 'build/rollback/Dragon Quest IX - Water Mod v114.nds'
PRIOR = ROOT / 'build/party6/v114_release/manifest.json'
SOURCES = ['build_v115.py', 'recipes_v115.py', 'build_v114.py', 'build_v101.py', 'build_v82.py']

MON_INFO2 = 'data/prm/mons_info2.nat'
CARD_TGT_LOAD_V115     = 0x027cb600
VFX_SPAWN_GUARD_V115   = 0x027cb640
VFX_CLEAR_GUARD_V115   = 0x027cb660
VFX_VIS_SET_GUARD_V115 = 0x027cb680
VFX_VIS_CLR_GUARD_V115 = 0x027cb6a0
V115_CODE_END          = 0x027cb6c0
OV0_V107_CACHE_END = 0x125000 + 243 * 512  # 0x143600 (v107 cached ROM sectors)


def patch_htana_bin(data, overrides):
    """Replace tag-102 bookshelf recipe IDs in-place inside an unpacked htana*_xx.bin."""
    buf = bytearray(data)
    entry_count, str_off, str_sz, str_cnt = struct.unpack_from('<4I', data, 0)
    pos = 16
    hit = set()
    for _ in range(entry_count):
        cmd, n = struct.unpack_from('<HB', data, pos)
        pos += 3
        pos += (n + 3) // 4
        if pos & 3:
            pos = (pos + 3) & ~3
        vstart = pos
        pos += 4 * n
        if cmd == 102 and n > 7:
            m, s, kind = struct.unpack_from('<iii', data, vstart)
            if kind == 1 and (m, s) in overrides:
                new_rids = overrides[(m, s)]
                assert len(new_rids) == n - 7, ((m, s), len(new_rids), n - 7)
                for idx, rid in enumerate(new_rids):
                    struct.pack_into('<i', buf, vstart + 4 * (7 + idx), rid)
                hit.add((m, s))
    return bytes(buf), hit


def repack_htana_gp2(gp, overrides):
    """Repack all 5 language .bin members of an htana*.gp2 archive with exact overrides."""
    codec, members = archive(gp)
    assert codec == 0 and len(members) == 5
    start = struct.unpack_from('<H', gp, 10)[0] * 4
    prefix = bytearray(gp[:start])
    body = bytearray()
    hits_per_lang = []
    for i, (name, raw_bin) in enumerate(members):
        a, b = struct.unpack_from('<II', prefix, 28 + 12 * i)
        patched, hit = patch_htana_bin(raw_bin, overrides)
        hits_per_lang.append(hit)
        if hit:
            chunk = compact101(patched)
        else:
            pos = start + 4 * (a & 0xffffff)
            chunk = gp[pos : pos + (b & 0xffffff)]
        struct.pack_into(
            '<II',
            prefix,
            28 + 12 * i,
            (a & 0xff000000) | (len(body) // 4),
            (b & 0xff000000) | len(chunk),
        )
        body.extend(pad(chunk))
    assert all(h == hits_per_lang[0] for h in hits_per_lang[1:])
    struct.pack_into('<I', prefix, 16, len(body) // 4)
    out = bytes(prefix + body)
    c2, m2 = archive(out)
    assert c2 == 0 and len(m2) == 5
    for (n1, d1), (n2, d2) in zip(members, m2):
        assert n1 == n2
        exp, _ = patch_htana_bin(d1, overrides)
        assert d2 == exp
    return out, hits_per_lang[0]


def edits(source):
    assert sha(source) == V114 and sha(original()) == ORIGINAL_SHA
    changes = []
    stats_out = {}
    with source.open('rb') as f:
        r = Reader(f)
        pos, block = resident(f, r)

        def put(at, old, new):
            got = fetch(f, at, len(old))
            assert got == old and old != new and len(new) == len(old) > 0, (
                hex(at), got.hex(), old.hex()
            )
            changes.append((at, len(old), new))

        def hook(file_minus_ram, ram_addr, old_ins, new_ins):
            put(file_minus_ram + ram_addr, asm(old_ins, ram_addr), asm(new_ins, ram_addr))

        sec8_rel = pos - SEC8_BASE

        # --- Part A: Fix monster_form (0x027b6948) r2=RNG_CTX clobber ---
        # dual79.c declared monster_form(obj, rec) without 3rd arg r2=rng_ctx, so
        # Clang loaded 0x02048944 into r2 and called blx r2; 0x02048944 -> 0x02074398
        # then wrote the 64-bit PRNG state onto live ARM9 code at 0x02048944..0x0204894b!
        hook(sec8_rel, 0x027b694c, 'ldr r2, [pc, #0xe8]', 'nop')
        hook(sec8_rel, 0x027b6958, 'blx r2', 'bl 0x02048944')

        # --- Part B: Fix SAFE_DMA_PLTT_V114 blocked return token (0 -> -1) ---
        hook(sec8_rel, 0x027cb5e8, 'mov r0, #0', 'mvn r0, #0')

        # --- Part C: Fix Battle Card Line-2 Target Name for allies 233/234/206 ---
        # --- Part F: Guard StatusVfxMgr (12 slots: 0..3 + 192..199) against 233/234/206 heap overflow ---
        assert not any(block[CARD_TGT_LOAD_V115 - SEC8_BASE : V115_CODE_END - SEC8_BASE])
        tgt_stub = asm(
            """
            ldrsb r6, [r9, #0x2e]
            cmn r6, #23
            moveq r6, #233
            cmn r6, #22
            moveq r6, #234
            cmn r6, #50
            moveq r6, #206
            b 0x02180e2c
            """,
            CARD_TGT_LOAD_V115,
        )
        assert CARD_TGT_LOAD_V115 + len(tgt_stub) <= VFX_SPAWN_GUARD_V115
        put(pos + CARD_TGT_LOAD_V115 - SEC8_BASE, bytes(len(tgt_stub)), tgt_stub)

        arm_off, _, arm_ram, _ = struct.unpack_from('<4I', r.head, 32)
        arm_rel = arm_off - arm_ram
        vfx_guards = [
            (VFX_SPAWN_GUARD_V115,   VFX_CLEAR_GUARD_V115,   0x020d6fac, 'push {r4, r5, r6, r7, r8, r9, lr}'),
            (VFX_CLEAR_GUARD_V115,   VFX_VIS_SET_GUARD_V115, 0x020d7344, 'push {r4, r5, r6, lr}'),
            (VFX_VIS_SET_GUARD_V115, VFX_VIS_CLR_GUARD_V115, 0x020d76c8, 'add r0, r0, #0xa00'),
            (VFX_VIS_CLR_GUARD_V115, V115_CODE_END,          0x020d76e8, 'add r0, r0, #0xa00'),
        ]
        for stub_addr, stub_end, site, orig_ins in vfx_guards:
            blob = asm(
                f"""
                cmp r1, #4
                blo ok
                sub ip, r1, #0xc0
                cmp ip, #8
                bxhs lr
              ok:
                {orig_ins}
                b {site + 4}
                """,
                stub_addr,
            )
            assert stub_addr + len(blob) <= stub_end, (hex(stub_addr), len(blob))
            put(pos + stub_addr - SEC8_BASE, bytes(len(blob)), blob)
            hook(arm_rel, site, orig_ins, f'b {stub_addr}')

        # Patch overlay0 in-place (recompress within v107's 243-sector cache window)
        ov0_tbl = U(r.head, 80)
        inf0 = struct.unpack('<8I', fetch(f, ov0_tbl, 32))
        lo0, hi0 = r.spans[inf0[6]]
        assert inf0[6] == 0 and (inf0[7] >> 24) == 1 and lo0 == 0x125000
        raw0 = fetch(f, lo0, hi0 - lo0)
        ov0 = bytearray(ndspy.codeCompression.decompress(raw0))
        assert len(ov0) == inf0[2]

        def rep_ov0(at, old_s, new_s):
            k = at - inf0[1]
            ob, nb = asm(old_s, at), asm(new_s, at)
            assert len(ob) == len(nb) and ov0[k : k + len(ob)] == ob, hex(at)
            ov0[k : k + len(nb)] = nb

        rep_ov0(0x02180e28, 'ldrsb r6, [r9, #0x2e]', f'b {CARD_TGT_LOAD_V115}')
        rep_ov0(
            0x02180e8c,
            'cmp r6,#0; blt 0x02180ea0; cmp r6,#3; movle r0,#1; ble 0x02180ea4; mov r0,#0; cmp r0,#0; beq 0x02180ebc',
            'cmp r6,#4; blo 0x02180eac; cmp r6,#233; cmpne r6,#234; cmpne r6,#206; bne 0x02180ebc; nop; nop',
        )
        rep_ov0(
            0x02180eec,
            'cmp r6,#0; blt 0x02180f00; cmp r6,#3; movle r0,#1; ble 0x02180f04; mov r0,#0; cmp r0,#0',
            'cmp r6,#4; blo 0x02180f04; cmp r6,#233; cmpne r6,#234; cmpne r6,#206; bne 0x02180f14; movs r0,#1',
        )

        enc0 = bytes(ndspy.codeCompression.compress(bytes(ov0)))
        assert ndspy.codeCompression.decompress(enc0) == ov0
        next0 = min(a for a, b in r.spans if a >= hi0)
        room0 = max(hi0 - lo0, len(enc0))
        assert lo0 + room0 <= min(next0, OV0_V107_CACHE_END), (hex(lo0 + room0), hex(next0))
        orig0 = fetch(f, lo0, room0)
        assert orig0[len(raw0):] == b'\xff' * (room0 - len(raw0))
        put(lo0, orig0, enc0.ljust(room0, b'\xff'))
        if len(raw0) != len(enc0):
            put(ov0_tbl + 28, pack32(0x1000000 + len(raw0)), pack32(0x1000000 + len(enc0)))
            put(r.t + 8 * inf0[6] + 4, pack32(hi0), pack32(lo0 + len(enc0)))

        # --- Part D: Sync data/prm/mons_info2.nat with data/prm/mon_btldata.nat ---
        mb_lo, mb_hi = r.spans[r.fs.idOf(MON113)]
        mi_lo, mi_hi = r.spans[r.fs.idOf(MON_INFO2)]
        mb = fetch(f, mb_lo, mb_hi - mb_lo)
        mi = fetch(f, mi_lo, mi_hi - mi_lo)
        cnt_b = U(mb, 0) & 0xfff
        cnt_i = U(mi, 0) & 0xfff
        assert cnt_b == cnt_i == 438
        btl_by_mid = {}
        for j in range(cnt_b):
            off = 4 + 132 * j
            raw_id, _, _, d1, d2 = struct.unpack_from('<HBBHH', mb, off)
            btl_by_mid[raw_id & 0x7fff] = (U(mb, off + 8), d1, d2)

        exp_synced = 0
        drop_synced = 0
        for j in range(cnt_i):
            off = 4 + 48 * j
            order, exp, mid, gold, d1, d2 = struct.unpack_from('<IIHHHH', mi, off)
            be, bd1, bd2 = btl_by_mid[mid]
            if exp != be:
                put(mi_lo + off + 4, pack32(exp), pack32(be))
                exp_synced += 1
            if (d1, d2) != (bd1, bd2):
                put(mi_lo + off + 12, struct.pack('<HH', d1, d2), struct.pack('<HH', bd1, bd2))
                drop_synced += 1
        assert exp_synced == 11 and drop_synced == 103, (exp_synced, drop_synced)
        stats_out['bestiary_exp_synced'] = exp_synced
        stats_out['bestiary_drop_synced'] = drop_synced

        # --- Part E: Advance incoherent late bookshelf recipes (htana{C,D,H,M,S}.gp2) ---
        # First verify full bijection + tier coherence directly against source ROM data
        r_lo, r_hi = r.spans[r.fs.idOf('data/bin/recipe.gp2')]
        _, r_members = archive(fetch(f, r_lo, r_hi - r_lo))
        recipes = {v[0]: v[1] for k, _, v in parse_cfgbin(dict(r_members)['recipe_fr.bin']) if k == 103}
        s_lo, s_hi = r.spans[r.fs.idOf('data/bin/menu/shopdata1.bin')]
        item_shop_tier = {}
        for k, _, v in parse_cfgbin(fetch(f, s_lo, s_hi - s_lo)):
            if k == 103:
                t = SHOP_TIER[v[0]]
                for x in v[2:]:
                    if x > 0:
                        item_shop_tier[x] = min(item_shop_tier.get(x, 99), t)

        orig_shelves = {}
        for ch in 'CDHMRSX':
            fid = r.fs.idOf(f'data/scenario/htana{ch}.gp2')
            lo, hi = r.spans[fid]
            _, members = archive(fetch(f, lo, hi - lo))
            orig_shelves.update(
                {(v[0], v[1]): list(v[7:]) for k, _, v in parse_cfgbin(dict(members)[f'htana{ch}_fr.bin'])
                 if k == 102 and v[2] == 1 and len(v) > 7}
            )
        verify_overrides(orig_shelves, recipes, item_shop_tier)

        all_hits = set()
        for ch in 'CDHMS':
            fn = f'data/scenario/htana{ch}.gp2'
            fid = r.fs.idOf(fn)
            lo, hi = r.spans[fid]
            next_lo = min(a for a, b in r.spans if a >= hi)
            gp = fetch(f, lo, hi - lo)
            out_gp, hit = repack_htana_gp2(gp, SHELF_OVERRIDES)
            assert hit, fn
            all_hits |= hit
            room = max(hi - lo, len(out_gp))
            assert lo + room <= next_lo, (fn, len(out_gp), next_lo - lo)
            orig_slice = fetch(f, lo, room)
            assert orig_slice[len(gp):] == b'\xff' * (room - len(gp))
            put(lo, orig_slice, out_gp.ljust(room, b'\xff'))
            if len(gp) != len(out_gp):
                put(r.t + 8 * fid + 4, pack32(hi), pack32(lo + len(out_gp)))
        assert all_hits == set(SHELF_OVERRIDES), (all_hits ^ set(SHELF_OVERRIDES))
        stats_out['modified_shelves'] = len(all_hits)

    return sorted(changes), stats_out
