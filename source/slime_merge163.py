"""Build 163: fix Slime Stack / King Slime transformation & monster summon stall (Issue #70).

In Build 162, dual_others.py wrote 488 bytes of left-hand attack code at 0x021E75A4..0x021E778C in
ov025, assuming 0x021E75A4..0x021E7890 was all unused script command 0x62. Command 0x62 actually
ends at 0x021E771C, and 0x021E771C..0x021E7890 is a live battle helper called by:
  - ov025 @ 0x021E7A2C (Slimes merging into a Slime Stack [action 794] or King Slime [action 339])
  - ov025 @ 0x021E7C8C (monster split / transformation / reinforcement handling)

This restores ov025 0x021E75A4..0x021E778C to exact vanilla bytes from the clean game, relocates
dual_others.py's 488-byte ARM helper cleanly to the end of ov025 (0x021F00D8..0x021F02C0, leaving
>63 KiB headroom before ov031 @ 0x02200160, zero extra RAM), and updates its two hooks at
0x021E3B70 (BOTH_AT) and 0x021ECCD0 (HITS).
"""
import dual_others

OV25_BASE = 0x021D8A40
OV31_BASE = 0x02200160
LIVE_HELPER = 0x021E771C


def assemble_dual_code(start, asm):
    """Assemble dual_others._code()'s four ARM routines (`times`, `blow`, `both`, `hand`) at `start`."""
    at, places, blob = start, {}, bytearray()

    def add(name, text):
        nonlocal at
        code = asm(text, at)
        places[name] = at
        blob.extend(code)
        at += len(code)

    add("times", "push {r4,lr}; ldr r0,[r0,#0x10]; cmp r0,#0; beq no; ldrh r4,[r0,#0x20]; bl 0x0200f398; cmp r0,#0; beq no; "
        "mov r1,r4; bl 0x0200ff2c; cmp r0,#0; beq no; ldr r4,[r0,#0x150]; mov r0,r4; bl 0x020850e0; mov r1,r4; no: pop {r4,pc}")
    add("blow", "push {r3-r9,lr}; mov r7,r0; mov r8,r1; mov r4,#0; mov r5,#0; mov r9,#0; bl 0x021600f8; cmp r0,#0; beq end; "
        "bl 0x0215ffa0; mov r6,r0; "
        "next: mov r0,r7; mov r1,r5; bl 0x021600f8; cmp r0,#0; beq all; bl 0x0215ffa0; cmp r0,r6; bne other; "
        "add r4,r4,#1; cmp r5,r8; addlo r9,r9,#1; other: add r5,r5,#1; b next; "
        f"all: mov r0,r7; bl {places['times']}; mul r1,r9,r0; mov r0,#0; "
        "less: subs r1,r1,r4; addhs r0,r0,#1; bhs less; end: pop {r3-r9,pc}")
    add("both", f"mov r0,r4; bl {places['times']}; cmp r0,#0; beq no; add r1,r1,#0x200; ldrh r0,[r1,#0xac]; "
        "ldrh r2,[r1,#0xcc]; ldr r7,[r5,#0xc]; lsr r7,r7,#12; cmp r7,#0x4a00; blo blows; "
        "sub r2,r2,r7; cmp r2,#100; blo yes; no: b 0x021e3c20; "
        "blows: cmp r7,#4; beq boss; cmp r7,#3; moveq r7,#1; beq count; sub r3,r2,#0x5000; sub r3,r3,#0xdc; cmp r3,#100; blo count; "
        "cmp r7,#1; bne count; sub r0,r0,#0x5000; sub r0,r0,#0xdc; cmp r0,#100; blo no; "
        f"count: mov r6,#1; next: ldrb r0,[r4,#9]; cmp r6,r0; bhs no; mov r0,r4; mov r1,r6; bl {places['blow']}; "
        "add r6,r6,#1; cmp r0,r7; blo next; yes: b 0x021e3a64; "
        "boss: mov r0,r4; mov r1,#0; bl 0x021600f8; cmp r0,#0; beq yes; ldrsh r7,[r0,#0xe]; bl 0x0200f398; mov r1,r7; "
        "bl 0x0200fe78; cmp r0,#0; ldrne r0,[r0,#0x148]; cmp r0,#0; beq yes; ldrb r0,[r0,#0x27]; tst r0,#0x10; beq yes; b no")
    add("hand", "cmp r4,#1; bne on; ldrh r0,[r5,#0x26]; ands r10,r0,#0xc0; beq on; mov r0,#1; strb r0,[r11,#0x311]; "
        f"ldr r0,[r5]; mov r1,r9; bl {places['blow']}; add r0,r0,#1; cmp r0,r10,lsr #6; bne 0x021ed070; "
        "on: cmp r4,#1; b 0x021eccd4")
    return bytes(blob), places


def apply(source, clean, mod):
    """Restore ov025 0x021E75A4..0x021E778C from `clean` and relocate dual_others code to end of ov025."""
    asm = mod.asm
    rom = mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    vanilla = mod.ndspy.rom.NintendoDSRom.fromFile(str(clean))
    ovs = rom.loadArm9Overlays()
    ov25 = ovs[25]
    ov25_clean = vanilla.loadArm9Overlays([25])[25]
    assert ov25.ramAddress == ov25_clean.ramAddress == OV25_BASE and ov25.bssSize == 0

    data = bytearray(ov25.data)
    clean_data = bytes(ov25_clean.data)
    old_code, old_places = assemble_dual_code(dual_others.CODE, asm)
    off = dual_others.CODE - OV25_BASE
    assert dual_others.CODE + len(old_code) > LIVE_HELPER
    assert bytes(data[off : off + len(old_code)]) == old_code, "Expected Build 162 dual_others block in ov025"

    # 1. Restore exact vanilla bytes (including the live helper at 0x021E771C..0x021E778C)
    restored = clean_data[off : off + len(old_code)]
    assert restored[:4].hex() == dual_others.CODE_WAS
    assert restored[LIVE_HELPER - dual_others.CODE : LIVE_HELPER - dual_others.CODE + 4].hex() == "f84f2de9"
    data[off : off + len(old_code)] = restored

    # 2. Relocate dual_others code to the aligned end of ov025 (well below ov031 @ 0x02200160)
    data += bytes(-len(data) % 4)
    new_start = OV25_BASE + len(data)
    new_code, new_places = assemble_dual_code(new_start, asm)
    assert len(new_code) == len(old_code) and new_start + len(new_code) <= OV31_BASE
    data += new_code

    # 3. Re-point both hooks in ov025 cleanly
    for site, name in ((dual_others.BOTH_AT, "both"), (dual_others.HITS, "hand")):
        mod._patch_buf142(
            data, OV25_BASE, site,
            asm(f"b {old_places[name]}", site),
            asm(f"b {new_places[name]}", site),
            f"ov025 relocate dual_others {name}",
        )

    ov25.data = bytes(data)
    ov25.ramSize = len(data)
    rom.files[ov25.fileID] = ov25.save(compress=ov25.compressed)
    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(ovs)
    rom.saveToFile(str(source))
    return dict(
        restored_range=[hex(dual_others.CODE), hex(dual_others.CODE + len(old_code))],
        relocated_range=[hex(new_start), hex(new_start + len(new_code))],
        places={k: hex(v) for k, v in new_places.items()},
        ov25_end=hex(OV25_BASE + len(data)),
        ov25_headroom=OV31_BASE - (OV25_BASE + len(data)),
    )
