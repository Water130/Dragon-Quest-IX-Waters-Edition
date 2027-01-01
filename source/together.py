"""Build 163: six characters while friends are connected. consoles.py is for more than four consoles.

Friends still have the numbers 1 to 3. The host's companions move to 5 and 6 (233 and 234) when the host opens their world,
so there's room for up to six in all. A visitor's own 5 and 6 stay at Patty's during the visit, like the game does it with the
others, and are back at home. See native/together.c."""
import os
import struct
import subprocess

from modifiers import _section
from multiplayer import CODE as STUBS, ROOM, VOCATION, VOCATION_ROOM
from rebalance import expand

CODE, END = 0x026EE000, 0x026EFE00      # Behind friends.py, consoles.py is behind it
API = ("make_room line_up send_who who create fighters all next screen tell_tactics take_tactics "
       "more_rows next_joiner arrivals arrived leave waits returns saves loads parting "
       "many name_bar group move_up place menus pages turn states gone nobody all_did one_did mine tell_exp hear_exp exp_there service friends").split()
MESSAGES = 0x021D7F98
SIDE = 0x023DBF00                       # The mod's list of the player's own characters
PAGES = 0x021FFFD4                      # Where the mod's code for L and R in Attributes keeps the address of that list, ten times
TURNS = 0x027D4D4A                      # ai_rot in native/battle142.c
CHARACTER, COMPANION = 0x0200FF2C, 0x0200FF68
OTHERS = (("battle", 0), ("menu", 2), ("talk", 3), ("end", 23), ("turns", 26))

# Loops over 0 to 3 that go on with 233 and 234 while friends are connected: where the number goes up, and its register
# The battle screen for six changes more of them when it opens. Those have to stay the way it expects them.
LOOPS = (
    ("field", 0x021B0B98, "r7"),        # Somebody arrives: the bodies are shown
    ("field", 0x021AFF90, "r8"),        # Everyone stops for it
    ("field", 0x021B7A64, "sb"), ("field", 0x021B7AF0, "sb"),       # A battle begins
    ("field", 0x021B56B0, "r8"),        # Another map
    ("field", 0x021C8E30, "r7"),        # Somebody's back from a battle
    ("field", 0x021B8974, "sb"),        # Somebody joins a running battle, and what they get to know about everyone (0x6E to 0x73)
    ("field", 0x021C6C8C, "r8"), ("field", 0x021C6EA8, "r8"), ("field", 0x021C70CC, "sl"),
    ("field", 0x021C7320, "r8"), ("field", 0x021C7868, "sb"), ("field", 0x021C7EA8, "sl"),
    ("field", 0x021C8334, "r8"), ("field", 0x021C8B30, "r5"),       # Where everyone stands (0x74, 0x79)
    ("game", 0x020686C8, "r5"),         # How many companions the host has
    ("battle", 0x021627E8, "r6"), ("battle", 0x02163CE4, "r8"), ("battle", 0x02163F20, "sb"),   # Who's shown in a battle
    ("end", 0x021F4CD4, "r5"),          # Who's still alive outside
    ("turns", 0x021D9740, "sb"), ("turns", 0x021DBC34, "sl"),
    ("turns", 0x021DA950, "r8"),        # Everyone's commands
    ("turns", 0x021DA7CC, "r8"),        # Lost only when everyone is down
)


def places(asm):
    """Where multiplayer.py has put its code"""
    names = {}
    for at, texts in ((ROOM, STUBS), (VOCATION_ROOM, VOCATION)):
        for name, text in texts:
            names[name] = at
            at += len(asm(text.format(**names), at))
    return names


def _build(zig, work, source):
    folder = work / "together"
    folder.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env.setdefault("ZIG_GLOBAL_CACHE_DIR", str(work / "zig-global"))
    env.setdefault("ZIG_LOCAL_CACHE_DIR", str(work / "zig-local"))

    def run(*args):
        subprocess.run([str(zig), *map(str, args)], check=True, env=env)

    run("cc", "-target", "thumb-freestanding-eabi", "-mcpu=arm946e_s", "-mthumb", "-Oz", "-fno-builtin",
        "-ffreestanding", "-fno-stack-protector", "-fno-unwind-tables", "-fno-asynchronous-unwind-tables",
        "-fno-jump-tables", "-Wall", "-Wextra", "-Werror", "-c", source, "-o", folder / "together.o")
    (folder / "together.ld").write_text(f"""SECTIONS {{
  . = {CODE:#x}; .text : {{ KEEP(*(.start)) *(.text .text.*) *(.rodata .rodata.*) *(.data .data.*) *(.bss .bss.*) . = ALIGN(4); }}
  /DISCARD/ : {{ *(.ARM.*) *(.comment) *(.note*) *(.eh_frame*) }}
}}
""", encoding="utf-8")
    run("ld.lld", "-T", folder / "together.ld", folder / "together.o", "-o", folder / "together.elf")
    run("objcopy", "-O", "binary", "--only-section=.text", folder / "together.elf", folder / "together.bin")
    code = (folder / "together.bin").read_bytes()
    code += bytes(-len(code) % 4)
    return code, dict(zip(API, struct.unpack_from(f"<{len(API)}I", code)))


def apply(source, zig, work, mod):
    asm, rom = mod.asm, mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    arm9, ovs = bytearray(rom.arm9), rom.loadArm9Overlays()
    field = bytearray(ovs[17].data)
    names = places(asm)
    section = lambda at: at - _section(arm9, at)
    others = {name: bytearray(ovs[number].data) for name, number in OTHERS}
    raised = bytearray(rom.getFileByName("water/qmark.bin"))        # The name bar's cards that rise
    walk = bytearray(rom.getFileByName("water/walk6.bin"))          # The small bar on the map
    parts = {"field": (field, ovs[17].ramAddress), "raised": (raised, 0x02780000), "walk": (walk, 0x023B0000),
             **{name: (others[name], ovs[number].ramAddress) for name, number in OTHERS},
             "game": (arm9, 0x02000000),
             "resident": (arm9, section(0x023D6000)), "loader": (arm9, section(0x023D5000)), "stubs": (arm9, mod.AUTOLOAD7_BASE142 - mod._al7_file_off(arm9)[0])}
    code, to = _build(zig, work, mod.NATIVE / "together.c")
    arm = {name: at - 1 for name, at in to.items() if name not in ("all", "arrivals", "pages")}    # In the short form of instructions (Thumb)
    ALL = to["all"]
    stubs = {}

    def stub(name, text):
        nonlocal code
        stubs[name] = CODE + len(code)
        code += asm(text, stubs[name])

    def patch(where, at, old, new):
        old, new = (part if isinstance(part, bytes) else asm(part, at) for part in (old, new))
        assert len(old) == len(new), hex(at)
        data, base = parts[where]
        mod._patch_buf142(data, base, at, old, new, f"{where} together")

    def word(where, at):
        data, base = parts[where]
        return struct.unpack_from("<I", data, at - base)[0]

    def target(where, at):
        return at + 8 + (((word(where, at) & 0xFFFFFF) ^ 0x800000) - 0x800000) * 4

    for reg in sorted({reg for _, _, reg in LOOPS}):
        stub(f"more_{reg}", f"""push {{r0-r3,r12,lr}}; bl 0x0202ae28; bl 0x0202b7e8; cmp r0,#0; moveq {reg},#235
            movne {reg},#233; pop {{r0-r3,r12,pc}}""")
    for where, at, reg in LOOPS:
        back = word(where, at + 8)
        assert back >> 24 in (0xBA, 0x3A), hex(at)      # blt or blo
        start = at + 8 + 8 + (((back & 0xFFFFFF) ^ 0x800000) - 0x800000) * 4
        stub(f"loop{at:x}", f"""add {reg},{reg},#1; cmp {reg},#4; bleq {stubs[f'more_{reg}']}; cmp {reg},#235
            blt {start:#x}; b {at + 12:#x}""")
        patch(where, at, f"add {reg},{reg},#1; cmp {reg},#4", f"b {stubs[f'loop{at:x}']:#x}; cmp {reg},#4")

    # A visitor leaves all companions at Patty's, not only the game's list from 0 to 3
    # In a copy, the mod's own list changes with everyone who leaves.
    stub("party", f"push {{r3,lr}}; blx {arm['leave']}; mov r1,r0; ldrb r0,[r1,#6]; pop {{r3,pc}}")
    patch("field", 0x021B6C94, "ldrb r0,[r7,#0xf7c]", f"bl {stubs['party']}")
    patch("field", 0x021B6CA8, "bl 0x020114a4", f"bl {stubs['party']}")
    patch("field", 0x021B6CBC, "add r5,sp,#0", "mov r5,r1")
    patch("field", 0x021B6CC4, "ldrsb sl,[r5,sb]", "ldrb sl,[r5,sb]")
    patch("field", 0x021B6C90, "bl 0x02087638", f"blx {arm['parting']}")
    patch("field", 0x021B6D2C, "bl 0x02087520", f"blx {arm['waits']}")
    patch("game", 0x020DCE5C, "bl 0x020875d4", f"blx {arm['returns']}")
    stub("saves", f"strb sl,[r4,#0x10]; mov r0,r4; blx {arm['saves']}; b 0x023da0cc")
    patch("resident", 0x023DA0C8, "strb sl,[r4,#0x10]", f"b {stubs['saves']}")
    stub("loads", f"mov r0,r4; blx {arm['loads']}; b 0x027cca90")
    patch("resident", 0x023DA430, "b 0x027cca90", f"b {stubs['loads']}")
    # Going home: other players and whose companions aren't the player's own leave. The connection is closed already, so this looks at
    # 5 and 6 itself.
    stub("home", f"""add r8,r8,#1
        again: cmp r8,#4; blt 0x021c38bc; moveq r8,#233; cmp r8,#235; beq 0x021c393c
        mov r0,r4; mov r1,r8; bl 0x0200fd80; cmp r0,#0; bne 0x021c38bc; add r8,r8,#1; b again""")
    patch("field", 0x021C3930, "add r8,r8,#1", f"b {stubs['home']}")
    # Back at home, everyone who waited there gets the next free place
    stub("free", """cmp r8,#234; beq 0x020dcdd0; cmp r8,#233; moveq r8,#234; beq 0x020dcdac
        subs r8,r8,#1; movmi r8,#233; b 0x020dcdac""")
    patch("game", 0x020DCDC4, "sub r8,r8,#1", f"b {stubs['free']}")
    stub("rank", "cmp sl,#3; moveq sl,#233; addne sl,sl,#1; cmp sl,#235; blt 0x020dce9c; b 0x020dced0")
    patch("game", 0x020DCEC4, "add sl,sl,#1", f"b {stubs['rank']}")

    # Where somebody new is kept: 5 and 6 have their own places. That's also true for their save.
    for where, at, reg in (("game", 0x02053CAC, "r6"), ("game", 0x020DCDF0, "r7"), ("talk", 0x02166B98, "r9")):
        stub(f"place{at:x}", f"push {{r3,lr}}; mov r1,{reg}; blx {arm['place']}; pop {{r3,pc}}" if reg != "r9" else
             f"push {{r3,lr}}; add r1,sl,#0x400; ldrb r1,[r1,#0xa2]; blx {arm['place']}; pop {{r3,pc}}")
        patch(where, at, "bl 0x02010964", f"bl {stubs[f'place{at:x}']}")
    patch("resident", 0x023DCD7C, "beq 0x023dcdac", "b 0x023dcdac")     # 5 and 6 in a visitor's world are the host's

    # Pavo says no from four on, now with six
    stub("own", f"ldr r0,={SIDE - 0xF78}; bx lr; .ltorg")
    patch("talk", 0x02164210, "bl 0x02010838; ldrb r0,[r0,#0xf7c]; cmp r0,#4", f"bl {stubs['own']}; ldrb r0,[r0,#0xf7e]; cmp r0,#6")
    # He doesn't close the world while friends are there. The game counts everyone from 0 to 3 without the player's own, but 5
    # and 6 are the player's own as well. That's for the choice, and again after "Yes".
    for at in (0x02164260, 0x021655C8):
        patch("talk", at, "bl 0x02160b84", f"blx {arm['friends']}")
    # The game's list of the player's own only has those from 0 to 3. What each player sends about their own (or has to put right)
    # goes over the mod's list: colours, items, vocations and levels, the map they're on, who stands up again after a lost
    # battle, and who can be seen again after a visit.
    for where, at, count in (
            ("field", 0x021D0DC8, 0x021D0DD0), ("field", 0x021CFFAC, 0x021CFFE0), ("field", 0x021B78BC, 0x021B78E4),
            ("menu", 0x02155718, 0x02155740), ("end", 0x021F400C, 0x021F4040), ("field", 0x021C3F7C, 0x021C3FA4),
            ("field", 0x021AA1C0, 0x021AA1D4), ("field", 0x021C3C98, 0x021C3CE4), ("field", 0x021D0200, 0x021D020C),
            ("field", 0x021D2804, 0x021D2818)):
        put, base = word(where, count) >> 12 & 15, word(where, count) >> 16 & 15
        patch(where, at, "bl 0x02010838", f"bl {stubs['own']}")
        patch(where, count, f"ldrb r{put},[r{base},#0xf7c]", f"ldrb r{put},[r{base},#0xf7e]")
    for at, who in ((0x021D0DE4, "r0,[r0,#0x78]"), (0x021C3F94, "r0,[r0,#0x78]"), (0x021AA20C, "sb,[r0,#0x78]"), (0x021D0220, "r1,[r5,#5]"),
                    (0x021D0224, "lr,[r5,#6]"), (0x021D2824, "r7,[r6,#5]"), (0x021D2828, "r8,[r6,#6]"), (0x021D0E70, "r1,[r8,#4]"),
                    (0x021D0EC8, "r1,[r8,#4]")):
        patch("field", at, f"ldrsb {who}", f"ldrb {who}")
    # The list of the fallen has 8 bytes. It was four half words.
    patch("field", 0x021AA260, "add r0,sl,r1,lsl #1; strh sb,[r0,#8]", "add r0,sl,r1; strb sb,[r0,#8]")
    patch("field", 0x021AA28C, "ldrsh r1,[sl,#8]", "ldrb r1,[sl,#8]")
    patch("field", 0x021AA34C, "add r1,sl,r1,lsl #1; ldrsh r1,[r1,#8]", "add r1,sl,r1; ldrb r1,[r1,#8]")
    # The host opens their world. Renumbering also moves an entry in a table for 0 to 3.
    patch("field", 0x021C3624, "bl 0x02195748", f"blx {arm['make_room']}")
    patch("field", 0x021C3580, "mov r0,#0xb; mov r2,#0xb; add r1,sp,#4; mla r0,r7,r0,r5; mla r1,r8,r2,r1; bl 0x02001a40",
          "mov r2,#0xb; mla r0,r7,r2,r5; add r1,sp,#4; mla r1,r8,r2,r1; cmp r7,#4; bllo 0x02001a40")

    # Everyone in line
    patch("field", 0x02191264, "mov r6,sb; b 0x0219131c; ldr r0,[sp]",
          f"mov r0,fp; blx {arm['line_up']}; b 0x021913c8")
    stub("all_list", f"""ldr r12,={ALL}; ldrb r0,[r12,#6]; mov r2,#0
        more: cmp r2,r0; bxhs lr; ldrb r3,[r12,r2]; strb r3,[r1,r2]; add r2,r2,#1; b more; .ltorg""")
    stub("all_line", f"ldr r0,={ALL}; ldrb r1,[r0,#6]; bx lr; .ltorg")
    stub("all_loot", f"ldr r0,={ALL}; ldrb r0,[r0,r1]; bx lr; .ltorg")
    at = names["battle"] - 4                    # The end of `list`
    patch("stubs", at, "b 0x020114fc", f"b {stubs['all_list']}")
    line = next(names["line"] + 4 * i for i in range(12) if word("stubs", names["line"] + 4 * i) == 0xE92D4004)
    patch("stubs", line, "push {r2,lr}", f"b {stubs['all_line']}")
    loot = next(names["loot"] + 4 * i for i in range(12) if word("stubs", names["loot"] + 4 * i) == 0xE59D0028)
    patch("stubs", loot, "ldr r0,[sp,#0x28]", f"b {stubs['all_loot']}")
    # Doors: 5 and 6 are the host's everywhere now
    door = next(names["next"] + 4 * i for i in range(12) if word("stubs", names["next"] + 4 * i) == 0x13A040EB)
    patch("stubs", door, "movne r4,#235", "movne r4,#233")
    # The name bars show everyone. multiplayer.py has the game's own one for up to four while friends are connected.
    patch("game", 0x020236B8, "bl 0x02027110", f"blx {arm['name_bar']}")
    # How far a card has risen is in the game's four rows, by their order. 5 and 6 rise with the host, they fight together.
    stub("risen", """push {r3,r12,lr}; bl 0x0202ae28; bl 0x0202b7e8; cmp r0,#0; moveq r0,#3; popeq {r3,r12,lr}; beq 0x027a9494
        pop {r3,r12,lr}; ldrb r1,[r6,r5]; cmp r1,#4; movhs r1,#0; ldrb r0,[r4,#0x75c]
        row: subs r0,r0,#1; movmi r0,#0; bmi found; add r2,r4,r0; ldrb r2,[r2,#0x758]; cmp r2,r1; bne row
        found: mov r1,#20; b 0x027a94c4""")
    patch("raised", 0x027A9490, "mov r0,#3", f"b {stubs['risen']}")
    # Its cards are 43 pixels wide. With friends and four or fewer, each one goes to the middle of a quarter of the screen.
    for size, first, step, sites in (("big", 20, 2, (("stubs", 0x027BA760), ("stubs", 0x027BA7C8))),
                                     ("small", 21, 1, (("talk", 0x02180E10), ("walk", 0x023B01D0)))):
        draws = {target(where, at) | word(where, at) >> 23 & 2 for where, at in sites}
        assert len(draws) == 1 and all(word(where, at) >> 25 == 0x7D for where, at in sites)       # blx
        stub(size, f"""push {{r0-r3,lr}}; bl 0x0202ae28; bl 0x0202b7e8; cmp r0,#0; beq draw
            ldr r12,={SIDE}; ldrb r12,[r12,#6]; cmp r12,#4; bhi draw; ldr r1,[sp,#4]; ldrb r2,[r1,#0x22]
            sub r2,r2,#{first}; lsr r2,r2,#{step}; mov r3,#21; mul r12,r2,r3; add r12,r12,#10; ldr r2,[r1,#0x14]
            add r2,r2,r12,lsl #12; str r2,[r1,#0x14]; draw: pop {{r0-r3,lr}}; ldr r12,={draws.pop() | 1}; bx r12; .ltorg""")
        for where, at in sites:
            patch(where, at, struct.pack("<I", word(where, at)), f"bl {stubs[size]}")
    stub("extra", f"push {{r1-r3,r12,lr}}; blx {arm['many']}; cmp r0,#1; pop {{r1-r3,r12,pc}}")
    patch("stubs", names["extra"] + 12, "bxne lr", f"bne {stubs['extra']}")
    # A player and their companions: in a scene, on a ladder
    stub("group", f"add r2,sp,#0x11; ldrb r2,[r2,r4,lsl #2]; mov r1,r0; mov r0,fp; blx {arm['group']}; strb r0,[sb]; b 0x020dc714")
    patch("game", 0x020DC6F8, "strb r0,[sb]", f"b {stubs['group']}")
    # Attributes shows everyone
    stub("shown", f"push {{r4,lr}}; mov r4,r1; mov r1,r0; bl {stubs['all_list']}; strb r0,[r4]; pop {{r4,pc}}")
    patch("menu", 0x02174450, "b 0x020dc4e0", f"b {stubs['shown']}")
    for k in range(10):                         # L and R there
        at = PAGES + 16 * k + (12 if k == 9 else 0)
        patch("end", at, struct.pack("<I", SIDE), struct.pack("<I", to["pages"]))
    patch("end", 0x021E3E54, "bl 0x021e4c18", f"blx {arm['turn']}")
    # Who gets an item from the menu? Everyone who's there. The list is the one for spells too, so it's the player's own again.
    stub("to_whom", f"""push {{r0-r3,r12,lr}}; bl 0x0202ae28; bl 0x0202b7e8; cmp r0,#0; pop {{r0-r3,r12,lr}}; beq 0x0216dbc0
        push {{r4-r8,lr}}; mov r8,r0; ldr r4,={ALL}; b 0x0216dbcc; .ltorg""")
    patch("menu", 0x02179930, "bl 0x0216dbc0", f"bl {stubs['to_whom']}")
    stub("own_again", "push {r0-r3,lr}; mov r0,r9; bl 0x0216dbc0; mov r12,#4; pop {r0-r3,pc}")
    patch("menu", 0x02179960, "mov r12,#4", f"bl {stubs['own_again']}")
    # The window closes if somebody in its list has left, and its frame has to be big enough for them. And 5 and 6 only give
    # things to characters of the same player.
    for at, shown in ((0x02179DDC, 0x0217AFC0), (0x02179DE0, 0x0217AFC8), (0x0217CD10, 0x0217AFC8), (0x0217CD50, 0x0217AFC8)):
        patch("menu", at, struct.pack("<I", shown - 0xD000), struct.pack("<I", shown))
    stub("mine", f"""push {{r0-r3,r12,lr}}; bl 0x0202ae28; bl 0x0202b7e8; cmp r0,#0; beq own; mov r0,r4; blx {arm['mine']}; cmp r0,#0
        popeq {{r0-r3,r12,lr}}; moveq r0,#1; bxeq lr; own: pop {{r0-r3,r12,lr}}; ldr r0,[r0,#0x1c4]; bx lr""")
    patch("menu", 0x02179E0C, "ldr r0,[r0,#0x1c4]", f"bl {stubs['mine']}")
    # A spell or an item for somebody else's characters. The message has three places, so a fourth one goes into another message.
    stub("more_targets", """blo add; strb r7,[sp,#0x13]; ldr r0,[sp,#4]; bl 0x020100b8; strb r0,[sp,#0x1a]; add r0,sp,#0xc
        bl 0x021d2cc0; mov r7,#0; add: add r0,sp,#0x10; b 0x0216c55c""")
    patch("menu", 0x0217E08C, "bhs 0x0216c5f8", f"b {stubs['more_targets']}")
    # On their console: 5 and 6 are the host's companions or players. A revived one of the first four can wait for the end of a scene.
    for at, reg in ((0x021D2E44, "fp,[r0,#4]"), (0x021D2FD8, "r6,[r1,sl]")):
        patch("field", at, f"ldrsb {reg}", f"ldrb {reg}")
    stub("theirs", f"""cmp r1,#0xe9; cmpne r1,#0xea; bne 0x02086f00; push {{r3,lr}}; mov r0,r1; blx {arm['mine']}
        pop {{r3,pc}}""")
    patch("field", 0x021D2E50, "bl 0x02086f00", f"bl {stubs['theirs']}")
    for at, reg in ((0x021D3018, "r0"), (0x021D3030, "r1"), (0x021D346C, "r1")):
        reg = f"{reg},{'r0' if at < 0x021D346C else 'r1'},#0x18"
        patch("field", at, f"asr {reg}", f"lsr {reg}")
    stub("revived", f"""cmp r1,#4; blo 0x02191ba0; push {{r4,r5,r6,lr}}; mov r4,r1; mov r5,r2; bl 0x0200f398; mov r1,r4
        bl {CHARACTER}; mov r1,r5; mov r2,#1; bl 0x02053ff4; mov r0,r4; mov r1,#1; mov r2,#0; mov r3,#1; bl 0x021c9e00
        pop {{r4,r5,r6,pc}}""")
    patch("field", 0x021D31D8, "bl 0x02191ba0", f"bl {stubs['revived']}")
    # Divination at the church. There's only room for four on the stack.
    stub("church", f"ldr r0,={ALL}; ldrb r0,[r0,#6]; bx lr; .ltorg")
    patch("stubs", names["church_who"] - 4, "b 0x020114fc", f"b {stubs['church']}")
    stub("church_who", f"ldr r1,={ALL}; ldrb r1,[r1,r8]; bx lr; .ltorg")
    who = next(names["church_who"] + 4 * i for i in range(12) if word("stubs", names["church_who"] + 4 * i) == 0x17DD1008)
    patch("stubs", who, "ldrbne r1,[sp,r8]", f"bne {stubs['church_who']}")
    # The order after somebody stays at Patty's
    patch("field", 0x02190494, "mov r7,r0; add r0,sp,#0x1c; mov r1,#0x10; bl 0x0200f374", f"blx {arm['move_up']}; b 0x02190504; mov r0,r0; mov r0,r0")
    # On a friend's console everyone moves up to where the one before them stood. The game never filled the row of somebody who has
    # just left, so whoever moved up stood somewhere far away. Now everyone's own place is in there first.
    stub("moves_up", """push {lr}; mov r6,#0
        more: ldr r0,[r8]; cmp r6,r0; bge done; ldr r1,[sb,r6,lsl #2]; mov r0,r4; bl 0x0200fe00; cmp r0,#0; beq after
        add r2,sp,#0x54; ldr r1,[r0,#0x54]; str r1,[r2,r6,lsl #2]; mov r2,#12; mul r2,r6,r2; add r2,r2,sp; add r2,r2,#0x64
        add r0,r0,#0x44; ldm r0,{r0,r1,r3}; stm r2,{r0,r1,r3}; after: add r6,r6,#1; b more
        done: mov r6,#0; add r7,sp,#0x64; pop {pc}""")
    patch("field", 0x02190C68, "mov r6,#0; add r7,sp,#0x60", f"bl {stubs['moves_up']}; mov r0,r0")
    # Two passives look for 5 and 6 as well: a Priest's second heal and a Paladin
    patch("stubs", 0x027B17E4, f"bl {names['alone']}; bne 0x027b1818; mov r0,r0", "sub r0,r6,#0xe9; cmp r0,#1; bhi 0x027b1818")
    patch("stubs", 0x027B4480, f"bl {names['alone']}; bne 0x027b4500; mov r0,r0", "sub r0,r4,#0xe9; cmp r0,#1; bhi 0x027b4500")
    # Patty: up to six together. While friends are connected, 5 and 6 are taken first.
    stub("first", "push {r3,lr}; bl 0x0202ae28; bl 0x0202b7e8; cmp r0,#0; moveq sb,#3; movne sb,#234; pop {r3,pc}")
    patch("talk", 0x02166AF4, "mov sb,#3", f"bl {stubs['first']}")
    stub("then", """push {r0-r3,r12,lr}; bl 0x0202ae28; bl 0x0202b7e8; cmp r0,#0; pop {r0-r3,r12,lr}; bne other
        cmp sb,#0; b 0x023dfb04
        other: cmp sb,#233; moveq sb,#3; subne sb,sb,#1; cmp sb,#0; mvneq sb,#0; b 0x02166b18""")
    patch("resident", 0x023DFB00, "cmp sb,#0", f"b {stubs['then']}")
    stub("full", f"ldr r0,={ALL}; ldrb r0,[r0,#6]; cmp r0,#6; bx lr; .ltorg")
    full = next(names["full"] + 4 * i for i in range(12) if word("stubs", names["full"] + 4 * i) == 0xE3500004)
    patch("stubs", full, "cmp r0,#4", f"b {stubs['full']}")

    # Somebody arrives: who's there, then everything about the own characters
    patch("field", 0x021CE2F0, "bl 0x0205e340", f"blx {arm['send_who']}")
    patch("field", MESSAGES + 4 * 0x2E, struct.pack("<I", 0x021CE2FC), struct.pack("<I", to["who"]))
    patch("field", 0x021B0B10, "bl 0x0202ae28", f"blx {arm['create']}")
    patch("field", 0x021B04FC, "bl 0x02010838; ldrb r2,[r4,#0x22]; ldrb r1,[r0,#0xf7c]",
          f"bl {stubs['own']}; ldrb r2,[r4,#0x22]; ldrb r1,[r0,#0xf7e]")

    # Who's there, and who has done their part of an arrival: the game has four bytes, 5 and 6 have their own two
    stub("nobody", f"push {{r3,lr}}; blx {arm['nobody']}; mov r1,#0; pop {{r3,pc}}")
    patch("field", 0x021AF5CC, "mov r1,#0", f"bl {stubs['nobody']}")
    patch("field", 0x021B01A8, "ldrb r1,[r4,#0xc]; mov r2,#1; mov r0,#2; add r1,r4,r1; strb r2,[r1,#0x1b]",
          f"mov r0,r4; blx {arm['states']}; mov r0,#2; mov r0,r0; mov r0,r0")
    stub("gone", f"push {{r3,lr}}; mov r0,sb; mov r1,r6; mov r2,#0; blx {arm['gone']}; pop {{r3,pc}}")
    patch("field", 0x021AF8AC, "add r0,sb,r6; mov r1,#0; strb r1,[r0,#0x1b]", f"bl {stubs['gone']}; mov r0,r0; mov r0,r0")
    patch("field", 0x021B0228, "mov r2,#1; mov r4,r0; mov r3,r2; mov r0,r2; b 0x021b0260",
          f"mov r4,r0; ldrb r1,[r0,#0x1f]; blx {arm['all_did']}; mov r2,r0; b 0x021b0268")
    stub("all_did", f"push {{r0,lr}}; ldrb r1,[r0,#0x20]; blx {arm['all_did']}; mov r3,r0; pop {{r0,pc}}")
    patch("field", 0x021B0430, "mov r3,#1; mov ip,r3; mov r1,r3; b 0x021b0464", f"bl {stubs['all_did']}; b 0x021b046c; mov r0,r0; mov r0,r0")
    stub("one_did", f"ldr r12,={to['one_did']}; bx r12; .ltorg")
    patch("field", 0x021AFB34, "ldrb r2,[r0,#0x27]", f"b {stubs['one_did']}")

    # The host sends all others too
    stub("next", f"mov r0,r5; blx {arm['next']}; movs r4,r0; bmi 0x021b05e8; bl 0x0200f398; b 0x021b0654")
    patch("field", 0x021B05DC, "ldrb r1,[r5,#0x24]", f"b {stubs['next']}")
    # Numbers with four bits in a message: 233 and 234 are 9 and 10 there
    stub("four_bits", f"cmp r1,#8; orrhs r1,r1,#0xe0; b {CHARACTER}")
    stub("fights", "cmp r1,#8; orrhs r1,r1,#0xe0; b 0x020a35f0")
    stub("four_bits5", "lsr r5,r1,#0x1c; cmp r5,#8; orrhs r5,r5,#0xe0; bx lr")
    patch("field", 0x021C43B4, f"bl {CHARACTER}", f"bl {stubs['four_bits']}")
    patch("field", 0x021C43F8, "bl 0x020a35f0", f"bl {stubs['fights']}")
    patch("field", 0x021C4108, "lsr r5,r1,#0x1c", f"bl {stubs['four_bits5']}")
    # With three bits they're 4 and 5. id + (id >> 6) has those at its end, and leaves 0 to 3 as they are.
    stub("three_bits", f"cmp r1,#4; addhs r1,r1,#229; b {CHARACTER}")
    for at, old, new in (
            (0x021CC774, "lsr r3,r2,#16", "add r3,r8,r8,lsr #6"),
            (0x021CCC64, "and r1,r5,#0xff", "add r1,r5,r5,lsr #6"),
            *((at, "and r1,r4,#0xff", "add r1,r4,r4,lsr #6") for at in (0x021CCDEC, 0x021CCEBC, 0x021CD014, 0x021CD0F0)),
            (0x021C9D78, "and r0,sb,#0xff", "add r0,sb,sb,lsr #6"),
            (0x021C9E5C, "and r1,r8,#0xff", "add r1,r8,r8,lsr #6"),
            (0x021C9D58, "cmp sb,#3", "cmp sb,#234"),
            (0x021C9E2C, "cmp r8,#3", "cmp r8,#234"),
            (0x021C9F34, "lsrs sb,r0,#0x1d; bmi 0x021c9f48; cmp sb,#3; movle r0,#1; ble 0x021c9f4c; mov r0,#0",
             "lsr sb,r0,#0x1d; cmp sb,#4; addhs sb,sb,#229; mov r0,#1; mov r0,r0; mov r0,r0")):
        patch("field", at, old, new)
    for at, reg in ((0x021CE880, "r5"), (0x021CF1FC, "r7")):
        stub(f"three{at:x}", f"add r0,{reg},{reg},lsr #6; lsl r0,r0,#0x1d; bx lr")
        patch("field", at, f"lsl r0,{reg},#0x1d", f"bl {stubs[f'three{at:x}']}")
    for at, reg, call in ((0x021CC8F8, "r0", 0x020897C4), (0x021CC960, "r1", 0x020E3B9C)):
        stub(f"three{at:x}", f"cmp {reg},#4; addhs {reg},{reg},#229; b {call}")
        patch("field", at, f"bl {call}", f"bl {stubs[f'three{at:x}']}")
    for at in (0x021CC854, 0x021CCD28, 0x021CCF88, 0x021CD1C4, 0x021CE8C4, 0x021CF24C):
        patch("field", at, f"bl {CHARACTER}", f"bl {stubs['three_bits']}")
    # What somebody looks like goes into a table for 0 to 3
    stub("look", "cmp r5,#4; pophs {r3-r7,pc}; add r0,r6,#0x35c; b 0x021c464c")
    patch("field", 0x021C4648, "add r0,r6,#0x35c", f"b {stubs['look']}")

    # Battles: 5 and 6 can fight too. consoles.py has the message that says who does.
    stub("fighters", f"add r0,r8,#0x50; mov r1,r7; blx {arm['fighters']}; b 0x023DAD60")
    jump = word("resident", 0x023DAD1C)
    assert jump >> 24 == 0x1A                       # bne, to the counting in friends.py
    patch("resident", 0x023DAD1C, struct.pack("<I", jump), f"bne {stubs['fighters']}")
    for at in (0x021C6984, 0x021C6A8C):
        patch("field", at, "asr r1,r1,#0x18", "lsr r1,r1,#0x18")

    # The battle screen for six, before it starts
    stub("open", f"push {{r3,lr}}; mov r2,r8; blx {arm['screen']}; pop {{r3,pc}}")
    patch("loader", 0x023D5A9C, "bl 0x020c8300", f"bl {stubs['open']}")
    stub("opened", f"push {{r0,lr}}; mov r0,r5; blx {arm['menus']}; pop {{r0,lr}}; cmp r0,#1; bx lr")
    patch("loader", 0x023D5AAC, "cmp r0,#1", f"bl {stubs['opened']}")
    # Who can be chosen for healing: everyone, not only the player's own
    stub("targets", f"""push {{r0-r3,r12,lr}}; bl 0x0202ae28; bl 0x0202b7e8; cmp r0,#0; ldreq r4,={SIDE}
        ldrne r4,={to['all']}; pop {{r0-r3,r12,pc}}; .ltorg""")
    patch("resident", 0x023D9884, "ldr r4,[pc,#0x6c]", f"bl {stubs['targets']}")
    # The tactics for six look at the four who need help most. Equal ones take turns, with a number that each console counts by
    # itself since it's on. Now it starts from the battle's dice, which are the same everywhere when a round begins.
    assert arm9.count(asm("mov r0,#0x4a; mov r7,#0; add r9,sp,#4; orr r0,r0,#0x4d00; ldrh r6,[r1,r0]!", 0)) == 1
    begin = target("battle", 0x021697CC)
    stub("round", f"""push {{r0-r3,r12,lr}}; bl 0x0202ae28; bl 0x0202b7e8; cmp r0,#0; ldrne r0,[sp]; ldrhne r1,[r0]
        ldrne r0,={TURNS}; strhne r1,[r0]; pop {{r0-r3,r12,lr}}; b {begin:#x}; .ltorg""")
    patch("battle", 0x021697CC, f"bl {begin:#x}", f"bl {stubs['round']}")
    # Whose commands are waited for: all of the player's own. These two only run while friends are connected.
    for bl, count, reg in ((0x0217FBA8, 0x0217FBB0, "r6,[r5"), (0x0217FE40, 0x0217FE4C, "r7,[r6")):
        patch("battle", bl, "bl 0x02010838", f"bl {stubs['own']}")
        patch("battle", count, f"ldrb {reg},#0xf7c]", f"ldrb {reg},#0xf7e]")
    # A command that arrives, and tactics
    patch("battle", 0x0217449C, "cmp r0,#3", "cmp r0,#234")
    patch("battle", 0x02176080, "cmp r5,#4", "cmp r5,#235")     # Everyone chooses again in the next round
    patch("turns", 0x021DA234, "cmp r1,#3", "cmp r1,#234")      # Shown to friends while it's being chosen
    patch("turns", 0x021DA438, "cmp r7,#3", "cmp r7,#234")
    stub("tell", f"push {{lr}}; add r0,sp,#4; blx {arm['tell_tactics']}; pop {{lr}}; add r1,sp,#0; bx lr")
    patch("field", 0x021C8570, "add r1,sp,#0", f"bl {stubs['tell']}")
    stub("take", f"push {{lr}}; sub r0,r5,#4; blx {arm['take_tactics']}; ldrb r0,[r7,#3]; pop {{pc}}")
    patch("field", 0x021C8630, "ldrb r0,[r7,#3]", f"bl {stubs['take']}")
    # Loops over the player's own commands. Alone they stay with the game's four.
    stub("own_now", f"""push {{r4,lr}}; mov r4,r0; bl 0x0202ae28; bl 0x0202b7e8; cmp r0,#0; ldrne r0,={SIDE - 0xF78}
        addeq r0,r4,#0x204; addeq r0,r0,#0x2800; pop {{r4,pc}}; .ltorg""")
    for reg in ("fp", "r7"):
        stub(f"count_{reg}", f"ldr r0,={SIDE - 0xF78}; cmp {reg},r0; ldrbeq r0,[{reg},#0xf7e]; ldrbne r0,[{reg},#0xf7c]; bx lr; .ltorg")
    for bl, count, reg in ((0x021D98AC, 0x021D9950, "fp"), (0x021DA378, 0x021DA408, "fp"),
                           (0x021DACC4, 0x021DAD10, "r7"), (0x021DBF64, 0x021DBFE0, "r7")):
        patch("turns", bl, "bl 0x02010838", f"bl {stubs['own_now']}")
        patch("turns", count, f"ldrb r0,[{reg},#0xf7c]", f"bl {stubs[f'count_{reg}']}")

    # EXP from the console of whoever started the battle, for everyone there. The others wait for it.
    for at in (0x021EE34C, 0x021F022C):
        patch("end", at, "bl 0x021cd590", f"blx {arm['tell_exp']}")
    for at in (0x021EE4E4, 0x021F02C0):
        patch("end", at, "bl 0x02160fd4", f"blx {arm['exp_there']}")
    nothing = word("field", MESSAGES + 4 * 0x51)
    assert word("field", nothing) == 0xE12FFF1E         # The game does nothing with this type
    patch("field", MESSAGES + 4 * 0x51, struct.pack("<I", nothing), struct.pack("<I", to["hear_exp"]))

    # A level-up: the message with the skills (0x12) makes the others work out the attributes, and the levels only came behind it.
    # The second vocation counts for them, so the levels go first. And the page counts its rows, the last two are 233 and 234.
    patch("end", 0x021F0FF4, """cmp r5,#0; ldreq r0,[r4]; addeq r0,r0,#2; streq r0,[r4]; beq 0x021f1214
        ldr r0,[pc,#0x21c]; mov r1,#0x35; bl 0x0209c6e8; mov r0,r7; bl 0x021ce704
        mov r1,#0; mov r0,r7; mov r2,r1; mov r3,#1; bl 0x021cc730
        mov r1,#0; mov r0,r7; mov r2,r1; mov r3,r1; bl 0x021c9e00; ldr r0,[r4]; add r0,r0,#1; str r0,[r4]""",
          """cmp r5,#0; moveq r0,#6; streq r0,[r4]; beq 0x021f1214
        ldr r0,[pc,#0x220]; mov r1,#0x35; bl 0x0209c6e8; cmp r7,#4; addge r7,r7,#229
        mov r1,#0; mov r0,r7; mov r2,r1; mov r3,#1; bl 0x021cc730; mov r0,r7; bl 0x021ce704
        mov r1,#0; mov r0,r7; mov r2,r1; mov r3,r1; bl 0x021c9e00; mov r0,#5; str r0,[r4]""")

    # The vocation service: a reset skill tree, and HP and MP after a change of the second vocation
    stub("service", f"push {{r4,lr}}; mov r4,r0; bl {names['alltrades']}; mov r1,r4; blx {arm['service']}; pop {{r4,pc}}")
    patch("stubs", 0x027C80D4, f"bl {names['alltrades']}", f"bl {stubs['service']}")

    # Somebody joins a running battle. Up to five at once, the game has room for four on the stack.
    patch("field", 0x021B88D4, "sub sp,sp,#0x10", "sub sp,sp,#0x18")
    patch("field", 0x021B8934, "mov r1,#0x10", "mov r1,#0x18")
    patch("field", 0x021B8A2C, "add sp,sp,#0x10", "add sp,sp,#0x18")
    stub("wait", "cmp r7,#0; bne 0x021b89c8; ldr r0,[r8,#0x6b0]; b 0x021b8994")
    patch("field", 0x021B8990, "ldr r0,[r8,#0x6b0]", f"b {stubs['wait']}")
    for at in (0x021DCEC8, 0x021DD140):
        patch("turns", at, "bl 0x0215fad4", f"blx {arm['next_joiner']}")
    # The game's tables for 0 to 3 there. The mod has bigger ones, a battle that begins uses them for everyone.
    stub("moves", "push {r3,lr}; mov r0,r4; bl 0x023d9000; mov r1,#0x70; mul r0,r1,r0; ldr r1,=0x023d9b00; add r0,r0,r1; "
         "str r0,[sp,#0x28]; pop {r3,pc}; .ltorg")
    patch("turns", 0x021DCF98, "mov r0,#0x70; mul r0,r4,r0; str r0,[sp,#0x20]; add r0,fp,r0",
          f"bl {stubs['moves']}; mov r0,r0; mov r0,r0; mov r0,r0")
    patch("turns", 0x021DCFB8, "add r1,fp,r0", "mov r1,r0")
    patch("turns", 0x021DCFC4, "ldr r1,[sp,#0x74]; mov r2,#0xc; mla r1,r4,r2,r1", "mov r0,r4; bl 0x023d9540; mov r1,r0")
    patch("turns", 0x021DD0BC, "ldr r0,[sp,#0x80]; add r1,r5,#0x44; add r0,r0,r4,lsl #4",
          "mov r0,r4; bl 0x023d9500; add r1,r5,#0x44")
    patch("turns", 0x021DD0CC, "ldr r0,[sp,#0x80]; ldr r1,[r5,#0x54]; add r0,r0,r4,lsl #4",
          "mov r0,r4; bl 0x023d9500; ldr r1,[r5,#0x54]")
    stub("place", "cmp r1,#233; bxeq lr; cmp r1,#234; cmpne r1,#3; bx lr")
    patch("battle", 0x02167FF4, "cmp r1,#3", f"bl {stubs['place']}")
    stub("rows", f"push {{r0,lr}}; mov r0,sl; blx {arm['more_rows']}; pop {{r0,lr}}; b 0x02174b14")
    patch("turns", 0x021DD1A4, "bl 0x02174b14", f"bl {stubs['rows']}")
    # Somebody leaves it: a row less
    stub("leaves", f"""push {{r3,lr}}; bl 0x020a368c; mov r0,sl; blx {arm['more_rows']}
        add r0,sl,#0x760; add r0,r0,#0x3000; bl 0x02174b14; pop {{r3,pc}}""")
    patch("turns", 0x021DBD90, "bl 0x020a368c", f"bl {stubs['leaves']}")
    for at, reg in ((0x02168244, "r5"), (0x0216829C, "r6"), (0x02168330, "r0"), (0x0216865C, "r5")):
        stub(f"arrivals{at:x}", f"ldr {reg},={to['arrivals']}; bx lr; .ltorg")
        patch("battle", at, f"add {reg},r0,#0x7700", f"bl {stubs[f'arrivals{at:x}']}")
    patch("battle", 0x0216825C, "cmp r6,#4", "cmp r6,#6")
    for at, reg in ((0x02168370, "r1"), (0x02168390, "r0"), (0x0216843C, "r1"), (0x02168514, "r1"), (0x0216860C, "r1")):
        patch("battle", at, f"ldrsb {reg},[sl]", f"ldrb {reg},[sl]")    # 233 isn't -23
    patch("battle", 0x02168614, "bl 0x0216867c", f"blx {arm['arrived']}")
    # Where everyone stands: a byte each for 0 to 3 and the monsters. 5 and 6 are in the last bytes (0x74) or behind the battle's
    # number (0x79). The game would write theirs far behind the message.
    patch("field", 0x021C81D8, "cmp r2,#8", "cmp r2,#10")
    stub("stands74", "cmp sl,#233; add r1,r6,sl; subge r1,r1,#221; bx lr")
    patch("field", 0x021C8234, "add r1,r6,sl", f"bl {stubs['stands74']}")
    stub("none79", "strh r4,[r8,#0xc]; mvn r1,#0; strh r1,[r8,#0xe]; bx lr")
    patch("field", 0x021C89A0, "strh r4,[r8,#0xc]", f"bl {stubs['none79']}")
    stub("stands79", "cmp r1,#233; subge r1,r1,#219; strb r0,[r8,r1]; bx lr")
    patch("field", 0x021C8A28, "strb r0,[r8,r1]", f"bl {stubs['stands79']}")
    for at, reg, less in ((0x021C8324, "r8", 221), (0x021C8B20, "r5", 219)):
        stub(f"stands{at:x}", f"cmp {reg},#4; ldrblo r1,[r6,{reg}]; subhs r1,{reg},#{less}; ldrbhs r1,[r6,r1]; cmp r0,#0; bx lr")
        patch("field", at, f"ldrbne r1,[r6,{reg}]", f"blne {stubs[f'stands{at:x}']}")

    # The vocation icons on the cards: the picture of the second one (Warrior) is where the sign for the connection has its own. It
    # goes to the first place, which is empty.
    stub("icons", """push {lr}; ldr r0,=0x027b3980; mov r1,#0x3700; mov r2,#0x80; bl 0x027b2d00
        ldr r0,=0x027b3a00; mov r1,#0x3800; mov r2,#0x580; pop {lr}; b 0x027b2d00; .ltorg""")
    stub("icon", "cmp sb,#1; lslne r3,sb,#2; moveq r3,#0; bx lr")
    stub("small_icon", "cmp r0,#1; addne r1,r1,r0,lsl #2; bx lr")
    for where, sends, first, draws in (("raised", 0x027AB110, 0x027AB028, 0x027A952C), ("menu", 0x021700D0, 0x0216FFE8, 0x0216E4EC)):
        patch(where, sends, "ldr r0,[pc,#0x54]; mov r1,#0x3700; mov r2,#0x680; bl 0x027b2d00", f"bl {stubs['icons']:#x}; mov r0,r0; mov r0,r0; mov r0,r0")
        patch(where, first, "ldr r1,[r1]", "ldr r1,[r1,#0x80]")
        patch(where, draws, "lsl r3,sb,#2", f"bl {stubs['icon']:#x}")
    patch("stubs", 0x027B2C40, "add r1,r1,r0,lsl #2", f"bl {stubs['small_icon']:#x}")

    assert len(code) <= END - CODE, len(code)
    for name, number in OTHERS:
        ovs[number].data = bytes(others[name])
        rom.files[ovs[number].fileID] = ovs[number].save(compress=ovs[number].compressed)
    ovs[17].data = bytes(field)
    rom.files[ovs[17].fileID] = ovs[17].save(compress=ovs[17].compressed)
    rom.setFileByName("water/qmark.bin", bytes(raised))
    rom.setFileByName("water/walk6.bin", bytes(walk))
    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(ovs)
    expand(arm9, CODE, code, 0)
    rom.arm9 = bytes(arm9)
    rom.saveToFile(str(source))
    return len(code), END - CODE
