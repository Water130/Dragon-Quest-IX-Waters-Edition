"""Build 153: allies on tactics also look after characters 5 and 6.

The game's AI goes over party members 0 to 3 when it heals, revives, cures or buffs somebody, and keeps
their HP in lists with four places. Each loop now does six, where places 4 and 5 are characters 233 and
234, and the lists have moved to an unused part of the AI's working block. A party of up to four gets the
same decisions as before.

Each place is changed where it is. The instructions that were there have to match first."""
import modifiers

RESIDENT, AI = 0x023D6000, 24           # One of the mod's blocks in the ARM9 file, and an overlay
PRESENT, ACTOR, OBJECT, CLEAR = 0x020A35F0, 0x021536E0, 0x0200FF2C, 0x02001AAC

# The working block has 14 rankings of moves, and the game never uses the last two. This is the end of
# them. The size of the block and of the stack stays the same.
HP, SHARE, LEVEL, SIZE = 0x600, 0x618, 0x630, 0x48      # Six words each: HP, HP out of 1, level out of 1

# Behind the mod's own routine that turns an ID into a place
ROOM = (0x023D9030, 0x023D9080), (0x023D9090, 0x023D90C0)
WHO = "cmp r1,#3; addhi r1,r1,#229; b {}"               # From a place to the ID
OWN = "ldrsh r0,[{},#4]; cmp r0,#3; subhi r0,r0,#229; cmp r0,{}; bx lr"     # The ally's own place
CODE = (
    ("present", 0, WHO.format(PRESENT)), ("actor", 0, WHO.format(ACTOR)), ("object", 0, WHO.format(OBJECT)),
    ("own", 0, OWN.format("r10", "r0")),                # Ends on "equal", one of the calls needs that
    ("own_start", 0, OWN.format("r6", "#255")),         # Ends on "not equal"
    ("weakest", 1, "ldr r1,[r6,#0x128]; cmp r1,#3; addhi r1,r1,#229; bx lr"),
)

# The loops: (is the member there, its actor or object, the end of the loop, the register)
LOOPS = (
    (0x021F772C, "actor", 0x021F7744, 0x021F77F8, "r8"),    # HP of everyone, the weakest, the dead
    (0x021F7F70, "object", 0x021F7F84, 0x021F7FA4, "r6"),   # The highest level
    (0x021F7FC4, "object", 0x021F7FD8, 0x021F8014, "r6"),   # Everyone's level next to it
    (0x021F9198, "object", 0x021F917C, 0x021F9218, "r9"),   # Is somebody already protecting the others?
    (0x021FBA70, "actor", 0x021FBAB4, 0x021FBCC0, "r6"),    # Heal
    (0x021FC118, "actor", 0x021FC14C, 0x021FC1F8, "r8"),    # Revive
    (0x021FC58C, "actor", 0x021FC5C0, 0x021FC630, "r8"),    # Kerplunk
    (0x021FDA2C, "actor", 0x021FDA44, 0x021FDEB0, "r6"),    # Cure and buff
)
CALLED = {"actor": ACTOR, "object": OBJECT}
OWN_PLACE = 0x021FBA8C, 0x021FC134, 0x021FC5A8, 0x021FDA10  # Moves on yourself only

EDITS = (
    # Only 12 rankings, and clear the new lists
    (0x021F74B8, "cmp r6,#14", "cmp r6,#12"),
    (0x021F7424, f"add r0,r4,#0x104; mov r2,#0x10; strb r1,[r4,#0x139]; bl {CLEAR}; add r0,r4,#0x114",
        f"add r0,r4,#{HP}; mov r2,#{SIZE}; strb r1,[r4,#0x139]; bl {CLEAR}; b 0x021f7454"),
    # Use them
    (0x021F7718, "str r7,[r0,#0x114]", f"str r7,[r0,#{SHARE}]"),
    (0x021F7758, "str r0,[r2,#0x114]", f"str r0,[r2,#{SHARE}]"),
    (0x021F7768, "str r1,[r2,#0x104]", f"str r1,[r2,#{HP}]"),
    (0x021F7788, "str r5,[r0,#0x114]", f"str r5,[r0,#{SHARE}]"),
    (0x021F779C, "ldr r0,[r2,#0x114]; ldr r1,[r1,#0x114]", f"ldr r0,[r2,#{SHARE}]; ldr r1,[r1,#{SHARE}]"),
    (0x021F77B0, "ldr r0,[r0,#0x114]", f"ldr r0,[r0,#{SHARE}]"),
    (0x021F77D0, "ldr r0,[r0,#0x114]", f"ldr r0,[r0,#{SHARE}]"),
    (0x021F800C, "str r0,[r1,#0x44]", f"str r0,[r1,#{LEVEL}]"),
    (0x021F9F74, "cmp r7,#4", "cmp r7,#6"),
    (0x021F9F80, "ldr r1,[r1,#0x44]", f"ldr r1,[r1,#{LEVEL}]"),
    (0x021F9FFC, "cmp r7,#4", "cmp r7,#6"),
    (0x021FA010, "ldr r1,[r1,#0x44]", f"ldr r1,[r1,#{LEVEL}]"),
    (0x021FB950, "ldr r0,[r0,#0x114]", f"ldr r0,[r0,#{SHARE}]"),
    (0x021FBAD8, "ldr r0,[r0,#0x114]", f"ldr r0,[r0,#{SHARE}]"),
    # Moves on everyone but yourself
    (0x021FBA9C, "ldrsheq r0,[r10,#4]", "bleq {own}"),
    # The start of a round: Defend, and protecting the weakest
    (0x021F9384, "ldrshne r0,[r6,#4]", "blne {own_start}"),
    (0x021F939C, "ldr r0,[r0,#0x114]", f"ldr r0,[r0,#{SHARE}]"),
    (0x021F9580, """ldrsh r1,[r6,#4]; ldr r0,[r6,#0x128]; cmp r0,r1; beq 0x021f964c; cmp r0,#0; blt 0x021f964c
        cmp r0,#4; bgt 0x021f964c; cmp r1,#0; blt 0x021f964c; cmp r1,#4; bgt 0x021f964c
        add r1,r6,r1,lsl #2; add r0,r6,r0,lsl #2; ldr r1,[r1,#0x104]; ldr r0,[r0,#0x104]""",
        f"""bl {{own_start}}; mov r1,r0; ldr r0,[r6,#0x128]; cmp r0,r1; beq 0x021f964c; cmp r0,#0; blt 0x021f964c
        cmp r0,#5; bgt 0x021f964c; cmp r1,#0; blt 0x021f964c
        add r1,r6,r1,lsl #2; add r0,r6,r0,lsl #2; ldr r1,[r1,#{HP}]; ldr r0,[r0,#{HP}]; mov r0,r0"""),
    (0x021F9644, "ldrne r1,[r6,#0x128]", "blne {weakest}"),
    # What a move heals, per member. The list had four places right before another one. It now starts
    # where a list was that's written and never read.
    (0x021F98D8, "add r0,sp,#0x40; mov r1,#0x10", "add r0,sp,#0x30; mov r1,#0x20"),
    (0x021F9B1C, "add r4,sp,#0x40", "add r4,sp,#0x30"),
    (0x021F9B98, "str r0,[r8,r7,lsl #2]", "mov r0,r0"),
    (0x021F9CC4, "add r6,sp,#0x40", "add r6,sp,#0x30"),
    (0x021F9CE4, f"bl {ACTOR}", "bl {actor}"),
    (0x021F9D48, "cmp r7,#4", "cmp r7,#6"),
    # The weakest one's actor, before the loops for Revive and Kerplunk
    (0x021FC0AC, f"bl {ACTOR}", "bl {actor}"),
    (0x021FC544, f"bl {ACTOR}", "bl {actor}"),
)


def apply(source, mod):
    asm, rom = mod.asm, mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    ovs, arm9 = rom.loadArm9Overlays(), bytearray(rom.arm9)
    ai, data = ovs[AI], bytearray(ovs[AI].data)
    parts = {RESIDENT: (arm9, RESIDENT - modifiers._section(arm9, RESIDENT)), AI: (data, ai.ramAddress)}
    names = {}

    def patch(where, at, old, new):
        data, base = parts[where]
        old = asm(old, at) if isinstance(old, str) else old
        new = asm(new.format(**names), at) if isinstance(new, str) else new
        assert len(old) == len(new), hex(at)
        mod._patch_buf142(data, base, at, old, new, "party tactics")

    code = [b"", b""]
    for name, room, text in CODE:
        names[name] = ROOM[room][0] + len(code[room])
        code[room] += asm(text, names[name])
    for (at, end), new in zip(ROOM, code):
        assert len(new) <= end - at
        patch(RESIDENT, at, bytes(len(new)), new)
    for here, kind, member, end, place in LOOPS:
        patch(AI, here, f"bl {PRESENT}", "bl {present}")
        patch(AI, member, f"bl {CALLED[kind]}", "bl {%s}" % kind)
        patch(AI, end, f"cmp {place},#4", f"cmp {place},#6")
    for at in OWN_PLACE:
        patch(AI, at, "ldrsh r0,[r10,#4]", "bl {own}")
    for at, old, new in EDITS:
        patch(AI, at, old, new)

    ai.data = bytes(data)
    rom.files[ai.fileID] = ai.save(compress=ai.compressed)
    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(ovs)
    rom.arm9 = bytes(arm9)
    rom.saveToFile(str(source))
