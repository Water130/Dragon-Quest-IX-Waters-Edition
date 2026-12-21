# Historical Water’s Edition patch source. See README.md in this directory.
"""v116: Unified 184-Quest Accuracy, Parent-BMMP Minimap Fix & World Map Quest Count Badges.

1) Fix misplaced minimap quest markers:
   - Use Level-5's exact `.bmmp` `cmd=108` building centers instead of arbitrary first-hit
     `.bmbl` warps (falling back to `.bmbl` only for nested interiors without `cmd=108`).
   - Resolve `CUR_MAP_ID` via `.bmmp` `cmd=112` (plus S02/S03M01/S04/Quester's Rest R01..R05):
     when inside an interior without its own `.bmmp`, skip Phase 0 (room-local NPC projection
     onto the parent town/field minimap) while keeping 3D overhead markers active on the
     bottom screen, and display the parent `.bmmp`'s accurate building & outdoor markers!
   - Fix 4px top-left centering shift in `HOOK_DRAW_MINIMAP_MARKERS` (`sub #8` -> `sub #4`).
   - Fix all 13 `questorder3.bin` NPC mismatches (Q025, Q028, Q036, Q095/96, Q127/129/137,
     Q139, Q145, Q159/160, Q171) + support all Quester's Rest lobby upgrades (`50101..50501`).
2) Fix false-positive "accessible" quest markers across ALL 184 side quests:
   - Unified `eval_quest_v116` evaluates `min_prog..max_prog` (`maj*1000+min*10+sub`),
     `prereq_qid`, DLC flag, `*place.bin` NPC spawn/visibility gates (including Alltrades
     Abbey `>= 6.6.1` & `EventFlag 7`, Swinedimples `>= 12.6.1`, Batsureg `>= 10.8.1`,
     postgame `>= 19.2`), AND `trigger*.bin` offer gates (`op 49` vocation Lv15/40/70,
     `op 44` skill 30/100) for BOTH `state == 0` AND `state == 1` (removing the `state==1`
     bypass bug!). Preserves v68 persistent completion check (`0x02096098`) for `!R`.
3) World Map quest markers with crisp count badges (`!1`..`!9`, `!+`, `✓`, `?`, `!R`):
   - Hook `WorldMap_Draw` epilogue (`0x02026308`) via `WORLDMAP_RELAY_V116` (`0x027CB6C0`).
   - Cluster all 180 world-mapped quests onto their exact 43 World Map town/landmark positions,
     gated by native `IsMapVisited` (`0x0201BB88`), using verified-free Bank 14, Sub OBJ VRAM
     (`0x06602C20` for `!1..!9`, `0x06603D80` for `!+`, `0x06603E00` for `!/?/✓/!R`), and 40
     collision-free Sub OAM slots (`0x4A..0x53`, `0x00..0x13`, `0x40..0x43`, `0x7A..0x7F`).
"""
from build_v115 import (
    ROOT, TARGET, original, ORIGINAL_SHA, Reader, pack32, stream, STAGE,
    worker, safe_dir, stats, sha, read, write, U, MARK, fetch, asm,
    resident, SEC8_BASE, V115_CODE_END,
)
from pathlib import Path
import os
import struct
import ndspy.rom
from qmark_v116 import V116_BASE, V116_LIMIT, QMARK_BASE, build_v116_blob

V115 = 'dc0bd98bbbfdd7d09db287ed03a726189dd8b7742c03503ea4aca42acb6f29cc'
OUT = safe_dir(STAGE / 'v116')
QA = safe_dir(STAGE / 'qa' / 'v116')
CANDIDATE = OUT / TARGET.name
MANIFEST = OUT / 'candidate.json'
REPORT = ROOT / 'build/party6/v116_release'
PREV = ROOT / 'build/rollback/Dragon Quest IX - Water Mod v115.nds'
PRIOR = ROOT / 'build/party6/v115_release/manifest.json'
SOURCES = ['build_v116.py', 'qmark_v116.py', 'qmark116.c', 'build_v115.py']

WORLDMAP_RELAY_V116 = V115_CODE_END  # 0x027CB6C0
V116_SEC8_END       = 0x027CB6F0
WORLDMAP_EPILOGUE   = 0x02026308
LOADED_FLAG_ADDR    = 0x023D5BB8
PHASE0_TRAMP_ADDR   = 0x027803A4     # Unused space inside replaced REFRESH_CACHE


def edits(source):
    assert sha(source) == V115 and sha(original()) == ORIGINAL_SHA
    rom = ndspy.rom.NintendoDSRom.fromFile(str(source))
    v116_blob, syms, data, v116_stats = build_v116_blob(rom, V116_BASE)

    refresh_va = syms['refresh_cache_v116']
    phase0_va = syms['get_phase0_count_v116']
    worldmap_va = syms['draw_worldmap_v116']

    changes = []
    with source.open('rb') as f:
        r = Reader(f)
        sec8_file_pos, sec8_block = resident(f, r)
        qmark_lo, qmark_hi = r.spans[r.fs.idOf(MARK)]
        assert qmark_hi - qmark_lo == 0x30000
        assert fetch(f, qmark_lo + 0xFFFC, 4) == pack32(0x514D3650)  # 'P6MQ'
        assert fetch(f, qmark_hi - 4, 4) == pack32(0x64000000)

        arm_off, _, arm_ram, _ = struct.unpack_from('<4I', r.head, 32)
        arm_rel = arm_off - arm_ram
        sec8_rel = sec8_file_pos - SEC8_BASE
        qm_rel = qmark_lo - QMARK_BASE

        def put(at, old, new, desc):
            got = fetch(f, at, len(old))
            assert got == old and old != new and len(new) == len(old) > 0, (
                desc, hex(at), got[:16].hex(), old[:16].hex()
            )
            changes.append((at, len(old), new))

        def hook(rel, ram_addr, old_ins, new_ins, desc):
            put(rel + ram_addr, asm(old_ins, ram_addr), asm(new_ins, ram_addr), desc)

        # 1. Place compiled qmark116.c + 184-quest DB + badge tiles into verified zero window
        put(
            qm_rel + V116_BASE,
            bytes(len(v116_blob)),
            v116_blob,
            'v116 unified quest engine & DB',
        )

        # 2. Replace REFRESH_CACHE (0x027803A0) -> b refresh_cache_v116
        #    and place 4-inst Phase-0 skip trampoline at 0x027803A4..0x027803B4
        orig_rc_head = asm(
            """
            push {r4, r5, r6, r7, r8, r9, r10, r11, lr}
            sub sp, sp, #0x38
            ldr r11, [pc, #0x2c4]
            ldr r0, [pc, #0x2c4]
            ldrh r10, [r0]
            """,
            0x027803A0,
        )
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
        assert len(orig_rc_head) == len(new_rc_head) == 20
        put(qm_rel + 0x027803A0, orig_rc_head, new_rc_head, 'REFRESH_CACHE redirect + Phase0 trampoline')

        # 3. Hook HOOK_DRAW_MINIMAP_MARKERS Phase 0 count load (0x02780AB8)
        hook(qm_rel, 0x02780AB8, 'ldr r5, [r4, #8]', f'bl 0x{PHASE0_TRAMP_ADDR:08X}', 'minimap Phase0 child guard')

        # 4. Fix 4px top-left centering shift in HOOK_DRAW_MINIMAP_MARKERS (0x02780C38..0x02780C3F)
        hook(qm_rel, 0x02780C38, 'sub r1, r1, #8; sub r2, r2, #8', 'sub r1, r1, #4; sub r2, r2, #4', 'minimap 16x16 center fix')

        # 5. World Map Draw epilogue relay in sec[8] (0x027CB6C0) + hook at 0x02026308
        assert not any(sec8_block[WORLDMAP_RELAY_V116 - SEC8_BASE : V116_SEC8_END - SEC8_BASE])
        wm_relay = asm(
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
        assert WORLDMAP_RELAY_V116 + len(wm_relay) <= V116_SEC8_END, len(wm_relay)
        put(sec8_rel + WORLDMAP_RELAY_V116, bytes(len(wm_relay)), wm_relay, 'WORLDMAP_RELAY_V116')
        hook(arm_rel, WORLDMAP_EPILOGUE, 'add sp, sp, #0x40', f'b 0x{WORLDMAP_RELAY_V116:08X}', 'WorldMap_Draw epilogue hook')

    changes.sort()
    assert all(a + n <= b for (a, n, _), (b, _, _) in zip(changes, changes[1:]))
    return changes, syms, v116_stats
