# Historical Water’s Edition patch source. See README.md in this directory.
"""v26 battle model, weapon restoration & AoE group-shot visibility fixes.

Zero ArenaHi change: places only 48 bytes (3 x 16-byte loop step trampolines)
inside sec[7]'s empty gap 0x023D1D80..0x023D1DB0. All overlay0 and overlay25
fixes are 100% in-place.

Covers:
  1. Weapon & shield restoration for slots 5, 6 & guest (ov0 0x021639b4) — fixes
     allies 5 & 6 losing their weapon model after Fisticuffs/Item/Psyche Up/skills
     hide the weapon during an animation.
  2. Field equipment model reload (ov17 0x0218f758), VRAM texture re-upload
     (ov17 0x0218f79c), and battle entry/exit material reset (ov17 0x021901ac)
     for all 6 permanent allies (0..3, 233, 234).
  3. Show/hide all battle allies (ov0 0x02163b90) via existing 7-ally stepper
     at 0x023d9aa0 (0..3 -> 206 -> 233 -> 234).
  4. BACT visibility & group-shot selectors (ov0 0x0218177c selectors 0x00..0x03,
     ov0 0x02181b4c selector 0x33, ov0 0x02181cbc selector 0x26) — fixes allies
     disappearing during enemy AoE group camera shots.
  5. BACT AoE 3D VFX orientation (ov25 0x021e4314 & 0x021e4368) when target[0]
     is ally 5, ally 6, or guest (233, 234, 206).
"""
from build_mod import asm

TRAMP_BASE = 0x023D1D80
TRAMP_LIMIT = 0x023D1E00

STEP_R5 = TRAMP_BASE + 0x00  # ov17 0x0218f788 -> 0x0218f78c
STEP_R7 = TRAMP_BASE + 0x10  # ov17 0x0218f7fc -> 0x0218f800
STEP_R8 = TRAMP_BASE + 0x20  # ov17 0x02190220 -> 0x02190224

EXISTING_STEP_R6_7ALLIES = 0x023D9AA0


def compiled():
    out = []
    for addr, reg, ret in (
        (STEP_R5, "r5", 0x0218F78C),
        (STEP_R7, "r7", 0x0218F800),
        (STEP_R8, "r8", 0x02190224),
    ):
        code = asm(
            f"""
            cmp {reg}, #3
            moveq {reg}, #233
            addne {reg}, {reg}, #1
            b 0x{ret:08X}
            """,
            addr,
        )
        assert len(code) == 16, (hex(addr), len(code))
        assert addr + len(code) <= TRAMP_LIMIT
        out.append((addr, code))
    return out


def patches():
    out = []

    def add(mod, at, new_src, old_src, label):
        nb = asm(new_src, at)
        ob = asm(old_src, at)
        assert len(nb) == len(ob), (label, len(nb), len(ob))
        out.append((mod, at, nb, ob, label))

    # 1. ov0 0x021639b4: restore_allies_weapons_and_shields (4 -> 7 allies)
    add("overlay0", 0x021639B8, "sub sp, sp, #0x10", "sub sp, sp, #8", "ov0 restore weapons sp alloc")
    add("overlay0", 0x021639D0, "mov r2, #7", "mov r2, #4", "ov0 restore weapons ally cap=7")
    add("overlay0", 0x02163A74, "add sp, sp, #0x10", "add sp, sp, #8", "ov0 restore weapons sp free")

    # 2. ov0 0x02163b90: show/hide all battle allies (reuse 7-ally stepper at 0x023d9aa0)
    add("overlay0", 0x02163BFC, f"bl 0x{EXISTING_STEP_R6_7ALLIES:08X}", "add r6, r6, #1", "ov0 show/hide step 7 allies")
    add("overlay0", 0x02163C00, "cmp r6, #234", "cmp r6, #3", "ov0 show/hide bound 234")

    # 3. ov17 6-permanent-ally equipment/VRAM/material loops (0..3, 233, 234)
    add("overlay17", 0x0218F788, f"b 0x{STEP_R5:08X}", "add r5, r5, #1", "ov17 reload equip step 6")
    add("overlay17", 0x0218F78C, "cmp r5, #235", "cmp r5, #4", "ov17 reload equip bound 235")

    add("overlay17", 0x0218F7FC, f"b 0x{STEP_R7:08X}", "add r7, r7, #1", "ov17 reupload vram step 6")
    add("overlay17", 0x0218F800, "cmp r7, #235", "cmp r7, #4", "ov17 reupload vram bound 235")

    add("overlay17", 0x02190220, f"b 0x{STEP_R8:08X}", "add r8, r8, #1", "ov17 reset materials step 6")
    add("overlay17", 0x02190224, "cmp r8, #235", "cmp r8, #4", "ov17 reset materials bound 235")

    # 4. ov0 0x0218177c: BACT selectors 0x00..0x03 (same side / opposing side)
    add(
        "overlay0",
        0x021817D8,
        """
        cmp r1, #4
        blo 0x021817F8
        cmp r1, #233
        cmpne r1, #234
        cmpne r1, #206
        bne 0x02181810
        nop
        nop
        """,
        """
        cmp r1, #0
        blt 0x021817EC
        cmp r1, #3
        movle r2, #1
        ble 0x021817F0
        mov r2, #0
        cmp r2, #0
        beq 0x02181810
        """,
        "ov0 BACT sel 0x00/0x01 ally check",
    )
    add(
        "overlay0",
        0x02181848,
        """
        cmp r1, #4
        blo 0x02181868
        cmp r1, #233
        cmpne r1, #234
        cmpne r1, #206
        bne 0x02181880
        nop
        nop
        """,
        """
        cmp r1, #0
        blt 0x0218185C
        cmp r1, #3
        movle r2, #1
        ble 0x02181860
        mov r2, #0
        cmp r2, #0
        beq 0x02181880
        """,
        "ov0 BACT sel 0x02/0x03 ally check",
    )

    # 5. ov0 0x02181b4c: BACT selector 0x33 (AoE group targets/allies)
    add("overlay0", 0x02181B50, "sub sp, sp, #0x10", "sub sp, sp, #8", "ov0 BACT sel 0x33 sp alloc")
    add(
        "overlay0",
        0x02181BDC,
        """
        cmp r7, #4
        blo 0x02181BFC
        cmp r7, #233
        cmpne r7, #234
        cmpne r7, #206
        bne 0x02181C3C
        nop
        nop
        """,
        """
        cmp r7, #0
        blt 0x02181BF0
        cmp r7, #3
        movle r1, #1
        ble 0x02181BF4
        mov r1, #0
        cmp r1, #0
        beq 0x02181C3C
        """,
        "ov0 BACT sel 0x33 ally check",
    )
    add("overlay0", 0x02181C00, "mov r2, #7", "mov r2, #4", "ov0 BACT sel 0x33 ally cap=7")
    add("overlay0", 0x02181C64, "add sp, sp, #0x10", "add sp, sp, #8", "ov0 BACT sel 0x33 sp free")

    # 6. ov0 0x02181cbc: BACT selector 0x26 (all allies)
    add("overlay0", 0x02181CC0, "sub sp, sp, #0x10", "sub sp, sp, #8", "ov0 BACT sel 0x26 sp alloc")
    add("overlay0", 0x02181CCC, "mov r2, #7", "mov r2, #4", "ov0 BACT sel 0x26 ally cap=7")
    add("overlay0", 0x02181CFC, "add sp, sp, #0x10", "add sp, sp, #8", "ov0 BACT sel 0x26 sp free")

    # 7. ov25 0x021e41a0: BACT AoE 3D VFX orientation when target[0] is 233/234/206
    add(
        "overlay25",
        0x021E4314,
        """
        cmp r0, #4
        blo 0x021E4348
        cmp r0, #233
        cmpne r0, #234
        cmpne r0, #206
        beq 0x021E4348
        """,
        """
        cmp r0, #0
        blt 0x021E4324
        cmp r0, #3
        movle r2, #1
        cmp r2, #0
        bne 0x021E4348
        """,
        "ov25 BACT VFX offset mirror check",
    )
    add(
        "overlay25",
        0x021E4368,
        """
        mov r1, #0
        cmp r0, #4
        movlo r0, #233
        cmp r0, #233
        cmpne r0, #234
        cmpne r0, #206
        ldreq r0, [pc, #0xb8]
        movne r0, #0
        nop
        """,
        """
        mov r1, #0
        cmp r0, #0
        blt 0x021E437C
        cmp r0, #3
        movle r1, #1
        cmp r1, #0
        ldrne r0, [pc, #0xb8]
        mov r1, #0
        moveq r0, #0
        """,
        "ov25 BACT VFX 180-deg rotation check",
    )

    return out
