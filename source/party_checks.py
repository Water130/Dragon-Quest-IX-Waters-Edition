"""Build 148: more places that only knew four party members.

Each place is changed where it is. The instructions that were there have to match first."""
import struct
import zlib

GAME, MENU_FILE = 0x02000000, 0x02780000    # Where the ARM9 file and water/qmark.bin start in memory
OVERLAYS = {"menu": 2, "services": 3, "dqvc": 4, "field": 17}

# Damage while walking: poison, marsh and the three kinds of damage floor. The game's own loop only
# goes over the first four in line, and a second one hurt characters 5 and 6 in the marsh wherever
# they stood. The second one now does all five kinds of damage for the whole line, and the game's
# loop is only used without characters 5 and 6.
STEP, STEP_END, STEP_OLD = 0x027A9900, 0x027A9A00, 0x2B67CB87
STEP_LOOP, STEP_HURT, STEP_COUNTERS = 0x027A9A00, 0x027AA090, 0x027AA600
STEP_CODE = (
    # Which loop?
    ("start", f"""push {{r4,r5,r6,lr}}; mov r4,r0; mov r5,r1
        ldr r0,=0x023dbf00; ldrb r0,[r0,#7]; cmp r0,#1; bne game
        ldr r0,=0x023dfa60; ldm r0,{{r0,r1}}; orrs r0,r0,r1; beq game
        bl 0x0202ae28; bl 0x0202b7e8; cmp r0,#0; bne game
        mov r0,r4; mov r1,r5; pop {{r4,r5,r6,lr}}; b {STEP_LOOP}
        game: mov r0,r4; mov r1,r5; pop {{r4,r5,r6,lr}}; b 0x0208ab44; .ltorg"""),
    # Who is next, and where their two counters are. Characters 5 and 6 have their own.
    ("who", f"""push {{lr}}; bl 0x023d53e8; ldrb r9,[r0,r7]; cmp r9,#3; movls r11,r10; popls {{pc}}
        ldrb r0,[r10,#4]; ldrb r1,[r10,#6]; cmp r1,#0x50; moveq r0,#4
        ldr r11,={STEP_COUNTERS - 7 - 233}; add r11,r11,r0,lsl #1; pop {{pc}}; .ltorg"""),
    # The game shows the damage for the first four, the mod for everyone else.
    ("hurt", f"cmp r1,#3; cmpls r7,#3; ldrls r2,[r0]; ldrls pc,[r2,#4]; b {STEP_HURT}"),
)
STEP_EDITS = (
    (0x027A9A4C, "add r1,r11,r7; ldr r0,[sp,#8]; mov r9,r7", "mov r0,r0; bl {who}; ldr r0,[sp,#8]"),
    (0x027A9A88, "add r1,r9,#0xe9", "mov r1,r9"),
    (0x027A9A9C, "add r0,r10,#7; add r2,r10,r9", "add r0,r11,#7; add r2,r11,r9"),
    (0x027A9AD8, "add r0,r10,r9", "add r0,r11,r9"),
    (0x027A9AE8, "add r4,r10,#7", "add r4,r11,#7"),
    (0x027A9B38, "add r1,r9,#0xe9", "mov r1,r9"),
    (0x027A9B50, "ldr r2,[r0]; add r1,r9,#0xe9; ldr r2,[r2,#4]; mov r5,#1; blx r2",
        "mov r1,r9; mov r5,#1; bl {hurt}; mov r0,r0; mov r0,r0"),
    (0x027A9B88, "add r1,r10,#0x18", "add r1,r11,#0x18"),
    (0x027A9BA4, "mov r0,#2; cmp r7,r0", "bl 0x023d53e8; cmp r7,r1"),
)
STEP_CALLS = 0x0208B0CC, 0x0208B0E4, 0x0208B0F0, 0x0208B0FC     # Poison and the floors, the marsh went there already

# The camp menu keeps the last HP, MP and status it drew and draws the windows again when one of them
# changes, but only for IDs 0 to 3. The copies of characters 5 and 6 go behind the Modifiers page.
REDRAW, REDRAW_END = 0x02182B90, 0x02182BD0
REDRAW_CODE = """add r7,r9,r8,lsl #4; cmp r8,#4; blo 0x0200fe00
    adr r7,copies; add r7,r7,r8,lsl #4; sub r7,r7,#64; add r1,r8,#229; b 0x0200fe00
    copies: .word 0,0,0,0,0,0,0,0"""

# "... casts Heal": the text says who cast it and on whom, and the game waits for that before it shows
# the new HP and MP. It never got an answer for characters 5 and 6, so when one of them was healed or
# did the healing, the other one kept the old numbers and colour. Only the other one is sent then.
HEALED = 0x02161328
HEALED_OLD = """cmp r7,#0; str r0,[r4,#0x10]; blt 0x02161340; cmp r7,#3; movle r0,#1; ble 0x02161344; mov r0,#0
    cmp r0,#0; beq 0x02161374; add r0,r10,#0x1c00; ldrsb r0,[r0,#0x20]; cmp r0,#4; moveq r0,#9; add r1,r0,#1
    mov r0,#10; mla r2,r1,r0,r7; mov r0,r4; mov r1,#9"""
HEALED_NEW = """mov r2,r7; str r0,[r4,#0x10]; add r1,r7,#23; cmp r1,#1; movls r2,r8; cmp r2,#3; bhi 0x02161374
    mov r0,r8; cmp r8,#4; moveq r0,#9; add r1,r8,#23; cmp r1,#1; mvnls r0,#0; add r1,r0,#1
    mov r0,#10; mla r2,r1,r0,r2; mov r0,r4; mov r1,#9"""

# Loops over the party that stopped after the fourth in line, whoever that was: {first word of the
# loop: (its count, the list's register, the place's register)}
IN_LINE = {
    0x02086B24: (0x02086B80, "r9", "r7"),   # How many of an item the party has, held and worn (quests, shops)
    0x02086E0C: (0x02086E4C, "r5", "r7"),   # Take one of an item away (quests, the Krak Pot)
    0x02086D4C: (0x02086D84, "r6", "r5"),   # How many items everyone carries (how many you can buy)
    0x0207D054: (0x0207D0EC, "r6", "r7"),   # What doesn't fit in the bag goes to whoever has room
    0x02068618: (0x0206864C, "r4", "r5"),   # Is there a man in the party? (texts)
}

# How many of an item you can buy at the DQVC: 99 and everyone's places, less what's in the bag and
# carried. It comes with the size of the game's own party of four, so the others are added to that.
DQVC = 0x0215799C
DQVC_OLD = """push {r4,r5,r6,lr}; mov r6,r0; mov r5,r3; cmp r2,#8; mov r0,#0; blo no; cmp r2,#9; movls r3,#1; bls test
    no: mov r3,#0; test: cmp r3,#0; beq 0x02157a00; mov r0,r6; cmp r2,#9; addeq r0,r6,#0x204; addeq r0,r0,#0xc00
    bl 0x020a0b4c; mov r4,r0; mov r0,r6; bl 0x02086d30; lsl r1,r5,#3; add r1,r1,#0x63; add r0,r4,r0; sub r0,r1,r0
    pop {r4,r5,r6,pc}"""
DQVC_NEW = """push {r4,r5,r6,lr}; mov r6,r0; mov r5,r3; cmp r2,#8; cmpne r2,#9; movne r0,#0; bne 0x02157a00
    cmp r2,#9; addeq r0,r6,#0x204; addeq r0,r0,#0xc00; bl 0x020a0b4c; mov r4,r0; mov r0,r6; bl 0x02086d30
    add r4,r4,r0; bl 0x023d53e8; ldrb r2,[r6,#0xf7c]; add r5,r5,r1; sub r5,r5,r2
    rsb r0,r4,r5,lsl #3; add r0,r0,#0x63; pop {r4,r5,r6,pc}; mov r0,r0; mov r0,r0; mov r0,r0"""

# The lights of Evac and Zoom, where everyone vanishes. Both made a list of the first four and the
# guest, and kept who vanishes in one byte with bit 4 for the guest. Bits 5 and 6 are now characters
# 5 and 6, and both use one routine to go over the whole line.
# {where the list is made: (what was there, what it is now)}
LIGHT_LINE, LIGHT_WHO, LIGHT_WHO_FIELD = 0x021ABDC8, 0x021AD098, 0x021AD0A8
LIGHTS = {
    0x021ABDB8: (0x6AF56DC3, f"""bl {LIGHT_LINE}; str r1,[sp,#8]; strb r0,[r4,#0xd]; b 0x021abe80
        push {{r4,r5,r6,lr}}; mov r4,r2; mov r5,#0; mov r6,#0; mov r3,#1; bl 0x023d53e8
        next: ldrb r12,[r0,r6]; str r12,[r4,r6,lsl #2]; cmp r12,#4; subhs r12,r12,#228; orr r5,r5,r3,lsl r12
        add r6,r6,#1; cmp r6,r1; blt next
        bl 0x0200f398; mov r1,#206; bl 0x0200fd80; cmp r0,#0; beq done
        bl 0x0202ae28; bl 0x0202c518; cmp r0,#0; beq done
        mov r0,#206; str r0,[r4,r6,lsl #2]; add r6,r6,#1; orr r5,r5,#0x10
        done: mov r0,r5; mov r1,r6; pop {{r4,r5,r6,pc}}"""),
    0x021AD084: (0x3EF1B13B, f"""add r2,sp,#0x38; bl {LIGHT_LINE}; str r1,[sp,#0x14]; strb r0,[r10,#0x1e]; b 0x021ad114
        cmp r1,#5; cmpne r1,#6; addeq r1,r1,#228; b 0x0200fd80
        cmp r1,#5; cmpne r1,#6; addeq r1,r1,#228; b 0x0200fe00""" + "; mov r0,r0" * 23),
}
# Room for one light after the longer list, the game copies it
LIGHT_ROOM = {0x021ABEAC: "r9", 0x021AD198: "r7"}
# Loops over the bits: {who is it: (the end of the loop, its register)}
LIGHT_LOOPS = {
    0x021AC0B4: (0x021AC0CC, "r9"), 0x021AC180: (0x021AC198, "r10"),    # Evac
    0x021AD400: (0x021AD418, "r8"), 0x021AD4F8: (0x021AD510, "r6"),     # Zoom
    0x021AD83C: (0x021AD874, "r9"), 0x021AD998: (0x021AD9B0, "r8"), 0x021ADA68: (0x021ADA80, "r9"),
}
LIGHT_FIELD = 0x021AD83C, 0x021AD998    # These two ask 0x0200FE00


def _walking(patch, asm):
    names, code = {}, b""
    for name, text in STEP_CODE:
        names[name] = STEP + len(code)
        code += asm(text, names[name])
    patch("menu file", STEP, STEP_OLD, code.ljust(STEP_END - STEP, b"\0"))
    for at, old, new in STEP_EDITS:
        patch("menu file", at, old, new.format(**names))
    # The marsh loop's own counters become those of characters 5 and 6: two each for five kinds of
    # damage, and the same again 17 bytes later.
    patch("menu file", STEP_COUNTERS, struct.pack("<I3x4B21xII", 0x027AA620, *[0xFE] * 4, 0x0208AA38, STEP_HURT),
          bytes([0xFE] * 10).ljust(40, b"\0"))
    for at in STEP_CALLS:
        patch("arm9", at, "bl 0x0208ab44", "bl 0x023da2c4")


def _redraw(patch, asm):
    code = asm(REDRAW_CODE, REDRAW)
    assert len(code) <= REDRAW_END - REDRAW
    patch("menu", REDRAW, bytes(len(code)), code)
    patch("menu", 0x02154C58, "bl 0x0200fe00", f"bl {REDRAW}")
    patch("menu", 0x02154C68, "add r7,r9,r8,lsl #4", "mov r0,r0")
    patch("menu", 0x02154D30, "cmp r8,#4", "cmp r8,#6")
    patch("menu", HEALED, HEALED_OLD, HEALED_NEW)


def _in_line(patch, asm):
    for at, (count, party, place) in IN_LINE.items():
        patch("arm9", at, f"add r0,{party},{place}; ldrb r1,[r0,#0xf78]", f"ldrb r1,[r0,{place}]; mov r0,r0")
        patch("arm9", count, f"ldrb r0,[{party},#0xf7c]; cmp {place},r0", f"bl 0x023d53e8; cmp {place},r1")
    # An item from a chest or a quest goes to whoever has room
    patch("arm9", 0x0207D404, "add r0,r6,r7; add r0,r0,#0xf00; ldrsb r0,[r0,#0x78]",
          "ldrb r0,[r0,r7]; mov r0,r0; mov r0,r0")
    patch("arm9", 0x0207D4D0, "ldrb r0,[r6,#0xf7c]; cmp r7,r0", "bl 0x023d53e8; cmp r7,r1")
    patch("dqvc", DQVC, DQVC_OLD, DQVC_NEW)
    # The best Deftness in the party, for the chance of a pre-emptive strike
    patch("field", 0x021970CC, "add r0,r5,r7; ldrb r1,[r0,#0xf78]", "ldrb r1,[r0,r7]; mov r0,r0")
    patch("field", 0x02197118, "ldrb r0,[r5,#0xf7c]; cmp r7,r0", "bl 0x023d53e8; cmp r7,r1")
    # Does somebody wear this? (quests)
    patch("arm9", 0x02060A18, "bl 0x02010838; mov r8,r0; ldrh r1,[r4]; ldrb r9,[r8,#0xf7c]",
          "bl 0x023d53e8; mov r8,r0; mov r9,r1; ldrh r1,[r4]")
    patch("arm9", 0x02060A64, "ldrb r1,[r0,#0xf78]", "ldrb r1,[r0]")
    # Take it off them. Both kinds of quest step copied the first four into four bytes of the stack,
    # now those hold the address of the whole line.
    patch("arm9", 0x0206FDD4, "add r1,sp,#0x40; str r0,[sp,#0xc]; bl 0x020114a4; mov r11,r0",
          "str r0,[sp,#0xc]; bl 0x023d53e8; str r0,[sp,#0x40]; mov r11,r1")
    patch("arm9", 0x0206FDEC, "add r1,sp,#0x40", "ldr r1,[sp,#0x40]")
    patch("arm9", 0x0206FE38, "add r0,sp,#0x40", "ldr r0,[sp,#0x40]")
    patch("arm9", 0x0206FF64, "add r1,sp,#0x3c; mov r0,r4; bl 0x020114a4; mov r8,r0",
          "bl 0x023d53e8; str r0,[sp,#0x3c]; mov r8,r1; mov r0,r0")
    patch("arm9", 0x0206FF7C, "add r0,sp,#0x3c", "ldr r0,[sp,#0x3c]")


def _abbey(patch, asm):
    # Has anybody reached level 99? (revocation)
    patch("services", 0x02156C9C, "bl 0x02010838; mov r8,r0; ldrb r7,[r8,#0xf7c]", "bl 0x023d53e8; mov r8,r0; mov r7,r1")
    patch("services", 0x02156CB4, "ldrb r1,[r0,#0xf78]", "ldrb r1,[r0]")
    # The vocation menu at Alltrades Abbey keeps a copy of the first four's HP and MP by ID, and wrote
    # the copies of characters 5 and 6 over whatever came 3.6 KB later. Now it goes by place in line.
    patch("services", 0x02154C70, "add r6,r1,r6,lsl #4", "add r6,r1,r5,lsl #4")


def _lights(patch, asm):
    for at, (old, new) in LIGHTS.items():
        patch("field", at, old, asm(new, at))
    for at, place in LIGHT_ROOM.items():
        patch("field", at, f"mul r0,{place},r0", "mov r0,#0x140")
    for at, (end, bit) in LIGHT_LOOPS.items():
        game, who = (0x0200FE00, LIGHT_WHO_FIELD) if at in LIGHT_FIELD else (0x0200FD80, LIGHT_WHO)
        patch("field", at, f"bl {game}", f"bl {who}")
        patch("field", end, f"cmp {bit},#5", f"cmp {bit},#7")


def apply(source, mod):
    asm, rom = mod.asm, mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    ovs = rom.loadArm9Overlays()
    parts = {"arm9": (bytearray(rom.arm9), GAME),
             "menu file": (bytearray(rom.getFileByName("water/qmark.bin")), MENU_FILE)}
    for name, number in OVERLAYS.items():
        parts[name] = bytearray(ovs[number].data), ovs[number].ramAddress

    def patch(where, at, old, new):
        """Same size in and out, and the old bytes have to be there. A number is their checksum."""
        data, base = parts[where]
        new = asm(new, at) if isinstance(new, str) else new
        if isinstance(old, int):
            before = bytes(data[at - base:at - base + len(new)])
            assert zlib.crc32(before) == old, f"{at:#x}: {zlib.crc32(before):#x}"
            old = before
        old = asm(old, at) if isinstance(old, str) else old
        assert len(old) == len(new), hex(at)
        mod._patch_buf142(data, base, at, old, new, f"{where} party checks")

    for fix in _walking, _redraw, _in_line, _abbey, _lights:
        fix(patch, asm)
    for name, number in OVERLAYS.items():
        ovs[number].data = bytes(parts[name][0])
        rom.files[ovs[number].fileID] = ovs[number].save(compress=ovs[number].compressed)
    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(ovs)
    rom.arm9 = bytes(parts["arm9"][0])
    rom.setFileByName("water/qmark.bin", bytes(parts["menu file"][0]))
    rom.saveToFile(str(source))
