# Historical Water’s Edition patch source. See README.md in this directory.
"""Build v44 candidate ROM on top of installed v43:
  Fix battle intro presentation ("équipe vs ennemis") alignment, facing, and weapon-ready poses
  for allies 5 & 6 (physical IDs 233 & 234, plus guest 206):
    1. ov26 0x021DC040..0x021DC428 (Per-frame battle intro actor placement & exit cleanup):
       - Expand stack frame 0x54 -> 0x64, relocate s16 ids[6] to [sp+0x54], call 0x0215e9fc(..., max=6)
         so ALL 6 participating allies are aligned to mp0200sp.chr's native 8 intro bones (f1..f4, b1..b4),
         oriented toward the camera/enemies, and centered as a 6-member group.
       - Add automatic row-overflow fallback in 0x021DC160..0x021DC1C8: if >4 allies share the same row
         (e.g. 5 or 6 front-row allies), the 5th/6th smoothly take the next free bone on the opposite row
         (guaranteed unique bone in {f1..f4, b1..b4} for any <= 8-member party).
       - Extend intro exit cleanup loop (0x021DC398..0x021DC39C) via STEPS['r7'] (0x023D9A60) so allies
         5 & 6 also restore battle idle motion (3), animation state (0), and facing (0x3244).
    2. ov26 0x021DC794..0x021DC880 (Battle intro start animation loader):
       - Extend actor loop (0x021DC878..0x021DC87C) via STEPS['r7'] (0x023D9A60) so allies 5 & 6 load
         their weapon-specific running/ready intro animation (%ss.chr) and enter the stagger queue.
    3. ov0 0x021637C8..0x021639B0 (Battle intro pose stagger queue — 4 functions, 100% in-place):
       - Relocate the 4-byte ids/delays buffers to 7-slot buffers in sec[4] free space
         (INTRO_Q_IDS = 0x023D56E0, INTRO_Q_DEL = 0x023D56E8).
       - Accept all valid ally IDs (0..3, 206, 233, 234 via RECORD_ENTRY['slot'] 0x023D9000) and use
         unsigned ldrb + 0xFF sentinel so 233 (0xE9) and 234 (0xEA) are never misread as negative!
"""
import json
import pathlib
import struct
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "vendor"))

import ndspy.code
import ndspy.rom
from build_mod import asm
from install_party6 import sha

BASE_ROM = pathlib.Path(r"inputs/previous.nds")
EXPECTED_V43_SHA256 = "086cad3d02eb1d0ef6c0269c69072f74cdb3251a8a37b3995784729a23044f7c"
OUT_DIR = ROOT / "build" / "party6" / "v44_release"
OUT_ROM = OUT_DIR / "Dragon Quest IX - v44 candidate.nds"
MANIFEST = OUT_DIR / "manifest.json"

STEPS_R7 = 0x023D9A60          # party6_battle_entry_probe STEPS['r7']: 0..3 -> 206 -> 233 -> 234 -> 235
SLOT_CHECK = 0x023D9000        # party6_battle_records ENTRY['slot']: valid ally -> 0..6, else -1
INTRO_Q_IDS = 0x023D56E0       # 8 bytes in sec[4] zero run (0x023D56B4..0x023D5700)
INTRO_Q_DEL = 0x023D56E8       # 8 bytes in sec[4] zero run


def pad_to(code: bytes, target_len: int) -> bytes:
    assert len(code) <= target_len, f"Code too large: {len(code)} > {target_len}"
    assert (target_len - len(code)) % 4 == 0
    return code + b"\x00\x00\xa0\xe1" * ((target_len - len(code)) // 4)  # ARM nop (mov r0, r0)


def build_ov0_intro_queue_patches() -> list[tuple[int, int, bytes]]:
    """Rebuild the 4 battle-intro stagger-queue functions in ov0 0x021637C8..0x021639B0 with 7 unsigned slots."""
    # 1. intro_queue_reset (0x021637C8..0x021637FC, 52 B)
    f_reset = asm(
        f"""
        push {{r4, lr}}
        ldr r0, ={INTRO_Q_IDS}
        mvn r1, #0
        mov r2, #7
        bl 0x02001aac
        ldr r0, ={INTRO_Q_DEL}
        mov r1, #0
        mov r2, #7
        bl 0x02001aac
        pop {{r4, pc}}
        .ltorg
        """,
        0x021637C8,
    )
    f_reset = pad_to(f_reset, 0x021637FC - 0x021637C8)

    # 2. intro_queue_add(ctx=r0, actor_id=r1) (0x021637FC..0x02163894, 152 B)
    f_add = asm(
        f"""
        push {{r4, r5, r6, r7, lr}}
        mov r5, r1
        mov r0, r1
        bl {SLOT_CHECK}
        cmp r0, #0
        movlt r0, #0
        poplt {{r4, r5, r6, r7, pc}}
        ldr r7, ={INTRO_Q_IDS}
        mvn r6, #0
        mov r4, #0
      scan:
        ldrb r0, [r7, r4]
        cmp r0, #0xff
        bne used
        strb r5, [r7, r4]
        bl 0x020741e0
        cmp r6, #0
        movlt r1, #0
        blt store_del
        mov r1, #2
        mov r2, #7
        bl 0x02074488
        add r1, r6, r0
      store_del:
        add r0, r7, #8
        strb r1, [r0, r4]
        mov r0, #1
        pop {{r4, r5, r6, r7, pc}}
      used:
        add r0, r7, #8
        ldrb r6, [r0, r4]
        add r4, r4, #1
        cmp r4, #7
        blt scan
        mov r0, #0
        pop {{r4, r5, r6, r7, pc}}
        .ltorg
        """,
        0x021637FC,
    )
    f_add = pad_to(f_add, 0x02163894 - 0x021637FC)

    # 3. intro_queue_shuffle(ctx=r0) (0x02163894..0x02163928, 148 B)
    f_shuf = asm(
        f"""
        push {{r3, r4, r5, r6, r7, r8, lr}}
        ldr r4, ={INTRO_Q_IDS}
        mov r5, #0
        mov r1, #0
      cnt_loop:
        ldrb r0, [r4, r1]
        add r1, r1, #1
        cmp r0, #0xff
        addne r5, r5, #1
        cmp r1, #7
        blt cnt_loop
        cmp r5, #1
        pople {{r3, r4, r5, r6, r7, r8, pc}}
        bl 0x020741e0
        mov r1, #2
        mov r2, #0xa
        bl 0x02074488
        mov r6, r0
        mov r7, #1
      swp_loop:
        cmp r7, r6
        bge done
        mov r0, r7
        mov r1, r5
        bl 0x0200cf44
        ldrb r2, [r4]
        ldrb r0, [r4, r1]
        add r7, r7, #1
        strb r0, [r4]
        strb r2, [r4, r1]
        b swp_loop
      done:
        pop {{r3, r4, r5, r6, r7, r8, pc}}
        .ltorg
        """,
        0x02163894,
    )
    f_shuf = pad_to(f_shuf, 0x02163928 - 0x02163894)

    # 4. intro_queue_tick(ctx=r0) (0x02163928..0x021639B0, 136 B — preserves literal at 0x021639B0!)
    # Note: literal at 0x021639B0 is read via `ldr sb, [pc, ...]`! Let's load it from exact address 0x021639B0!
    f_tick = asm(
        f"""
        push {{r4, r5, r6, r7, r8, r9, r10, lr}}
        bl 0x0200f398
        mov r6, r0
        ldr r5, ={INTRO_Q_IDS}
        add r4, r5, #8
        ldr r9, [pc, #0x6c]  /* 0x0216393c + 8 + 0x6c = 0x021639b0 */
        mov r8, #1
        mov r10, #0xff
        mov r7, #0
      tick_loop:
        ldrb r1, [r5, r7]
        cmp r1, #0xff
        beq next
        ldrb r0, [r4, r7]
        subs r0, r0, #1
        bgt keep_wait
        strb r10, [r5, r7]
        mov r0, r6
        bl 0x0200ff2c
        cmp r0, #0
        beq next
        mov r1, r9
        mov r2, r8
        bl 0x02036e44
        b next
      keep_wait:
        strb r0, [r4, r7]
      next:
        add r7, r7, #1
        cmp r7, #7
        blt tick_loop
        pop {{r4, r5, r6, r7, r8, r9, r10, pc}}
        .ltorg
        """,
        0x02163928,
    )
    f_tick = pad_to(f_tick, 0x021639B0 - 0x02163928)

    return [
        (0x021637C8, 0x021637FC - 0x021637C8, f_reset),
        (0x021637FC, 0x02163894 - 0x021637FC, f_add),
        (0x02163894, 0x02163928 - 0x02163894, f_shuf),
        (0x02163928, 0x021639B0 - 0x02163928, f_tick),
    ]


def build_ov26_intro_patches() -> list[tuple[int, bytes, bytes]]:
    """Patch ov26 battle intro placement (0x021DC040), exit cleanup (0x021DC398), and start loader (0x021DC878)."""
    patches = []
    def exact(addr: int, old_asm: str, new_asm: str) -> None:
        o = asm(old_asm, addr)
        n = asm(new_asm, addr)
        assert len(o) == len(n), (hex(addr), len(o), len(n))
        patches.append((addr, o, n))

    # 1. Expand stack frame 0x54 -> 0x64 and move s16 ids[6] to [sp+0x54] with max=6
    exact(0x021DC044, "sub sp, sp, #0x54", "sub sp, sp, #0x64")
    exact(0x021DC0B8, "add r1, sp, #0x28", "add r1, sp, #0x54")
    exact(0x021DC0C0, "mov r2, #4", "mov r2, #6")
    exact(0x021DC120, "add r1, sp, #0x28", "add r1, sp, #0x54")
    exact(0x021DC140, "add r1, sp, #0x28", "add r1, sp, #0x54")
    exact(0x021DC294, "add r8, sp, #0x28", "add r8, sp, #0x54")
    exact(0x021DC424, "add sp, sp, #0x54", "add sp, sp, #0x64")

    # 2. Row-overflow fallback in 0x021DC160..0x021DC1C8 (104 B):
    #    Uses all 8 native mp0200sp.chr bones (f1..f4, b1..b4); if >4 allies share a row,
    #    seamlessly places 5th/6th on the opposite row's next free bone!
    row_block_new = asm(
        """
        ldr r1, [r5, #0x134]
        ldr r2, [r1, #0x3c]
        mov r2, r2, lsl #1
        mov r2, r2, lsr #31
        add r3, sp, #0x20
        ldr r4, [r3, r2, lsl #2]
        cmp r4, #4
        eorhs r2, r2, #1
        ldrhs r4, [r3, r2, lsl #2]
        add r4, r4, #1
        str r4, [r3, r2, lsl #2]
        cmp r2, #0
        ldreq r2, [sp, #0x10]
        ldrne r2, [sp, #0x14]
        mov r3, r4
        ldr r1, [pc, #0x28c]  /* 0x021dc19c + 8 + 0x28c = 0x021dc430 */
        add r0, sp, #0x1a
        """,
        0x021DC160,
    )
    row_block_new = pad_to(row_block_new, 0x021DC1C8 - 0x021DC160)
    # Verify original bytes at 0x021DC160..0x021DC1C8 via exact sentinel check in main
    patches.append((0x021DC160, None, row_block_new))

    # 3. Battle intro exit cleanup loop (0x021DC398..0x021DC39C): step 0..3 -> 206 -> 233 -> 234
    exact(0x021DC398, "add r7, r7, #1", f"bl {STEPS_R7}")
    exact(0x021DC39C, "cmp r7, #4", "cmp r7, #0xeb")

    # 4. Battle intro start pose loader loop (0x021DC878..0x021DC87C): step 0..3 -> 206 -> 233 -> 234
    exact(0x021DC878, "add r7, r7, #1", f"bl {STEPS_R7}")
    exact(0x021DC87C, "cmp r7, #4", "cmp r7, #0xeb")

    return patches


def main() -> None:
    base_sha = sha(BASE_ROM)
    assert base_sha == EXPECTED_V43_SHA256, f"Expected installed v43 ({EXPECTED_V43_SHA256}), got {base_sha}"

    rom = ndspy.rom.NintendoDSRom.fromFile(str(BASE_ROM))
    arm9 = rom.loadArm9()

    # Verify sec[4] INTRO_Q_IDS..INTRO_Q_DEL+8 (16 bytes) is zero
    s4 = arm9.sections[4]
    q_off = INTRO_Q_IDS - s4.ramAddress
    assert all(b == 0 for b in s4.data[q_off : q_off + 16]), "sec[4] intro queue space not zero!"
    # Initialize INTRO_Q_IDS to 0xFF (empty) in static image as extra safety
    s4_buf = bytearray(s4.data)
    s4_buf[q_off : q_off + 8] = b"\xff" * 8
    s4.data = bytes(s4_buf)
    rom.arm9 = arm9.save(compress=True)

    overlays = rom.loadArm9Overlays()

    # Apply ov0 intro queue patches
    ov0 = overlays[0]
    ov0_buf = bytearray(ov0.data)
    # Check prologue sentinels of the 4 original functions
    assert bytes(ov0_buf[0x021637C8 - ov0.ramAddress : 0x021637CC - ov0.ramAddress]) == asm("push {r4, lr}", 0x021637C8)
    assert bytes(ov0_buf[0x021637FC - ov0.ramAddress : 0x02163800 - ov0.ramAddress]) == asm("push {r4, r5, r6, lr}", 0x021637FC)
    assert bytes(ov0_buf[0x02163894 - ov0.ramAddress : 0x02163898 - ov0.ramAddress]) == asm("push {r3, r4, r5, r6, r7, r8, r9, lr}", 0x02163894)
    assert bytes(ov0_buf[0x02163928 - ov0.ramAddress : 0x0216392C - ov0.ramAddress]) == asm("push {r4, r5, r6, r7, r8, r9, r10, lr}", 0x02163928)
    for addr, length, blob in build_ov0_intro_queue_patches():
        assert len(blob) == length
        off = addr - ov0.ramAddress
        ov0_buf[off : off + length] = blob
    ov0.data = bytes(ov0_buf)
    rom.files[ov0.fileID] = ov0.save(compress=True)

    # Apply ov26 intro placement/cleanup/loader patches
    ov26 = overlays[26]
    ov26_buf = bytearray(ov26.data)
    # Verify sentinel at 0x021DC160 & 0x021DC1C4
    assert bytes(ov26_buf[0x021DC160 - ov26.ramAddress : 0x021DC164 - ov26.ramAddress]) == asm("ldr r1, [r5, #0x134]", 0x021DC160)
    assert bytes(ov26_buf[0x021DC1C4 - ov26.ramAddress : 0x021DC1C8 - ov26.ramAddress]) == asm("add r0, sp, #0x1a", 0x021DC1C4)
    for addr, expected, new_code in build_ov26_intro_patches():
        off = addr - ov26.ramAddress
        if expected is not None:
            actual = bytes(ov26_buf[off : off + len(expected)])
            assert actual == expected, f"ov26 mismatch at {hex(addr)}: {actual.hex()} != {expected.hex()}"
        ov26_buf[off : off + len(new_code)] = new_code
    ov26.data = bytes(ov26_buf)
    rom.files[ov26.fileID] = ov26.save(compress=True)

    rom.arm9OverlayTable = ndspy.code.saveOverlayTable(overlays)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rom.saveToFile(str(OUT_ROM))
    cand_sha = sha(OUT_ROM)

    manifest = dict(
        installed=False,
        base_sha256=base_sha,
        candidate_rom=str(OUT_ROM),
        candidate_sha256=cand_sha,
        intro_fixes=dict(
            ov26_intro_update="0x021dc044..0x021dc424 (ids[6], 8 bones f1..f4/b1..b4 with overflow, exit cleanup STEPS_R7)",
            ov26_intro_loader="0x021dc878..0x021dc87c (STEPS_R7 -> load %ss.chr & enqueue allies 5 & 6)",
            ov0_intro_queue="0x021637c8..0x021639b0 (7 unsigned slots at sec[4] 0x023d56e0..0x023d56ef)",
        ),
    )
    MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))
