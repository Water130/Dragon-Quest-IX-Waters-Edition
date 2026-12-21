# Historical Water’s Edition patch source. See README.md in this directory.
"""v114. Fix Observatory/Starflight Express 3D palette leaks, raise combat EXP
bonus from +50% (1.5x) to +100% (2.0x; Metal Slimes 3.0x), and add 103 regional
alchemy material drops to zero-material ordinary monsters.
"""
from build_v113 import *
import ndspy.code
from drops_v114 import PATCHES_V114, SKIPPED_V114

V113 = '58348917e838626abb9a3f232ddb440763575123b8eaafaa013fcda157fa5296'
OUT = safe_dir(STAGE / 'v114')
QA = safe_dir(STAGE / 'qa' / 'v114')
CANDIDATE = OUT / TARGET.name
MANIFEST = OUT / 'candidate.json'
REPORT = ROOT / 'build/party6/v114_release'
PREV = ROOT / 'build/rollback/Dragon Quest IX - Water Mod v113.nds'
PRIOR = ROOT / 'build/party6/v113_release/manifest.json'
SOURCES = ['build_v114.py', 'drops_v114.py', 'build_v113.py', 'build_v112.py', 'build_v82.py']

SEC8_BASE = 0x027b0000
RELEASE_V114        = 0x027cb400
SET_PLTT_STATE_V114 = 0x027cb480
STB_TEARDOWN_V114   = 0x027cb500
OV03_MENU_EXIT_V114 = 0x027cb580
OV17_FAC_EXIT_V114  = 0x027cb5a0
SAFE_ALLOC_PLTT_V114 = 0x027cb5c0
SAFE_DMA_PLTT_V114  = 0x027cb5e0
PALETTE_FIX_END     = 0x027cb600

POOL_FREE_RANGE = 0x023d5700
POOL_MODE       = 0x023d5880


def palette_routines():
    # 1. RELEASE_V114 (reached from 0x023d5614 after MODE == 8 check; r4 = desc):
    #    a) Bounded reservation free [max(res_lo, init_lo), min(res_hi, init_hi))
    #       preserving Martial cloned-child safety (child.init_hi == parent.cur_hi).
    #    b) Actual low-cursor consumption free [init_lo(+0x58), cur_lo(+0x60)).
    #    c) Actual high-cursor consumption free [cur_hi(+0x64), init_hi(+0x5c))
    #       so unbounded descriptors (e.g. ov23 stb sl+0x404 with pltt_size==0)
    #       and spilled battle descriptors free 100% of their palettes on DescReset.
    yield RELEASE_V114, SET_PLTT_STATE_V114, f"""
        ldr r0, [r4, #0x68]
        mov r0, r0, lsl #16
        mov r0, r0, lsr #13
        ldr r1, [r4, #0x6c]
        add r1, r0, r1
        ldr r2, [r4, #0x58]
        cmp r0, r2
        movlo r0, r2
        ldr r2, [r4, #0x5c]
        cmp r1, r2
        movhi r1, r2
        cmp r1, r0
        bls rel_chk_lo
        sub r1, r1, r0
        bl {POOL_FREE_RANGE}
      rel_chk_lo:
        ldr r0, [r4, #0x58]
        ldr r1, [r4, #0x60]
        cmp r1, r0
        bls rel_chk_hi
        cmp r1, #0x10000
        bhi rel_chk_hi
        sub r1, r1, r0
        bl {POOL_FREE_RANGE}
      rel_chk_hi:
        ldr r0, [r4, #0x64]
        ldr r1, [r4, #0x5c]
        cmp r1, r0
        bls rel_exit
        cmp r1, #0x10000
        bhi rel_exit
        sub r1, r1, r0
        bl {POOL_FREE_RANGE}
      rel_exit:
        b 0x023d5650
    """

    # 2. SET_PLTT_STATE_V114 (hooked at NNS_GfdSetFrmPlttVramState 0x020bb93c):
    #    Skip pure cursor context switches (DescActivate lr=0x0207dfb8 and
    #    party6_runtime lr in 0x023dc000..0x023de000). On genuine arena rewinds
    #    (ov17 map-mode switches, ov17 event overlay teardown, ov03 menu exit,
    #    ov17 facility exit), free [state->lo, state->hi) before restoring cursors.
    yield SET_PLTT_STATE_V114, STB_TEARDOWN_V114, f"""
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
        cmp r1, r2
        bls sps_exit
        cmp r1, #0x10000
        bhi sps_exit
        push {{r0, r2, lr}}
        mov r0, r2
        sub r1, r1, r2
        bl {POOL_FREE_RANGE}
        pop {{r0, r2, lr}}
      sps_exit:
        b 0x020bb940
    """

    # 3. STB_TEARDOWN_V114 (hooked at ov23:0x021e302c epilogue of 0x021e2f38;
    #    r5 = StbPlayer*, caller return address already on stack for pop pc):
    #    When StbPlayer took over Descriptor 0 ([r5+0x404+0x5c] != 0), sweep
    #    [cur_hi(r5+0x404), init_hi(desc0)) and call DescReset(desc0).
    yield STB_TEARDOWN_V114, OV03_MENU_EXIT_V114, f"""
        bl {POOL_MODE}
        cmp r0, #8
        bne stb_done
        add r4, r5, #0x400
        add r4, r4, #4
        ldr r2, [r4, #0x5c]
        cmp r2, #0
        beq stb_done
        ldr r0, [r4, #0x64]
        mov r1, #0
        str r1, [r4, #0x5c]
        str r1, [r4, #0x64]
        ldr r3, [r5, #8]
        cmp r3, #0
        ldrne r2, [r3, #0x5c]
        cmp r2, r0
        bls stb_reset_d0
        cmp r2, #0x10000
        bhi stb_reset_d0
        sub r1, r2, r0
        mov r4, r3
        bl {POOL_FREE_RANGE}
        mov r3, r4
      stb_reset_d0:
        cmp r3, #0
        beq stb_done
        mov r0, r3
        bl 0x0207df60
      stb_done:
        pop {{r3, r4, r5, pc}}
    """

    # 4a. OV03_MENU_EXIT_V114 (hooked at ov03:0x0217ebd8):
    #     Restore missing SetFrmPlttVramState(r5 + 0x90) paired with entry 0x0217e7e0.
    yield OV03_MENU_EXIT_V114, OV17_FAC_EXIT_V114, """
        push {lr}
        bl 0x020bb750
        add r0, r5, #0x90
        pop {lr}
        b 0x020bb93c
    """

    # 4b. OV17_FAC_EXIT_V114 (hooked at ov17:0x021c0dd0):
    #     Restore missing SetFrmPlttVramState(r5 + 0x98) paired with entry 0x021c0ab8.
    yield OV17_FAC_EXIT_V114, SAFE_ALLOC_PLTT_V114, """
        push {lr}
        bl 0x020bb750
        add r0, r5, #0x98
        pop {lr}
        b 0x020bb93c
    """

    # 5a. SAFE_ALLOC_PLTT_V114 (hooked at arm9:0x0203fff0 and 0x02047fa4):
    #     Convert failed PlttKey (0) into 0xFFFFFFFF (-> physical 0x7FFF8 >= 0x4000)
    #     while preserving legitimate physical 0x0000 keys ((size<<16)|0 != 0).
    yield SAFE_ALLOC_PLTT_V114, SAFE_DMA_PLTT_V114, """
        push {lr}
        bl 0x020bb7dc
        cmp r0, #0
        mvneq r0, #0
        pop {pc}
    """

    # 5b. SAFE_DMA_PLTT_V114 (hooked at arm9:0x0203f0f4, 0x0203f52c, 0x02048004):
    #     Block 3D TexPltt DMA uploads when dst_vram (r2) >= 0x4000 (16 KiB pool),
    #     protecting physical 0x0000 (Desc 6 speech bubbles + Desc 1 Hero).
    yield SAFE_DMA_PLTT_V114, PALETTE_FIX_END, """
        cmp r2, #0x4000
        blo 0x020dc0f0
        mov r0, #0
        bx lr
    """


def edits(source):
    assert sha(source) == V113 and sha(original()) == ORIGINAL_SHA
    changes = []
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

        # --- Part A: 3D Palette Pool Fixes (sec[8] + arm9 + sec[4] + ov03/17/23) ---
        assert not any(block[RELEASE_V114 - SEC8_BASE : PALETTE_FIX_END - SEC8_BASE])
        for addr, end, src in palette_routines():
            blob = asm(src + '\n.ltorg', addr)
            assert addr + len(blob) <= end, (hex(addr), len(blob), end - addr)
            put(pos + addr - SEC8_BASE, bytes(len(blob)), blob)

        arm_off, _, arm_ram, arm_size = struct.unpack_from('<4I', r.head, 32)
        arm_rel = arm_off - arm_ram
        hook(arm_rel, 0x020bb93c, 'ldr r2, [r0]', f'b {SET_PLTT_STATE_V114}')
        hook(arm_rel, 0x0203fff0, 'bl 0x020bb7dc', f'bl {SAFE_ALLOC_PLTT_V114}')
        hook(arm_rel, 0x02047fa4, 'bl 0x020bb7dc', f'bl {SAFE_ALLOC_PLTT_V114}')
        hook(arm_rel, 0x0203f0f4, 'bl 0x020dc0f0', f'bl {SAFE_DMA_PLTT_V114}')
        hook(arm_rel, 0x0203f52c, 'bl 0x020dc0f0', f'bl {SAFE_DMA_PLTT_V114}')
        hook(arm_rel, 0x02048004, 'bl 0x020dc0f0', f'bl {SAFE_DMA_PLTT_V114}')

        arm_bytes = fetch(f, arm_off, arm_size)
        sec4, = [s.data for s in ndspy.code.MainCodeFile(arm_bytes, arm_ram).sections
                 if s.ramAddress == 0x023d5000]
        assert arm_bytes.count(sec4) == 1
        sec4_rel = arm_off + arm_bytes.index(sec4) - 0x023d5000
        hook(sec4_rel, 0x023d5614, 'ldr r0, [r4, #0x68]', f'b {RELEASE_V114}')

        def ov_rel(oid):
            ov = struct.unpack('<8I', fetch(f, U(r.head, 0x50) + 32 * oid, 32))
            lo, hi = r.spans[ov[6]]
            assert hi - lo == ov[2] == ov[7], (oid, hi - lo, ov[2], ov[7])
            return lo - ov[1]

        hook(ov_rel(3),  0x0217ebd8, 'bl 0x020bb750', f'bl {OV03_MENU_EXIT_V114}')
        hook(ov_rel(17), 0x021c0dd0, 'bl 0x020bb750', f'bl {OV17_FAC_EXIT_V114}')
        hook(ov_rel(23), 0x021e302c, 'pop {r3, r4, r5, pc}', f'b {STB_TEARDOWN_V114}')

        # --- Part B: Combat EXP Boost +50% -> +100% (1.5x -> 2.0x) in 12 battle bundles ---
        old_exp_op = asm('adds r0, r0, r0, lsr #1; mvnvs r0, #0x80000000', 0)
        new_exp_op = asm('adds r0, r0, r0; mvnvs r0, #0x80000000', 0)
        assert len(old_exp_op) == len(new_exp_op) == 8 and old_exp_op[4:] == new_exp_op[4:]
        for lang in ('en', 'fr'):
            for count in range(1, 7):
                bname = f'water/btl{count}_{lang}.bin'
                b_lo, b_hi = r.spans[r.fs.idOf(bname)]
                payload = fetch(f, b_lo, b_hi - b_lo)
                assert payload.count(old_exp_op) == 1 and payload[0x1718:0x1720] == old_exp_op, bname
                put(b_lo + 0x1718, old_exp_op[:4], new_exp_op[:4])

        # --- Part C: 103 Regional Alchemy Drops in data/prm/mon_btldata.nat ---
        m_lo, m_hi = r.spans[r.fs.idOf(MON113)]
        assert m_hi - m_lo == 4 + 438 * 132
        seen_idx = set()
        for (idx, mid, rom_off_v113, old_r1, old_r2, old_d1, old_d2,
             new_r1, new_r2, new_d1, new_d2) in PATCHES_V114:
            assert idx not in seen_idx
            seen_idx.add(idx)
            rec_off = m_lo + 4 + 132 * idx
            assert rec_off == rom_off_v113, (idx, hex(rec_off), hex(rom_off_v113))
            raw_id = struct.unpack('<H', fetch(f, rec_off, 2))[0]
            assert (raw_id & 0x7fff) == mid, (idx, raw_id & 0x7fff, mid)
            assert 1 <= new_r1 <= new_r2 <= 6 and new_d1 > 0 and new_d2 > 0 and new_d1 != new_d2
            old6 = struct.pack('<BBHH', old_r1, old_r2, old_d1, old_d2)
            new6 = struct.pack('<BBHH', new_r1, new_r2, new_d1, new_d2)
            put(rec_off + 2, old6, new6)
        assert len(seen_idx) == 103

    return sorted(changes)
