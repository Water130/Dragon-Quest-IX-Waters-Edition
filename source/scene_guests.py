"""Build 171: Ivor and Aquila take part in scenes again.

In the base game these two are party member 3, because they fight, and the other people from the story are object 206. Since the
party can have six, the mod has them as 206 too. But the loops over the party in a scene only know 0 to 3, 233 and 234. So the
game never told them that a scene is on, and while they weren't told, they turned back to where they looked before, kept their
walking pose and stayed behind when a scene moved the party.

The loops here get them as one more member. It's the same when everyone gets up at an inn, when the game heals the party, and when
a scene gets a fallen companion back on their feet. Dr. Phlegming, Sterling and Erinn don't fight and were never in these loops."""
import followers
from modifiers import _section
from rebalance import expand

CODE, END = 0x026F8400, followers.CODE      # Also in what abilities.py keeps free
FIELD, SCENES, GAME = 17, 1, None
NEXT = {"r8": 0x023D508C, "r9": 0x023D509C}     # Party member after this one: 3, then 233
STEPS = (
    # The one who fights, or 0. Only changes r0.
    ("guest", """push {{r1,r2,r3,r12,lr}}; bl 0x0200f398; mov r1,#206; bl 0x0200fe00; cmp r0,#0; popeq {{r1,r2,r3,r12,pc}}
        ldr r1,[r0,#0x1c4]; cmp r1,#0; ldrbne r1,[r1,#0x10]; tst r1,#8; moveq r0,#0; pop {{r1,r2,r3,r12,pc}}"""),
    # A scene starts: 206 is there, in r0. This is what the loop before it does with everyone in the party.
    ("start", """push {{r4,lr}}; mov r4,r0; bl {guest}; cmp r0,#0; beq done
        bl 0x02033fdc; mov r0,r4; bl 0x02039d8c; cmp r0,#0; beq stand
        mov r0,r4; bl 0x020399b8; ldrb r0,[r0,#1]; cmp r0,#2; beq done
        stand: mov r0,r4; mov r1,r11; mov r2,#0x10; bl 0x02036e44
        done: mov r0,r4; pop {{r4,lr}}; b 0x02039d34"""),
    # Who is next: after 3 comes 206, then 233
    ("next", """push {{r0,lr}}; add r9,r9,#1; cmp r9,#4; cmpne r9,#207; popne {{r0,pc}}
        cmp r9,#4; mov r9,#233; popne {{r0,pc}}; bl {guest}; cmp r0,#0; movne r9,#206; pop {{r0,pc}}"""),
    # The same in overlay 1, which also shows everyone who is hidden behind the first one in line
    ("show", """push {{r0,r1,r2,r3,r9,r12,lr}}; mov r9,r8; bl {next}; mov r8,r9; cmp r8,#206; bne shown
        bl {guest}; mov r9,r0; mov r1,#0x1f; bl 0x02037428; mov r0,r9; bl 0x02039d68
        shown: pop {{r0,r1,r2,r3,r9,r12,pc}}"""),
    # These two go over the line by its length. At the end comes 206, with the place of member 3.
    ("regroup", """blt 0x021bd7f4; bgt 0x021bdb50; bl {guest}; movs r7,r0; beq 0x021bdb50; mov r8,#3; b 0x021bd814"""),
    ("beside", """blt 0x0219222c; bl {guest}; movs r8,r0; beq 0x021922a8
        mov r1,r10; add r0,r8,#0x44; bl 0x02013b64; mov r0,r8; mov r1,r11; bl 0x02033884; cmp r9,#0; beq there
        mov r0,r8; mov r1,#0; bl 0x02033b98; mov r1,#0; strh r1,[r8,#0xb2]; mov r0,r8; bl 0x02039d34
        there: mov r0,r8; bl 0x02039d58; b 0x021922a8"""),
    # Healing everyone. -1 because the number is only for other consoles.
    ("heal", """blo 0x0218d350; bhi 0x0218d484; ldr r0,[sp,#8]; cmp r0,#0; beq 0x0218d484
        bl {guest}; movs r7,r0; beq 0x0218d484; mvn r8,#0; b 0x0218d390"""),
)
EDITS = (
    (FIELD, 0x021BBE54, "bl 0x02039d34", "bl {start}"),
    (FIELD, 0x021BB3DC, f"bl {NEXT['r9']}", "bl {next}"),       # A scene ends
    (SCENES, 0x021558F4, f"bl {NEXT['r8']}", "bl {show}"),
    (SCENES, 0x0215641C, f"bl {NEXT['r9']}", "bl {next}"),
    (FIELD, 0x021BCCE8, f"bl {NEXT['r9']}", "bl {next}"),       # Everyone gets up at an inn
    (FIELD, 0x021BDB4C, "blt 0x021bd7f4", "b {regroup}"),
    (FIELD, 0x021922A4, "blt 0x0219222c", "b {beside}"),
    (FIELD, 0x0218D480, "blo 0x0218d350", "b {heal}"),
    # Some scenes get a companion who fell in battle back on their feet
    (GAME, 0x02063B4C, "add r9,r9,#1; cmp r9,#4", "bl {next}; cmp r9,#0xeb"),
)


def apply(source, mod):
    rom = mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    arm9, ovs = bytearray(rom.arm9), rom.loadArm9Overlays()
    code, steps = b"", {}
    for name, step in STEPS:
        steps[name] = CODE + len(code)
        code += mod.asm(step.format(**steps).replace(";", "\n").replace(": ", ":\n"), steps[name])
    assert len(code) <= END - CODE, len(code)
    data = {number: bytearray(ovs[number].data) for number in (FIELD, SCENES)}
    for number, at, old, new in EDITS:
        part, base = (arm9, 0x02000000) if number is GAME else (data[number], ovs[number].ramAddress)
        mod._patch_buf142(part, base, at, mod.asm(old, at), mod.asm(new.format(**steps), at), "scene guests")
    for number, part in data.items():
        ovs[number].data = bytes(part)
        rom.files[ovs[number].fileID] = ovs[number].save(compress=ovs[number].compressed)
    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(ovs)
    expand(arm9, CODE, code, 0)
    rom.arm9 = bytes(arm9)
    rom.saveToFile(str(source))
    return len(code), END - CODE
