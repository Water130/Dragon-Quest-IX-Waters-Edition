# Historical Water’s Edition patch source. See README.md in this directory.
"""Lot 1 gameplay bug fixes for 6-member Dragon Quest IX Water Mod (v16 -> Lot 1).

Resident section at 0x023D0000..0x023D2000 (8 KiB), lowering ArenaHi from
0x023D2000 to 0x023D0000.

Covers:
  1. Battle slots 5 & 6 (IDs 233, 234) real HP/MP UI updates, hit reactions,
     KO handling, and party-wipe detection (ov25, ov24, ov0).
  2. Battle slots 5 & 6 real names in battle messages instead of "@" (ov25).
  3. Battle slots 5 & 6 spell/skill casting animations, %sbm.chr motion,
     actskl.nsarc script loading, BACT poses/timers/VFX/camera (ov25, ov0).
  4. Battle cursors for slots 5 & 6: 3D target arrows (ov26) + 2D card
     focus/shift/flash (ov0) + 6-row ally target popup Y clamp (ov0).
  5. Field/room/door/warp/battle-exit repositioning for allies 5 & 6
     (5 SIDE loops + 6-slot warp buffer + 6-slot order wrapper in ov17 +
     unsigned follow-target getter in arm9).

Paired with:
  - party6_battle_separation.py (battle-exit field-restore whitelist +
    teleport-delta guard, embedded in water/btl{1..6}_{fr,en}.bin).
  - Palette leak & corruption fixes in party6_palette_pool.py (INIT reset),
    party6_runtime.py (destroy DESCS release), and party6_battle_guest.py
    (CLEANUP/ROLLBACK guest descriptor release).
"""
from build_mod import asm
from party6_battle_ui_selection import BASE as SELECTION, ORDER_OFFSET

BASE = 0x023D1000
SIZE = 0x1000
END = BASE + SIZE

# Resident scratch/data area inside the 4 KiB page (0x023D1E00..0x023D2000).
DATA_BASE = BASE + 0x0E00
WARP_BUF = DATA_BASE + 0x00      # 24 bytes: 6 actor pointers for ov17 0x021C48F0
ARROW_COLORS = DATA_BASE + 0x20  # 16 bytes: 7 halfwords for ov26 [sp+#0x58]
ARROW_ALLIES = DATA_BASE + 0x30  # 16 bytes: 7 halfwords for ov26 [sp+#0x50]
ARROW_FLAGS = DATA_BASE + 0x40   # 16 bytes: 7 halfwords for ov26 [sp+#0x48]
GUARD_ADDR = END - 16
GUARD_BYTES = b"LOT1-FIXES-END!!"

SIDE = 0x023DBF00
ORDER_6 = 0x023DB000
ORDER_PTR_MINUS_6C = SELECTION + ORDER_OFFSET - 0x6C

# ---------------------------------------------------------------------------
# Group A: Standard `cmp reg, #3` -> recognize 233 and 234 as player IDs.
# Every site below was verified against installed v16 disassembly.
# ---------------------------------------------------------------------------
IS_PLAYER_SITES = [
    # --- overlay25: HP/MP UI sync & hit/KO reactions ---
    ("overlay25", 0x021DADA4, "r4", "ov25 hit-impact UI HP/MP sync 1"),
    ("overlay25", 0x021DAEE4, "r4", "ov25 hit-impact UI HP/MP sync 2"),
    ("overlay25", 0x021E9E58, "r6", "ov25 MP UI sync 1"),
    ("overlay25", 0x021E9F54, "r7", "ov25 MP UI sync 2"),
    ("overlay25", 0x021D9CC4, "r4", "ov25 hit/KO reaction 1"),
    ("overlay25", 0x021DA468, "r4", "ov25 hit/KO reaction 2"),
    ("overlay25", 0x021DAB64, "r4", "ov25 hit/KO reaction 3"),
    # --- overlay25: Battle message names (fixes "@") ---
    ("overlay25", 0x021EDC54, "r6", "ov25 battle text name 1"),
    ("overlay25", 0x021EDCD4, "r7", "ov25 battle text name 2"),
    ("overlay25", 0x021EDD58, "r7", "ov25 battle text name 3"),
    ("overlay25", 0x021EDE5C, "r6", "ov25 battle text name 4"),
    ("overlay25", 0x021ED958, "r8", "ov25 battle text name 5"),
    ("overlay25", 0x021EDFA0, "r1", "ov25 battle text name 6"),
    ("overlay25", 0x021E5ED8, "r6", "ov25 battle script name slot setter"),
    # --- overlay25: Spell & skill casting animations / VFX / camera ---
    ("overlay25", 0x021EB4F8, "r4", "ov25 load %sbm.chr battle magic motion"),
    ("overlay25", 0x021DC044, "r0", "ov25 load actskl.nsarc instead of actetc.nsarc"),
    ("overlay25", 0x021E51C8, "r0", "ov25 BACT script player branch 1"),
    ("overlay25", 0x021E51F0, "r0", "ov25 BACT script player branch 2"),
    ("overlay25", 0x021E8698, "r5", "ov25 BACT casting pose"),
    ("overlay25", 0x021E6F94, "r5", "ov25 BACT animation end wait"),
    ("overlay25", 0x021E8EA4, "r0", "ov25 spell VFX/camera setup 1"),
    ("overlay25", 0x021E8F1C, "r1", "ov25 spell VFX/camera setup 2"),
    ("overlay25", 0x021E8FC0, "r0", "ov25 spell VFX/camera setup 3"),
    ("overlay25", 0x021E9454, "r0", "ov25 spell VFX/camera setup 4"),
    ("overlay25", 0x021E3FA8, "r0", "ov25 action camera framing 1"),
    ("overlay25", 0x021E4010, "r0", "ov25 action camera framing 2"),
    # --- overlay24: Post-damage / death messages ---
    ("overlay24", 0x021DAF5C, "r9", "ov24 post-damage/death msg 1"),
    ("overlay24", 0x021DAFC0, "r9", "ov24 post-damage/death msg 2"),
    ("overlay24", 0x021DAFE4, "r0", "ov24 post-damage/death msg 3"),
    ("overlay24", 0x021DB1B0, "r9", "ov24 post-damage/death msg 4"),
    ("overlay24", 0x021DB268, "r9", "ov24 post-damage/death msg 5"),
    # --- overlay0: KO handlers, camera, 2D card flash ---
    ("overlay0", 0x0215564C, "r5", "ov0 KO handler 1"),
    ("overlay0", 0x0215519C, "r4", "ov0 KO handler 2"),
    ("overlay0", 0x0216DF5C, "r9", "ov0 action camera framing"),
    ("overlay0", 0x02175060, "r8", "ov0 2D card flash player check"),
    # --- overlay26: 3D target arrow player checks ---
    ("overlay26", 0x021DE0EC, "r9", "ov26 3D arrow target check 1"),
    ("overlay26", 0x021DE364, "r7", "ov26 3D arrow target check 2"),
]

# ---------------------------------------------------------------------------
# Group D: 5 unpatched SIDE (0x023DBF00) read/count loops in overlay17.
# ---------------------------------------------------------------------------
OV17_SIDE_READS = [
    (0x021BD7FC, "r8", "r11", "ldrb r8, [r0, #0xf78]", "ov17 door/room entry order read"),
    (0x021C3E70, "r9", "r7",  "ldrb r9, [r0, #0xf78]", "ov17 pos-sync/battle-pos order read"),
    (0x0219222C, "r1", "r7",  "ldrb r1, [r4, r7]",     "ov17 Zoom/Evac/event order read"),
    (0x0219C688, "r1", "r5",  "ldrb r1, [r0, #0xf78]", "ov17 room/zone sync order read"),
    (0x0219C20C, "r1", "r4",  "ldrb r1, [r0, #0xf78]", "ov17 room follower flags order read"),
]

OV17_SIDE_COUNTS = [
    (0x021BDB44, "ldrb r0, [r0, #0xf7c]", "ov17 door/room entry order count"),
    (0x021C3F14, "ldrb r0, [r5, #0xf7c]", "ov17 pos-sync/battle-pos order count"),
    (0x0219229C, "ldrb r0, [r6, #0xf7c]", "ov17 Zoom/Evac/event order count"),
    (0x0219C6B0, "ldrb r0, [r7, #0xf7c]", "ov17 room/zone sync order count"),
    (0x0219C250, "ldrb r0, [r5, #0xf7c]", "ov17 room follower flags order count"),
]


def build_section():
    """Compile the 8 KiB resident section and return (payload, patches, layout).

    Each patch entry is (module, address, new_bytes, old_bytes, purpose).
    """
    payload = bytearray(SIZE)
    patches = []
    layout = {}
    cursor = BASE

    def emit(name, source):
        nonlocal cursor
        code = asm(source + "; .ltorg", cursor)
        assert len(code) % 4 == 0
        end = cursor + len(code)
        assert end <= DATA_BASE, (name, hex(cursor), hex(end), hex(DATA_BASE))
        payload[cursor - BASE : end - BASE] = code
        addr = cursor
        layout[name] = (addr, len(code))
        cursor = end
        return addr

    def add_patch(module, at, new_asm, old_asm, purpose):
        new_b = asm(new_asm, at)
        old_b = asm(old_asm, at)
        assert len(new_b) == len(old_b), (module, hex(at), len(new_b), len(old_b))
        patches.append((module, at, new_b, old_b, purpose))

    # ------------------------------------------------------------------
    # Group A: `is_player` trampolines (0..3, 233, 234)
    # ------------------------------------------------------------------
    for module, at, reg, purpose in IS_PLAYER_SITES:
        stub = emit(
            f"is_player_{module}_{at:08x}",
            f"""
                push {{ip}}
                mov ip, {reg}
                cmp ip, #233
                cmpne ip, #234
                moveq ip, #0
                cmp ip, #3
                pop {{ip}}
                b {at + 4}
            """,
        )
        add_patch(module, at, f"b {stub}", f"cmp {reg}, #3", purpose)

    # ------------------------------------------------------------------
    # Group B: overlay0 loop expansions & 2D card focus/shift/flash/popup
    # ------------------------------------------------------------------
    # 1. sync_ui_from_battle_status (0x0216264C: add r5, r5, #1; cmp r5, #4)
    stub = emit(
        "ov0_sync_ui_advance",
        """
            cmp r5, #3
            moveq r5, #233
            addne r5, r5, #1
            b 0x02162650
        """,
    )
    add_patch("overlay0", 0x0216264C, f"b {stub}", "add r5, r5, #1", "ov0 sync_ui advance 0..3,233,234")
    add_patch("overlay0", 0x02162650, "cmp r5, #235", "cmp r5, #4", "ov0 sync_ui upper bound 235")

    # 2. party_wipe check (0x02168A2C: add r9, r9, #1; cmp r9, #4)
    stub = emit(
        "ov0_party_wipe_advance",
        """
            cmp r9, #3
            moveq r9, #233
            addne r9, r9, #1
            b 0x02168A30
        """,
    )
    add_patch("overlay0", 0x02168A2C, f"b {stub}", "add r9, r9, #1", "ov0 party_wipe advance 0..3,233,234")
    add_patch("overlay0", 0x02168A30, "cmp r9, #235", "cmp r9, #4", "ov0 party_wipe upper bound 235")

    # 3. 2D card target X-shift (0x02174FC0)
    stub = emit(
        "ov0_card_shift_order",
        f"""
            ldr r0, ={ORDER_PTR_MINUS_6C}
            add r0, r0, r4
            b 0x02174FDC
        """,
    )
    add_patch("overlay0", 0x02174FD8, f"b {stub}", "add r0, r5, r4", "ov0 2D card shift read 7-entry order")
    add_patch("overlay0", 0x02175018, "cmp r4, #7", "cmp r4, #4", "ov0 2D card shift loop 7 entries")

    # 4. 2D card update 0x02170B0C (0x021754FC)
    stub = emit(
        "ov0_card_update_order",
        f"""
            ldr r0, ={ORDER_PTR_MINUS_6C}
            add r0, r0, r4
            b 0x02175514
        """,
    )
    add_patch("overlay0", 0x02175510, f"b {stub}", "add r0, r6, r4", "ov0 2D card update read 7-entry order")
    add_patch("overlay0", 0x02175538, "cmp r4, #7", "cmp r4, #4", "ov0 2D card update loop 7 entries")

    # 5. 2D card flash 0x02170460 (0x02175024) — guard 0x02174e50 to r8 < 4 for Lot 1
    stub = emit(
        "ov0_card_flash_order",
        f"""
            ldr r0, ={ORDER_PTR_MINUS_6C}
            add r0, r0, r7
            b 0x0217504C
        """,
    )
    add_patch("overlay0", 0x02175048, f"b {stub}", "add r0, sl, r7", "ov0 2D card flash read 7-entry order")
    stub = emit(
        "ov0_card_flash_pal_guard",
        """
            cmp r8, #4
            bhs skip_pal
            bl 0x02174E50
          skip_pal:
            b 0x0217509C
        """,
    )
    add_patch("overlay0", 0x02175098, f"b {stub}", "bl 0x02174E50", "ov0 2D card flash guard palette slot < 4")
    add_patch("overlay0", 0x021750A0, "cmp r7, #7", "cmp r7, #4", "ov0 2D card flash loop 7 entries")

    # 6. Ally target popup window 0x12 Y clamp (0x0217998C)
    #    6-ally target window is 14 tiles tall on a 24-tile screen -> clamp Y <= 9
    #    so all 6 ally names (Water..Ally6) + bottom border stay 100% visible even for Ally 6!
    stub = emit(
        "ov0_ally_popup_y_clamp",
        """
            asr r0, r5, #3
            cmp r0, #9
            movgt r0, #9
            b 0x02179990
        """,
    )
    add_patch("overlay0", 0x0217998C, f"b {stub}", "asr r0, r5, #3", "ov0 clamp ally target popup Y to <= 9 tiles")

    # ------------------------------------------------------------------
    # Group C: overlay26 3D target arrows (0x021DDE24..0x021DE678)
    # ------------------------------------------------------------------
    stub = emit(
        "ov26_arrow_colors_zero",
        f"""
            ldr r0, ={ARROW_COLORS}
            mov r1, #14
            b 0x021DDE2C
        """,
    )
    add_patch("overlay26", 0x021DDE24, f"b {stub}", "add r0, sp, #0x58", "ov26 zero 7-entry ARROW_COLORS")

    stub = emit(
        "ov26_arrow_colors_r6",
        f"""
            ldr r6, ={ARROW_COLORS}
            b 0x021DDE40
        """,
    )
    add_patch("overlay26", 0x021DDE3C, f"b {stub}", "add r6, sp, #0x58", "ov26 r6 = ARROW_COLORS")

    stub = emit(
        "ov26_arrow_colors_store",
        """
            mov r0, r5
            cmp r0, #233
            moveq r0, #4
            cmp r0, #234
            moveq r0, #5
            cmp r0, #206
            moveq r0, #6
            lsl r0, r0, #1
            add r1, r4, r1, lsl #5
            ldrh r1, [r1, #0x1e]
            strh r1, [r6, r0]
            b 0x021DDE74
        """,
    )
    add_patch("overlay26", 0x021DDE64, f"bne {stub}", "lslne r0, r5, #1", "ov26 store compact arrow color 0..6")

    stub = emit(
        "ov26_arrow_colors_advance",
        """
            cmp r5, #3
            moveq r5, #233
            beq 0x021DDE80
            cmp r5, #234
            moveq r5, #206
            beq 0x021DDE80
            cmp r5, #206
            moveq r5, #255
            beq 0x021DDE80
            add r5, r5, #1
            b 0x021DDE80
        """,
    )
    add_patch("overlay26", 0x021DDE74, f"b {stub}", "add r0, r5, #1", "ov26 advance color loop 0..3,233,234,206")
    add_patch("overlay26", 0x021DDE80, "cmp r5, #255", "cmp r5, #4", "ov26 color loop bound 255")

    stub = emit(
        "ov26_arrow_allies_init",
        f"""
            ldr r2, ={ARROW_ALLIES}
            mov r1, #7
            mvn r0, #0
          fill_allies:
            strh r0, [r2], #2
            subs r1, r1, #1
            bne fill_allies
            b 0x021DDEA4
        """,
    )
    add_patch("overlay26", 0x021DDE8C, f"b {stub}", "add r2, sp, #0x50", "ov26 init 7-entry ARROW_ALLIES to -1")

    stub = emit(
        "ov26_arrow_allies_call",
        f"""
            ldr r1, ={ARROW_ALLIES}
            mov r2, #7
            b 0x021DDEB0
        """,
    )
    add_patch("overlay26", 0x021DDEA8, f"b {stub}", "add r1, sp, #0x50", "ov26 pass 7-entry ARROW_ALLIES to 0x0215e9fc")

    stub = emit(
        "ov26_arrow_flags_zero",
        f"""
            ldr r0, ={ARROW_FLAGS}
            mov r1, #14
            b 0x021DDEF8
        """,
    )
    add_patch("overlay26", 0x021DDEF0, f"b {stub}", "add r0, sp, #0x48", "ov26 zero 7-entry ARROW_FLAGS")

    for name, at, reg, buf, old_off in (
        ("ov26_arrow_allies_r0_1", 0x021DDF1C, "r0", ARROW_ALLIES, 0x50),
        ("ov26_arrow_flags_r0_1",  0x021DDFE8, "r0", ARROW_FLAGS,  0x48),
        ("ov26_arrow_flags_r1_2",  0x021DE080, "r1", ARROW_FLAGS,  0x48),
        ("ov26_arrow_flags_r0_3",  0x021DE104, "r0", ARROW_FLAGS,  0x48),
        ("ov26_arrow_allies_r0_2", 0x021DE20C, "r0", ARROW_ALLIES, 0x50),
        ("ov26_arrow_colors_r2_1", 0x021DE4F8, "r2", ARROW_COLORS, 0x58),
        ("ov26_arrow_colors_r1_2", 0x021DE5E0, "r1", ARROW_COLORS, 0x58),
    ):
        stub = emit(
            name,
            f"""
                ldr {reg}, ={buf}
                b {at + 4}
            """,
        )
        add_patch("overlay26", at, f"b {stub}", f"add {reg}, sp, #0x{old_off:x}", f"ov26 redirect sp+#0x{old_off:x}")

    # Signed-byte (ldrsb) actor checks at 0x021DDF60 & 0x021DE25C
    for name, at, done_at in (
        ("ov26_arrow_signed_player_1", 0x021DDF60, 0x021DDF70),
        ("ov26_arrow_signed_player_2", 0x021DE25C, 0x021DE26C),
    ):
        stub = emit(
            name,
            f"""
                cmp r0, #233
                cmpne r0, #234
                cmnne r0, #23
                cmnne r0, #22
                moveq r1, #1
                beq {done_at}
                cmp r0, #0
                blt {done_at}
                cmp r0, #3
                movle r1, #1
                b {done_at}
            """,
        )
        add_patch("overlay26", at, f"b {stub}", "cmp r0, #0", f"ov26 signed/unsigned player check at 0x{at:08x}")

    # Compact color index at 0x021DE398 (r0 = actor ID from [sp, #4])
    stub = emit(
        "ov26_arrow_color_idx",
        """
            cmp r0, #233
            moveq r0, #4
            cmp r0, #234
            moveq r0, #5
            cmp r0, #206
            moveq r0, #6
            cmp r0, #7
            movhs r0, #0
            lsl r0, r0, #1
            b 0x021DE39C
        """,
    )
    add_patch("overlay26", 0x021DE398, f"b {stub}", "lsl r0, r0, #1", "ov26 map actor ID to compact color index")

    # ------------------------------------------------------------------
    # Group D: overlay17 wall-clipping / battle-exit / follow-target fixes
    # ------------------------------------------------------------------
    # 1. 5 unpatched SIDE read/count loops in overlay17 (zero-clobber stubs)
    for at, reg, idx, old_ins, purpose in OV17_SIDE_READS:
        cond_old = old_ins.replace("ldrb ", "ldrbne ")
        stub = emit(
            f"ov17_side_read_{at:08x}",
            f"""
                push {{r3, ip}}
                ldr ip, ={SIDE}
                ldrb r3, [ip, #7]
                cmp r3, #1
                ldrbeq {reg}, [ip, {idx}]
                {cond_old}
                pop {{r3, ip}}
                b {at + 4}
            """,
        )
        add_patch("overlay17", at, f"b {stub}", old_ins, purpose)

    for at, old_ins, purpose in OV17_SIDE_COUNTS:
        cond_old = old_ins.replace("ldrb ", "ldrbne ")
        stub = emit(
            f"ov17_side_count_{at:08x}",
            f"""
                push {{r3, ip}}
                ldr ip, ={SIDE}
                ldrb r3, [ip, #7]
                cmp r3, #1
                ldrbeq r0, [ip, #6]
                {cond_old}
                pop {{r3, ip}}
                b {at + 4}
            """,
        )
        add_patch("overlay17", at, f"b {stub}", old_ins, purpose)

    # 2. 6th warp handler ov17 0x021C48F0 (redirect sp+#0x90 -> WARP_BUF, scan 0..3,233,234)
    stub = emit(
        "ov17_warp_buf_sl",
        f"""
            ldr sl, ={WARP_BUF}
            b 0x021C49C4
        """,
    )
    add_patch("overlay17", 0x021C49C0, f"b {stub}", "add sl, sp, #0x90", "ov17 warp handler use 6-slot WARP_BUF (write)")

    stub = emit(
        "ov17_warp_buf_r0",
        f"""
            ldr r0, ={WARP_BUF}
            b 0x021C4A38
        """,
    )
    add_patch("overlay17", 0x021C4A34, f"b {stub}", "add r0, sp, #0x90", "ov17 warp handler use 6-slot WARP_BUF (read)")

    stub = emit(
        "ov17_warp_advance",
        """
            cmp r4, #3
            moveq r4, #233
            addne r4, r4, #1
            b 0x021C49F0
        """,
    )
    add_patch("overlay17", 0x021C49EC, f"b {stub}", "add r4, r4, #1", "ov17 warp handler scan 0..3,233,234")
    add_patch("overlay17", 0x021C49F0, "cmp r4, #235", "cmp r4, #4", "ov17 warp handler upper bound 235")

    # 3. ov17 0x021907DC (battle-exit / map-transition OLD_ORDER wrapper -> 6-slot ORDER_6)
    add_patch("overlay17", 0x021907E0, "sub sp, sp, #0x24", "sub sp, sp, #0x1c", "ov17 0x021907DC expand stack for 6-word output")
    add_patch("overlay17", 0x021907F8, "ldr ip, [sp, #0x28]", "ldr ip, [sp, #0x20]", "ov17 0x021907DC adjust 5th arg offset")
    add_patch("overlay17", 0x0219080C, f"bl {ORDER_6}", "bl 0x02190884", "ov17 0x021907DC route to 6-slot order")
    add_patch("overlay17", 0x02190810, "add sp, sp, #0x24", "add sp, sp, #0x1c", "ov17 0x021907DC restore expanded stack")

    # 4. arm9 0x02039870 (unsigned follow target so 233 != -23, while 0xFF -> -1)
    stub = emit(
        "arm9_unsigned_follow_target",
        """
            ldrb r0, [r0, #0xc8]
            cmp r0, #0xff
            mvneq r0, #0
            bx lr
        """,
    )
    add_patch("arm9", 0x02039874, f"b {stub}", "ldrsb r0, [r0, #0xc8]", "arm9 unsigned follow target (233/234 positive, 0xFF -> -1)")

    # 5. runtime.destroy (0x023DC600) — release DESCS[0] & DESCS[1] before clearing STATE
    # Placed in Lot 1 resident page so it never encroaches on guest.CLEANUP at 0x023DC684.
    stub = emit(
        "runtime_destroy_release_descs",
        """
            push {r4-r8, lr}
            ldr r4, =0x023DD400
            ldr r0, [r4, #4]
            cmp r0, #2
            cmpne r0, #4
            bne 0x023DC604
            ldr r0, =0x023DE200
            bl 0x0207DF60
            ldr r0, =0x023DE280
            bl 0x0207DF60
            b 0x023DC604
        """,
    )
    add_patch("sec3", 0x023DC600, f"b {stub}", "push {r4-r8, lr}", "runtime.destroy release DESCS[0..1] palette leases")

    # Write guard signature at end of 8 KiB resident section
    payload[GUARD_ADDR - BASE : GUARD_ADDR - BASE + len(GUARD_BYTES)] = GUARD_BYTES
    layout["_meta"] = {
        "base": hex(BASE),
        "code_end": hex(cursor),
        "code_bytes": cursor - BASE,
        "code_budget": DATA_BASE - BASE,
        "data_base": hex(DATA_BASE),
        "end": hex(END),
        "patch_count": len(patches),
    }
    return bytes(payload), patches, layout
