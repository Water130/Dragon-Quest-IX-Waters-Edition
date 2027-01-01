"""Six consoles: a host and up to five friends, instead of three.

The first three friends have the numbers 1 to 3 like in the original game. The fourth and fifth have 233 and 234, the numbers of
the characters 5 and 6 in together.py, if those aren't the host's companions. See native/consoles.c."""
import os
import struct
import subprocess

from abilities import GAINED
from modifiers import _section
from rebalance import expand

CODE, END = 0x026EFE00, 0x026F1C00      # Two blocks of the extra memory, behind together.py
API = ("update send receive present knows nobody_knows said step_aside step_back seen all_seen all_done "
       "list clear clear_all find in_it all_known is_known set begin remove left claim waiting who_fights fights others_fight marks they_fight "
       "fighting people done ready near looks tell_fights cards card_of card_up card_down card_why card event").split()
OTHERS = (("battle", 0), ("menu", 2), ("talk", 3), ("event", 4), ("end", 23), ("join", 25), ("turns", 26))
SENT = 84                               # Bytes of a frame in the air: a header of 16 and four messages of 17
FRIENDS = 5
SENDS = 0x02102400                      # The game's own place for sending is too small. Here is a part of the wireless library's
                                        # memory for another way to exchange data, which the game never starts.
WRITES, WAITS, BUSY, ANSWERS, JOINS = 0x02102600, 0x02102640, 0x021026A0, 0x021026B0, 0x02102700
OLD, OLD_END = 0x0202B304, 0x0202B7E8    # The rest of the game's own update(), which ours replaces
CLEARED, CLEARED_END = 0x02102710, 0x02102BE0       # The rest of it is for consoles.c. The game clears it when it starts

# The game sets a bit for each player, shifted by their number. For 233 and 234 these are the bits 4 and 5.
BITS = {
    "game": (0x020931C8, 0x020E360C, 0x020E3690, 0x020E36F4, 0x020E3778,
             # Switches, holes and lifts on the floor: who stands on them, here and in the others' messages
             0x020A8850, 0x020A88BC, 0x020A8A60, 0x020A8A84, 0x020A8AE8, 0x020A8B30, 0x020A8C70, 0x020A8CF4, 0x020A8D6C, 0x020A8D78, 0x020A8DDC,
             # Who watches a scene, and who has seen it
             0x020E3A54, 0x020E3AB8, 0x020E3ACC, 0x020E3B20),
    "field": (0x0218D4C4, 0x0218D4DC, 0x0218D4F8, 0x0219474C, 0x0219475C, 0x02195190, 0x021951CC, 0x02195514, 0x021AFAF0, 0x021AFB04, 0x021B123C, 0x021B1364,
              0x021B138C, 0x021B13A8, 0x021B145C, 0x021BB6C8, 0x021BB6E0, 0x021BE6E0, 0x021BE8E4, 0x021BE990, 0x021CBD3C, 0x021CF588, 0x021D0470),
    "end": (0x021EED64, 0x021EED98, 0x021F4BE0),
    "turns": (0x021D9AA4, 0x021DD2CC, 0x021DD2D4),
}
# Loops over the players 0 to 3 go on with 233 and 234: where it goes back to the beginning, and the register
LOOPS = {
    "game": ((0x02028984, "r8"), (0x02073EC4, "r7"), (0x020793C0, "r6"), (0x020794F8, "r6"), (0x02093184, "r8"),
             (0x0202C308, "r5"), (0x0205E318, "r8"), (0x0205E7D4, "r8"), (0x020931DC, "fp"), (0x020E363C, "r7"), (0x020E36B0, "r7")),
    "field": ((0x021905A0, "sb"), (0x021944F0, "sl"), (0x0219458C, "sl"), (0x02194778, "r0"), (0x021951E0, "r5"), (0x0219573C, "r7"), (0x021AF3EC, "r8"), (0x021AFE74, "r7"),
              (0x021B0CE0, "r8"), (0x021B124C, "r5"), (0x021B13BC, "r8"), (0x021B1410, "r8"), (0x021B6660, "sl"), (0x021BB708, "sb"),
              (0x0219EBD8, "sb"), (0x021BB8B4, "r8"), (0x021C12A8, "r6"),
              (0x021929F0, "r8"), (0x02196278, "sb"), (0x0219A1C0, "r4"), (0x0219B328, "r7"), (0x021A4BD4, "r7"),
              (0x021CA284, "sl"), (0x021972BC, "sl"), (0x021B075C, "r7"), (0x021C2658, "r5")),
    "battle": ((0x021607B0, "r8"), (0x02163E34, "r8"), (0x02168E14, "r8")),
    "end": ((0x021EDA88, "r6"), (0x021F41FC, "sl"), (0x021F4BF0, "r4")),
    "turns": ((0x021DA178, "sb"), (0x021DD2EC, "r6"), (0x021DD5CC, "sl")),
    "event": ((0x02168868, "sb"),),
}
# 233 as a byte with a sign would be -23
UNSIGNED = {
    "game": (0x0202BE40, 0x0202BEA8, 0x0202BF10, 0x0202C1C8, 0x020618B8, 0x02063D6C, 0x02063D8C, 0x02063DA4, 0x020A36C8,
             0x020E3CC0, 0x020E3E0C, 0x020E3E3C, 0x020E3E80),
    "field": (0x02190690, 0x02190924, 0x021AF3F8, 0x021B06E8,
              # Who a message is for, or who it's about
              0x021B6B18, 0x021BD58C, 0x021C44E0, 0x021C44F8, 0x021C6940, 0x021C6958, 0x021C9AB0, 0x021CBEF4, 0x021CC1E4, 0x021CC394,
              0x021CC3B4, 0x021CD7B0, 0x021CD7C4, 0x021CDB54, 0x021CDB68, 0x021CE664, 0x021CF5F0, 0x021D0430, 0x021D1658, 0x021D16D4,
              0x021D3B70, 0x021D3BA8, 0x021D3CB8, 0x021D3D20, 0x021D4060, 0x021D418C,
              # Whose battle it is
              0x021C6574, 0x021C67C0, 0x021C6CEC, 0x021C6F08, 0x021C712C, 0x021C7380, 0x021C78C8, 0x021C7F08, 0x021C8448,
              0x021CA4D0, 0x021CA704, 0x021CA94C, 0x021CACB0, 0x021CB328, 0x021CB9A8),
    "battle": (0x0215D9B0, 0x02163E68, 0x02163EA0, 0x02164134, 0x02164198, 0x02164258, 0x02164448, 0x02164B50, 0x02165EBC),
    "end": (0x021EDA54, 0x021EE050, 0x021EF768, 0x021F0140, 0x021F4F60),
    "join": (0x021DAED0,),
    "turns": (0x021DBDAC, 0x021DD2F0),
}


def _build(zig, work, source):
    folder = work / "consoles"
    folder.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env.setdefault("ZIG_GLOBAL_CACHE_DIR", str(work / "zig-global"))
    env.setdefault("ZIG_LOCAL_CACHE_DIR", str(work / "zig-local"))

    def run(*args):
        subprocess.run([str(zig), *map(str, args)], check=True, env=env)

    run("cc", "-target", "thumb-freestanding-eabi", "-mcpu=arm946e_s", "-mthumb", "-Oz", "-fno-builtin",
        "-ffreestanding", "-fno-stack-protector", "-fno-unwind-tables", "-fno-asynchronous-unwind-tables",
        "-fno-jump-tables", "-Wall", "-Wextra", "-Werror", "-c", source, "-o", folder / "consoles.o")
    (folder / "consoles.ld").write_text(f"""SECTIONS {{
  . = {CODE:#x}; .text : {{ KEEP(*(.start)) *(.text .text.*) *(.rodata .rodata.*) *(.data .data.*) . = ALIGN(4); }}
  . = {OLD:#x}; .old : {{ KEEP(*(.old)) *(.old.data) . = ALIGN(4); }}
  ASSERT(. <= {OLD_END:#x}, "The old update() is full")
  . = {CLEARED:#x}; .bss : {{ *(.bss .bss.*) }}
  ASSERT(. <= {CLEARED_END:#x}, "The cleared memory is full")
  /DISCARD/ : {{ *(.ARM.*) *(.comment) *(.note*) *(.eh_frame*) }}
}}
""", encoding="utf-8")
    run("ld.lld", "-T", folder / "consoles.ld", folder / "consoles.o", "-o", folder / "consoles.elf")
    for part in ("text", "old"):
        run("objcopy", "-O", "binary", f"--only-section=.{part}", folder / "consoles.elf", folder / f"{part}.bin")
    code, old = ((folder / f"{part}.bin").read_bytes() for part in ("text", "old"))
    code += bytes(-len(code) % 4)
    return code, old, dict(zip(API, struct.unpack_from(f"<{len(API)}I", code)))


def apply(source, zig, work, mod):
    asm, rom = mod.asm, mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    arm9, ovs = bytearray(rom.arm9), rom.loadArm9Overlays()
    field = bytearray(ovs[17].data)
    others = {name: bytearray(ovs[number].data) for name, number in OTHERS}
    raised = bytearray(rom.getFileByName("water/qmark.bin"))        # The name bar's cards that rise
    walk = bytearray(rom.getFileByName("water/walk6.bin"))          # The small bar on the map
    parts = {"game": (arm9, 0x02000000), "raised": (raised, 0x02780000), "walk": (walk, 0x023B0000),
             "stubs": (arm9, mod.AUTOLOAD7_BASE142 - mod._al7_file_off(arm9)[0]), "field": (field, ovs[17].ramAddress),
             **{name: (others[name], ovs[number].ramAddress) for name, number in OTHERS}}
    code, old_code, to = _build(zig, work, mod.NATIVE / "consoles.c")
    arm = {name: at - 1 for name, at in to.items() if name not in ("fighting", "ready", "card")}
    stubs = {}

    def stub(name, text):
        nonlocal code
        stubs[name] = CODE + len(code)
        code += text if isinstance(text, bytes) else asm(text, stubs[name])
        return stubs[name]

    def patch(where, at, old, new):
        old, new = (part if isinstance(part, bytes) else asm(part, at) for part in (old, new))
        assert len(old) == len(new), hex(at)
        data, base = parts[where]
        mod._patch_buf142(data, base, at, old, new, f"{where} consoles")

    def word(where, at):
        data, base = parts[where]
        return struct.unpack_from("<I", data, at - base)[0]

    word_of = lambda where, at: struct.pack("<I", word(where, at))

    def goes(where, at, name):          # A whole function of the game's moves to ours
        patch(where, at, struct.pack("<I", word(where, at)), f"b {stub('to_' + name, f'ldr r12,={to[name]}; bx r12; .ltorg'):#x}")

    names = "r0 r1 r2 r3 r4 r5 r6 r7 r8 sb sl fp r12 sp lr pc".split()

    def bits(where, at):
        old = word(where, at)
        assert old & 0x0E000090 == 0x10, hex(at)        # Something shifted by a register
        used = {old >> n & 15 for n in (0, 8, 12, 16)}
        free = next(n for n in (12, 3, 2, 1, 0) if n not in used)
        t, by = names[free], names[old >> 8 & 15]
        start = asm(f"push {{{t}}}; and {t},{by},#0xc0; add {t},{t},{t},lsr #3; add {t},{by},{t},lsr #3", 0)     # 27 more for 233 and 234
        new = lambda to: start + struct.pack("<I", old & ~0xF00 | free << 8) + asm(f"pop {{{t}}}; b {at + 4:#x}", to + len(start) + 4)
        patch(where, at, struct.pack("<I", old), f"b {old_stub(new):#x}")

    # What's left of functions of the game's that nobody calls any more: the way to take in the others' packets (the jump over it
    # is further down), update() behind our own code there, and three about the battles that are going on
    rooms = [[0x0202BF84, 0x0202BFE4], [OLD, OLD_END], [0x0207DAA8, 0x0207DB64], [0x0207DBBC, 0x0207DCF8], [0x0207D808, 0x0207D988]]

    def old_stub(text):
        made = text if callable(text) else lambda at: asm(text, at)
        room = next((room for room in rooms if room[0] + len(made(room[0])) <= room[1]), None)
        if not room:
            return stub(f"more{len(code):x}", made(CODE + len(code)))
        at, new = room[0], made(room[0])
        room[0] += len(new)
        patch("game", at, bytes(arm9[at - 0x02000000:at - 0x02000000 + len(new)]), new)
        return at

    def loop(where, at, reg, *, always=False, limit="", keep=""):
        old = word(where, at)
        assert (old >> 24, word(where, at - 4) & 0xFFF00FFF) in (       # cmp #4; blt or blo, or the same written in another way
            (0xBA, 0xE3500004), (0x3A, 0xE3500004), (0xDA, 0xE3500003), (0xBA, 0xE3500005)), hex(at)
        start = at + 8 + (((old & 0xFFFFFF) ^ 0x800000) - 0x800000) * 4
        if f"more_{reg}" not in stubs:
            stub(f"more_{reg}", f"""push {{r0-r3,r12,lr}}; bl 0x0202ae28; bl 0x0202b7e8; cmp r0,#0; pop {{r0-r3,r12,lr}}
                moveq {reg},#235; movne {reg},#233; bx lr""")
        more = f"moveq {reg},#233" if always else f"bleq {stubs[f'more_{reg}']:#x}"
        text = f"cmp {reg},#4; {more}; {keep}{limit}cmp {reg},#235; blo {start:#x}; b {at + 4:#x}"
        patch(where, at, struct.pack("<I", old), f"b {old_stub(text):#x}")

    patch("game", OLD, bytes(arm9[OLD - 0x02000000:OLD - 0x02000000 + len(old_code)]), old_code)
    rooms[1][0] += len(old_code)
    for where, places in BITS.items():
        for at in places:
            bits(where, at)
    for where, places in LOOPS.items():
        for at, reg in places:
            loop(where, at, reg)
    loop("field", 0x021BE910, "r6", always=True)
    loop("field", 0x021BE9BC, "r6", always=True)
    loop("field", 0x0219D4B8, "r0", keep="str r0,[sp,#0x20]; ")
    # Where new monsters appear: near somebody, but there's only room for four of them
    loop("game", 0x020735CC, "r5", limit="cmp sb,#4; bhs 0x020735d0; ")
    # A monster nobody is near goes away again
    loop("field", 0x021A1CB8, "sl")
    # Is anybody in this battle still alive? Otherwise the monster stays on the map.
    loop("battle", 0x02163D5C, "sb")
    # Whose name the victory gets
    loop("end", 0x021F07E8, "sb")
    # The crossed swords of a battle on the map above, up to four
    loop("game", 0x02023FFC, "r6", limit="cmp r5,#4; bhs 0x02024000; ")
    patch("game", 0x02023EA4, "add r0,r6,#0x54; and r0,r0,#0xff", "and r0,r6,#3; add r0,r0,#0x54")
    # A player and their companions, 5 and 6 only have themselves then. Without that the sign for a scene stayed above them.
    lone = old_stub("""mov r0,#0; strb r0,[sb]; and r8,sl,#0xff; sub r0,r8,#233; cmp r0,#2; bhs 0x020dc714; bl 0x0200f398; mov r1,r8
        bl 0x0200ff68; cmp r0,#0; bne 0x020dc714; strb r8,[fp]; mov r0,#1; strb r0,[sb]; b 0x020dc714""")
    patch("game", 0x020DC57C, "mov r0,#0", f"b {lone:#x}")
    # Signs above players, up to three
    for at in (0x0219B250, 0x0219B2B8):
        patch("field", at, "cmp r6,#3", "cmp r6,#5")
    # Is only one of them left on that map?
    loop("field", 0x021C8D98, "r6", limit="cmp r7,#2; bhs 0x021c8d9c; ")
    for where, places in UNSIGNED.items():
        for at in places:
            old = word(where, at)
            assert old & 0x0FB000F0 == 0x019000D0, hex(at)      # ldrsb with a number or a register behind the address
            rn, rd, low = old >> 16 & 15, old >> 12 & 15, (old >> 4 & 0xF0) | (old & 15)
            low = f"#{low}" if old & 0x00400000 else names[low]
            new = struct.unpack("<I", asm(f"ldrb {names[rd]},[{names[rn]},{low}]", at))[0]
            patch(where, at, struct.pack("<I", old), struct.pack("<I", old & 0xF << 28 | new & ~(0xF << 28)))

    # The connection: the wireless group, its packets, and who has which number
    goes("game", 0x0202B300, "update")
    for at, last in ((0x0202BCCC, "0x38"), (0x0202BD08, "0x48")):
        table = f"add r2,r0,r3; add r2,r2,#0x1000; ldrsb r2,[r2,#{last}]; cmp r1,r2"
        start = f"mov r3,#0; b {at + 0x20:#x}; {table}; beq {at + 0x28:#x}; add r3,r3,#1; cmp r3,#0x10; blt {at + 8:#x}"
        patch("game", at, start, f"""and r1,r1,#0xff; mov r3,#0; add r2,r0,r3; add r2,r2,#0x1000; ldrb r2,[r2,#{last}]; cmp r1,r2
            beq {at + 0x28:#x}; add r3,r3,#1; cmp r3,#0x10; blt {at + 8:#x}""")
    goes("game", 0x0202BD78, "nobody_knows")
    patch("game", 0x0202BF68, "add r0,sl,#0x7c0; bl 0x0202dce4", f"mov r0,sl; blx {arm['send']}")
    patch("game", 0x0202BF78, "mov sb,#0; mov r7,#0x74; add r8,sl,#0xbc0", f"mov r0,sl; blx {arm['receive']}; b 0x0202bfe4")
    for at in (0x0202C010, 0x0202C044):
        patch("game", at, "cmp r1,#4", "cmp r1,#6")
    patch("game", 0x0205E6E0, "cmp r7,#5", "cmp r7,#4")
    for at, reg, old, new in ((0x0202DB7C, "r4", 0x340, 0x400), (0x0202DB84, "r12", 0x1E0, 0x200), (0x0202DBB0, "r2", 0x1D4, 508),
                              (0x0202DBBC, "r0", 0x74, SENT), (0x0202DBC4, "r0", 3, FRIENDS), (0x0202DC58, "r3", 0x440, 0x480),
                              (0x0202CC28, "r2", 15, 63), (0x0202D4D8, "r2", 15, 63), (0x0202CC30, "r3", 0x74, SENT), (0x0202D4E0, "r3", 0x74, SENT)):
        patch("game", at, f"mov {reg},#{old}", f"mov {reg},#{new}")
    for at in (0x0202CB5C, 0x0202D3EC):
        patch("game", at, struct.pack("<I", 0x021017A0), struct.pack("<I", SENDS))

    # "... more players can join"
    stub("people", f"push {{r2,r3,r12,lr}}; ldr r0,[sp,#0x10]; blx {arm['people']}; mov r1,r0; pop {{r2,r3,r12,pc}}")
    for at in (0x0202C3DC, 0x0202C40C):
        patch("game", at, "ldr r1,[sp]", f"bl {stubs['people']}")
    patch("talk", 0x02164C58, "rsb r2,r2,#4", "rsb r2,r2,#6")
    patch("talk", 0x02166770, "rsb fp,r1,#4", "rsb fp,r1,#6")

    # Who's on this console
    stub("present", f"push {{r0-r3,r12,lr}}; blx {arm['present']}; pop {{r0-r3,r12,lr}}; add r0,r6,#0x3000; bx lr")
    patch("field", 0x02194CC8, "add r0,r6,#0x3000", f"bl {stubs['present']}")
    patch("field", 0x021B13F0, "ldrb r1,[r4,#9]; ldrh r2,[r0,#2]; lsl r0,sb,r1; lsl r1,r2,#0x1b; tst r0,r1,lsr #28",
          f"ldrb r1,[r4,#9]; blx {arm['knows']}; cmp r0,#0; mov r0,r0; mov r0,r0")
    patch("field", 0x021AF210, "cmp r0,#4", "cmp r0,#235")
    # What everyone said last: the row of a player
    for at, reg, by in ((0x021B6E20, "r1", "r5"), (0x021D0B94, "r2", "r6"), (0x021D0C70, "r0", "r2")):
        low = " ".join(r for r in ("r0", "r1", "r2", "r3") if r != reg).split()
        stub(f"said{at:x}", f"""push {{{','.join(low)},r12,lr}}; sub sp,sp,#8; and r0,{by},#0xff; blx {arm['said']}; str r0,[sp]
            bl 0x0218b5b0; add r0,r0,#0x35c; add r0,r0,#0x4000; ldr {reg if reg != 'r0' else 'r1'},[sp]
            sub {reg},{reg if reg != 'r0' else 'r1'},r0; add sp,sp,#8; pop {{{','.join(low)},r12,pc}}""")
        patch("field", at, f"mul {reg},{by},r1", f"bl {stubs[f'said{at:x}']}")
    goes("field", 0x021BD3D4, "step_aside")
    goes("field", 0x021BD440, "step_back")
    # Messages that say who they're for, or who somebody is, in a few bits. Where there are only two of them, a third one is set
    # for 233 and 234.
    for at, old, new in (
            (0x021CDC64, "ldrh r3,[r4]", "and r1,r6,#3"),
            (0x021CDC68, struct.pack("<I", word("field", 0x021CDC68)), "and r3,r6,#0x80"),
            (0x021CDC6C, "lsl r2,r2,#0x12; and r1,r3,r1; orr r1,r1,r2,lsr #16", "orr r1,r1,r3,lsl #8; orr r1,r1,r5,lsl #2; mov r3,r3"),
            (0x021CDD60, "lsl r1,r1,#0x10; lsr r1,r1,#0x12", "lsl r1,r1,#0x11; lsr r1,r1,#0x13"),
            (0x021D04EC, "ldrb r1,[sb,#3]; and r0,r7,#0xff; and r0,r0,#3; bic r1,r1,#3; orr r1,r1,r0", "and r1,r7,#0x83" + "; mov r0,r0" * 4),
            (0x021D06F4, "lsl r2,r1,#0x1e; cmp r0,r2,lsr #30", "eor r2,r1,r0; tst r2,#0x83"),
            (0x021D1140, "ldrb sl,[r4,#0xe]", "and sl,sb,#0x80"),
            (0x021D15E8, "lsl r1,r1,#0x1e; cmp r0,r1,lsr #30", "eor r1,r1,r0; tst r1,#0x83"),
            (0x021D16B8, "lsl r1,r1,#0x1e; cmp r0,r1,lsr #30", "eor r1,r1,r0; tst r1,#0x83"),
            (0x021D21A8, "ldrh r2,[r7,#0xe]", "and r2,r4,#0x80"),
            (0x021D21B4, "lsl r1,r4,#0x1e; bic r0,r2,#0x30; orr r0,r0,r1,lsr #26", "and r1,r4,#3; lsl r0,r1,#4; orr r0,r0,r2,lsl #8"),
            (0x021D2274, struct.pack("<I", 0xFFFF003F), struct.pack("<I", 0xFFFF803F)),
            (0x021D2298, "lsl r0,r2,#0x10; lsr r1,r0,#0x16", "lsl r0,r2,#0x11; lsr r1,r0,#0x17"),
            (0x021D10A0 - 4, "lsl r1,r1,#0x19; cmp r0,r1,lsr #25", "eor r1,r1,r0; tst r1,#0x7f"),
            (0x021CF898, "lsl r1,r1,#0x18; cmp r0,r1,asr #27", "and r0,r0,#15; cmp r0,r1,asr #3"),
            (0x021C4384, "lsl r1,r1,#0x18; cmp r0,r1,lsr #28", "eor r1,r0,r1,lsr #4; tst r1,#15"),
            (0x021C82D8, "lsl r2,r1,#0x1c; cmp r0,r2,lsr #28", "eor r2,r1,r0; tst r2,#15"),
            (0x021CDA00, "lsl r1,r1,#0x1c; cmp r0,r1,lsr #28", "eor r1,r1,r0; tst r1,#15"),
            (0x021CDA38, "lsl r0,r0,#0x18; asr r0,r0,#0x18", "cmp r0,#8; orrhs r0,r0,#0xe0"),
            (0x021CE068, "cmp r0,#3", "cmp r0,#234")):
        patch("field", at, old, new)
    stub("chunk", "and r5,r1,#0x8000; and r4,r1,#3; orr r4,r4,r5,lsr #8; bx lr")
    patch("field", 0x021CDD40, "lsl r4,r1,#0x1e; lsr r5,r4,#0x1e", f"bl {stubs['chunk']}; mov r0,r0")
    stub("for_me", "eor r1,r0,r4; tst r1,#0x83; bx lr")
    patch("field", 0x021CDD4C, "cmp r0,r4,lsr #30", f"bl {stubs['for_me']}")
    stub("for_me2", "eor r1,r0,r2,lsr #4; tst r1,#3; bxne lr; eor r1,r0,r2,lsr #8; tst r1,#0x80; bx lr")
    patch("field", 0x021D228C, "lsl r1,r2,#0x1a; cmp r0,r1,lsr #30", f"bl {stubs['for_me2']}; mov r1,r1")
    stub("is_me", "and r0,r0,#15; cmp r5,r0; bx lr")
    patch("field", 0x021C43A4, "cmp r5,r0", f"bl {stubs['is_me']}")
    stub("is_me3", "add r0,r0,r0,lsr #6; and r0,r0,#7; cmp r0,r1,lsr #29; bx lr")
    for at in (0x021CC90C, 0x021D3DE4):
        patch("field", at, "cmp r0,r1,lsr #29", f"bl {stubs['is_me3']}")
    stub("three", "add r4,r4,r4,lsr #6; lsl r4,r4,#0x1d; bx lr")
    patch("field", 0x021D3D64, "lsl r4,r4,#0x1d", f"bl {stubs['three']}")
    # -1 in there means everybody, or nobody
    for at, reg in ((0x021C44E8, "r0"), (0x021CC3A4, "r1"), (0x021CD7B4, "r0"), (0x021CDB58, "r0")):
        old = word("field", at + 4)
        assert old >> 24 == 0xBA, hex(at)
        patch("field", at, asm(f"cmp {reg},#0", at) + struct.pack("<I", old),
              asm(f"cmp {reg},#0xff", at) + struct.pack("<I", old & 0x0FFFFFFF))
    patch("field", 0x021C6944, "mvn r0,#0; cmp r1,r0; ble 0x021c6990", "mov r0,#0xff; cmp r1,r0; beq 0x021c6990")
    patch("field", 0x021D1664, "cmp r0,#0; bge 0x021d168c", "cmp r0,#0xff; bne 0x021d168c")
    patch("game", 0x020159D4, "cmp r1,#0; blt 0x020159e8", "cmn r1,#1; beq 0x020159e8")
    patch("turns", 0x021DA05C, "asr r5,r1,#0x18", "lsr r5,r1,#0x18")
    patch("event", 0x02168860, "asr sb,r0,#0x18", "lsr sb,r0,#0x18")
    for at, reg in ((0x021944B8, "r3"), (0x021944CC, "r2")):
        patch("field", at, f"asr {reg},{reg},#0x18", f"lsr {reg},{reg},#0x18")
    # Which player is right in front of me
    patch("field", 0x021A4C04, "ldrsb r1,[r0]; cmp r1,#0; blt 0x021a4cbc", "ldrb r1,[r0]; cmp r1,#0xff; beq 0x021a4cbc")
    patch("field", 0x021A4C3C, "ldrsb r1,[r1]", "ldrb r1,[r1]")
    patch("field", 0x021A4CAC, "ldrsb r2,[r0]", "ldrb r2,[r0]")
    # Who a monster runs after: four bits with a sign, 233 is -7 and 234 is -6
    stub("chased", "asr r1,r1,#4; cmn r1,#6; addle r1,r1,#240; bx lr")
    patch("field", 0x021C9710, "lsl r1,r1,#0x18; asr r1,r1,#0x1c", f"bl {stubs['chased']}; mov r0,r0")
    # What a friend wrote about themselves comes in several messages. There were places for three friends at a time (+0x74c0).
    for at, by, to_reg, count in ((0x021D1648, "r5", "r4", 0x021D1694), (0x021D16C4, "r5", "r4", 0x021D1800), (0x02190680, "r4", "r6", 0x021906D0),
                                  (0x021B12AC, "r0", "r1", 0x021B12F0)):
        patch("field", at, f"add r0,{by},#0x34c0; add {to_reg},r0,#0x4000", f"mov r0,#0x2100000; add {to_reg},r0,#{WRITES & 0xFFFFF:#x}")
        patch("field", count, *(f"cmp {'r2' if at == 0x021B12AC else 'r1'},#{n}" for n in (3, FRIENDS)))
    patch("field", 0x021C3CF0, "add r0,r4,#0x34c0; mov sl,#0; add sb,r0,#0x4000", f"mov r0,#0x2100000; mov sl,#0; add sb,r0,#{WRITES & 0xFFFFF:#x}")
    patch("field", 0x021C3D38, "cmp sl,#3", f"cmp sl,#{FRIENDS}")
    # Who wants to come in while somebody else does: the game has three places of 15 bytes (+0x42f1)
    for at, reg, by, to_reg, second in ((0x02195284, "r2", "r0", "lr", 0x02195288), (0x021952FC, "r0", "r0", "r3", 0x02195300),
            (0x02195338, "r2", "r5", "r1", 0x02195340), (0x0219535C, "r0", "r5", "r5", 0x02195360), (0x021953C8, "r0", "r0", "r6", 0x021953CC),
            (0x02195444, "r0", "r7", "r2", 0x02195448), (0x021954A8, "r0", "r0", "r3", 0x021954AC)):
        patch("field", at, f"add {reg},{by},#0xf1", f"mov {reg},#0x2100000")
        patch("field", second, f"add {to_reg},{reg},#0x4200", f"add {to_reg},{reg},#{WAITS & 0xFFFFF:#x}")
    patch("field", 0x021953AC, "add r3,r0,r3; add r3,r3,#0x4000; ldrb r3,[r3,#0x2f1]",
          f"add r3,r3,#0x2100000; add r3,r3,#{WAITS & 0xFFFFF:#x}; ldrb r3,[r3]")
    patch("field", 0x021952F4, "cmp ip,#3", f"cmp ip,#{FRIENDS}")
    patch("field", 0x0219543C, "cmp r1,#2; popgt {r3,r4,r5,r6,r7,pc}", "cmp r1,#3; subhs r1,r1,#229")
    patch("field", 0x021954A0, "cmp r1,#2; popgt {r3,pc}", "cmp r1,#3; subhs r1,r1,#229")
    # Who wants to join a running battle, up to three bytes at +0x8e44
    patch("battle", 0x0215FAB8, "cmp ip,#3", f"cmp ip,#{FRIENDS}")
    patch("battle", 0x0215FAC0, "addlo r0,r0,ip", "addlo r0,ip,#0x2100000")
    patch("battle", 0x0215FAC8, "addlo r0,r0,#0x8000; strblo r1,[r0,#0xe44]", f"addlo r0,r0,#{JOINS & 0xFFFFF:#x}; strblo r1,[r0]")
    patch("battle", 0x0215FAF0, "add r0,r0,r2", "add r0,r2,#0x2100000")
    patch("battle", 0x0215FAF8, "add r0,r0,#0x8000; ldrb r0,[r0,#0xe44]", f"add r0,r0,#{JOINS & 0xFFFFF:#x}; ldrb r0,[r0]")
    patch("battle", 0x0215FB08, "add r2,r0,#0x244; add ip,r2,#0x8c00", f"mov r2,#0x2100000; add ip,r2,#{JOINS & 0xFFFFF:#x}")
    # Who's talking to somebody or opening something, eight bytes for each player
    here = f"mov {{0}},#0x2100000; add {{0}},{{0}},#{BUSY & 0xFF00:#x}; add {{0}},{{0}},#{BUSY & 0xFF:#x}"
    stub("busy", f"and r1,r1,#0xff; cmp r1,#4; blo 0x020120b4; {here.format('r0')}; sub r1,r1,#233; add r0,r0,r1,lsl #3; bx lr")
    patch("game", 0x020120B0, "cmp r1,#4", f"b {stubs['busy']}")
    stub("nobody_busy", f"""{here.format('r12')}; mov r1,#0; str r1,[r12]; str r1,[r12,#4]; str r1,[r12,#8]; str r1,[r12,#12]
        ldr r12,=0x020120ac; ldr r12,[r12]; b 0x02012098; .ltorg""")
    patch("game", 0x02012094, "ldr r12,[pc,#0x10]", f"b {stubs['nobody_busy']}")
    # Where somebody stands after a battle, told to those who are still in one
    patch("field", 0x021CEF3C, "cmp r1,#3; movls r0,#1; movhi r0,#0; cmp r0,#0; beq 0x021cefd8", "cmp r1,#4; blo 0x021cef50; sub r0,r1,#233; cmp r0,#2; bhs 0x021cefd8")
    # Call to Arms: what each player answers, four bytes at +0x7f76
    def whole(where, at, end, text):
        new = asm(text, at)
        patch(where, at, b"".join(word_of(where, a) for a in range(at, at + len(new), 4)), new)
        assert at + len(new) <= end, hex(at)

    whole("game", 0x0200FB50, 0x0200FB94, f"""add r0,r0,#0x7f00; mov r1,#0; str r1,[r0,#0x74]; strh r1,[r0,#0x78]; strb r1,[r0,#0x7a]
        ldr r0,={ANSWERS}; strh r1,[r0]; bx lr; .ltorg""")
    whole("field", 0x021CF4F8, 0x021CF51C, f"""ldrb r1,[r6,#5]; cmp r0,#4; addlo r2,r5,r0; addlo r2,r2,#0x7000; strblo r1,[r2,#0xf76]
        ldrhs r2,[pc,#4]; strbhs r1,[r2,r0]; b 0x021cf51c; .word {ANSWERS - 233}""")
    # How many gave this answer
    whole("game", 0x02092CE0, 0x02092D28, f"""push {{r4,lr}}; mov r4,r1; bl 0x0200f398; add r0,r0,#0x7f00; add r0,r0,#0x76; mov r2,#0; mov r3,#0
        cmp r3,#4; ldreq r0,[pc,#0x1c]; ldrb r1,[r0,r3]; cmp r1,r4; addeq r2,r2,#1; add r3,r3,#1; cmp r3,#6; blo 0x02092cfc
        mov r0,r2; pop {{r4,pc}}; .word {ANSWERS - 4}""")
    # Who's the first of them
    whole("game", 0x02092D28, 0x02092D70, """push {r4,lr}; mov r4,r1; bl 0x0200f398; add r3,r0,#0x7f00; add r3,r3,#0x76; mov r0,#0
        cmp r0,#4; ldreq r3,[pc,#-0x28]; ldrb r1,[r3,r0]; cmp r1,r4; beq 0x02092d64; add r0,r0,#1; cmp r0,#6; blo 0x02092d40
        mvn r0,#0; cmp r0,#4; addge r0,r0,#229; pop {r4,pc}""")
    # How many have to answer: everybody in the world without the caller's own characters. The game's own list of those has only
    # four places, so the number comes from ours
    own = old_stub("ldr r2,=0x023DBF06; ldrb r2,[r2]; bx lr; .ltorg")
    patch("game", 0x02093188, "ldrb r2,[r11,#0xf7c]", f"bl {own:#x}")
    for at, reg in ((0x02093220, "r5"), (0x02093268, "r0")):
        patch("game", at, f"cmp{'eq' if reg == 'r0' else ''} {reg},#4", f"cmp{'eq' if reg == 'r0' else ''} {reg},#6")
    # And who couldn't hear it
    answer = old_stub(f"cmp r8,#4; addlo r0,r4,#0x7f00; addlo r0,r0,#0x76; ldrhs r0,={ANSWERS - 4}; ldrb r0,[r0,r8]; bx lr; .ltorg")
    patch("game", 0x020933BC, "add r0,r4,r8; add r0,r0,#0x7000; ldrb r0,[r0,#0xf76]; cmp r0,#4; bne 0x020933e8; lsl r3,r8,#24",
          f"bl {answer:#x}; cmp r0,#4; bne 0x020933e8; cmp r8,#4; mov r3,r8; addhs r3,r3,#229")
    patch("game", 0x020933E0, "asr r3,r3,#24", "mov r0,r6")
    patch("game", 0x020933F0, "cmp r8,#4", "cmp r8,#6")
    # Whose command menu opens first in a round: the game looks through four rows, and 0x023D6AA5 says who's in the battle
    stub("first", """cmp r6,#4; blo 0x02174c70; cmp r6,#6; bhs 0x02174d00; ldr r0,=0x023D6AA5; ldrb r0,[r0]; lsr r0,r0,r6
        tst r0,#1; beq 0x02174cf4; mov r0,r6; b 0x02174c78; .ltorg""")
    patch("battle", 0x02174CFC, "blt 0x02174c70", f"b {stubs['first']}")
    # Is a friend who fights close by?
    stub("friend", """cmp sl,#4; ldrlo r0,[fp,sl,lsl #2]; bxlo lr; ldr r0,[r7,#0x3ac]; cmp r0,sl; moveq r0,#1; movne r0,#0; bx lr""")
    patch("field", 0x02197248, "ldr r0,[fp,sl,lsl #2]", f"bl {stubs['friend']}")
    # The small messages with somebody's name
    patch("game", 0x02094048, "mov r7,r3", "and r7,r3,#0xff")
    patch("game", 0x020940C4, "mov r0,#0x30; mul r1,r7,r0; add r0,r5,#0x35c; add r2,r0,#0x4000", f"mov r0,r7; blx {arm['said']}; mov r2,r0; mov r1,#0")
    # Monsters on the map
    goes("game", 0x02079720, "seen")
    goes("game", 0x0207974C, "all_seen")
    goes("game", 0x020797CC, "all_done")
    patch("game", 0x02076B44, "strb r2,[r4,#0x17e]", "strh r2,[r0,#0x7e]")
    stub("unseen", "strb r1,[r0,#0x17e]; strb r1,[r0,#0x17f]; bx lr")
    patch("game", 0x020797E4, "strb r1,[r0,#0x17e]", f"b {stubs['unseen']}")

    # The battles that are going on
    for at, name in ((0x0207D79C, "list"), (0x0207D7D0, "clear"), (0x0207D7A8, "clear_all"), (0x0207D9CC, "find"), (0x0207DA40, "in_it"),
                     (0x0207D988, "all_known"), (0x0207D804, "set"), (0x0207DD00, "begin"), (0x0207DA8C, "remove"), (0x0207DAA4, "left"),
                     (0x0207DB68, "claim"), (0x0207DBB8, "waiting")):
        goes("game", at, name)
    goes("field", 0x021C5BF8, "is_known")
    goes("field", 0x021C6034, "others_fight")
    patch("field", 0x02196A7C, "ldrsb r0,[r0,#4]; cmp r0,#0; movlt r6,#0", "ldrb r0,[r0,#4]; cmp r0,#0xff; moveq r6,#0")
    patch("field", 0x021B8498, "mov r6,r2", "and r6,r2,#0xff")
    patch("field", 0x021B84D8, "cmp r6,#0", "cmp r6,#0xff")
    patch("field", 0x021B84DC, word_of("field", 0x021B84DC), "beq 0x021b84ec")
    patch("field", 0x021B84E0, "cmp r6,#3", "cmp r6,#234")
    stub("does", f"push {{r1-r3,r12,lr}}; mov r1,r0; mov r0,r7; blx {arm['fights']}; cmp r0,#0; pop {{r1-r3,r12,pc}}")
    patch("field", 0x021B84CC, "ldrsb r0,[r7,r0]", f"bl {stubs['does']}")
    stub("owner_does", f"mov r0,r6; b {stubs['does']}")
    patch("field", 0x021B84F4, "ldrsbne r0,[r7,r6]", f"blne {stubs['owner_does']}")
    stub("who_fights", f"push {{r0,r2,r3,r12,lr}}; mov r0,r4; blx {arm['who_fights']}; mov r1,r0; pop {{r0,r2,r3,r12,pc}}")
    patch("field", 0x021C61BC, "add r1,r4,#4", f"bl {stubs['who_fights']}")
    stub("marks", f"push {{r3,lr}}; mov r0,r4; blx {arm['marks']}; pop {{r3,pc}}")
    for at, entry in ((0x021C615C, "add r0,sp,#8"), (0x021C6244, "add r0,r4,#4")):
        patch("field", at, entry, f"bl {stubs['marks']}")
    patch("field", 0x021CBD5C, "add r0,sp,#0x10; mov r1,#4; bl 0x0200f374", f"ldrb r0,[sl,#0xc]; blx {arm['they_fight']}; b 0x021cbd98")
    stub("fighting", f"ldr r1,={to['fighting']}; bx lr; .ltorg")
    patch("field", 0x021CBDA0, "add r1,sp,#0x10", f"bl {stubs['fighting']}")
    stub("tell_who", "ldrh r3,[r4,#12]; strh r3,[sp,#0x10]; b 0x0205e340")
    patch("field", 0x021C6108, "bl 0x0205e340", f"bl {stubs['tell_who']}")

    stub("tell_fights", f"mov r0,sb; ldrb r1,[r4,#0xc]; mov r2,#0; blx {arm['tell_fights']}; b 0x021b0148")
    patch("field", 0x021B0104, "b 0x021b0140", f"b {stubs['tell_fights']}")
    stub("hear_fights", f"bl 0x0202ae28; bl 0x0202c1b4; mov r1,r0; mov r0,r7; mov r2,#1; blx {arm['tell_fights']}; b 0x021b0e38")
    patch("field", 0x021B0E00, "b 0x021b0e30", f"b {stubs['hear_fights']}")
    stub("looked", f"push {{r12,lr}}; mov r0,#0; blx {arm['looks']}; mov r8,#0; pop {{r12,pc}}")
    patch("field", 0x021B0C60, "mov r8,#0", f"bl {stubs['looked']}")
    stub("look", f"push {{r12,lr}}; mov r0,#1; blx {arm['looks']}; mov r0,r5; pop {{r12,pc}}")
    patch("field", 0x021B0D4C, "mov r0,r5", f"bl {stubs['look']}")
    patch("field", 0x02192974, "ldrb r0,[r6,#0xc2]; lsl r0,r0,#0x1c; lsr r1,r0,#0x1c; mov r0,#1",
          f"mov r2,#1; mov r0,r6; mov r1,r4; b {stub('near', f'blx {arm['near']}; b 0x021929e8'):#x}")
    patch("field", 0x021929C0, "ldrb r1,[r6,#0xc2]; mov r0,#1; mvn r0,r0,lsl r4; bic r2,r1,#0xf",
          f"mov r2,#0; mov r0,r6; mov r1,r4; b {stubs['near']:#x}")
    # Everybody's commands are in
    goes("battle", 0x02162C90, "done")
    for where, at, reg, fight, player in (("turns", 0x021DA0B0, "r0", "sl", "r5"), ("turns", 0x021DA158, "r0", "sl", "sb"),
            ("turns", 0x021DA2D8, "r1", "sl", "r5"), ("turns", 0x021DA384, "r1", "sl", "r5"), ("turns", 0x021DA470, "r2", "sl", "r5"),
            ("field", 0x021CA254, "r0", "sb", "sl")):
        stub(f"ready{at:x}", f"""push {{r12}}; mrs r12,cpsr; cmp {player},#4; ldrhs {reg},={(to['ready'] - 0x54F4 - 233 * 4) & 0xFFFFFFFF}
            movlo {reg},{fight}; add {reg},{reg},{player},lsl #2; msr cpsr_f,r12; pop {{r12}}; bx lr; .ltorg""")
        patch(where, at, f"add {reg},{fight},{player},lsl #2", f"bl {stubs[f'ready{at:x}']}")
    # The game clears them when a battle and a round begin. Without that everybody waited for a fifth or sixth who was asleep.
    stub("nobody_ready", f"push {{lr}}; bl 0x02001aac; ldr r0,={to['ready']}; mov r1,#0; str r1,[r0]; str r1,[r0,#4]; pop {{pc}}; .ltorg")
    for where, at in (("battle", 0x021601AC), ("turns", 0x021DABD8), ("turns", 0x021DBF5C)):
        patch(where, at, "bl 0x02001aac", f"bl {stubs['nobody_ready']}")

    # Somebody else changes the first vocation. The scene has places for four of them, 5 and 6 wrote somewhere behind.
    patch("game", 0x020E3BA0, """mov r6,r0; add r0,r6,#4; mov r5,r1; add r1,r0,#0x3c00; mov r0,#0x28; mla r4,r5,r0,r1
        add r0,r6,#0x3000; ldr r0,[r0,#0x704]; mov r1,r4; mov r8,r2; mov r7,r3""", f"""mov r6,r0; mov r5,r1; mov r8,r2; mov r7,r3
        mov r2,#40; blx {arm['event']}; mov r4,r0; add r0,r6,#0x3000; ldr r0,[r0,#0x704]; mov r1,r4; mov r0,r0""")
    # The same when somebody has joined: the host sends them the story, with places for the friends 1 to 3
    patch("game", 0x020DBC78, "add r0,r6,#0x3c8; add r2,r0,#0x3800; sub r1,r5,#1; mov r0,#0x14; mla r4,r1,r0,r2",
          f"mov r2,#20; blx {arm['event']}; mov r4,r0; mov r0,r0; mov r0,r0")

    # The spells of a level-up are sent to the others. In Reimagined a new ability can be the last on that list, and it isn't a
    # spell. They know it from the level, so it stays here. And whoever gets a list only takes what has a place among the spells,
    # the natural attributes are behind them.
    spells = old_stub(f"ldrb r2,[r2,#0x6c]; subs r12,r2,#1; ldrbhs r12,[r1,r12]; cmphs r12,#{GAINED}; subhs r2,r2,#1; bx lr")
    patch("end", 0x021F2608, "ldrb r2,[r2,#0x6c]", f"bl {spells:#x}")
    patch("field", 0x021CCFA8, "add r0,r4,r6; ldrb r1,[r0,#1]; mov r0,r5; bl 0x02083b70; add r6,r6,#1",
          "add r6,r6,#1; ldrb r1,[r4,r6]; cmp r1,#96; movlo r0,r5; bllo 0x02083b70")

    # The cards that rise in the name bar
    for at in (0x02021F30, 0x02023504):
        patch("game", at, "bl 0x02026f44", f"blx {arm['cards']}")
    for name, was, places in (("card_up", 0x02027298, (0x021A5690,)), ("card_down", 0x02027314, (0x021A58E8, 0x021C8CF0)),
                              ("card_why", 0x0202739C, (0x021A56A4, 0x021A58DC, 0x021C8CE4))):
        for at in places:
            patch("field", at, f"bl {was:#x}", f"blx {arm[name]}")
    loop("field", 0x021C8CFC, "r6")
    card = f"push {{r3,r12,lr}}; ldrb r0,[r6,r5]; blx {arm['card_of']}; cmp r0,#0; pop {{r3,r12,lr}}"
    old = word("raised", 0x027A9490)
    assert old >> 24 == 0xEA
    risen = 0x027A9498 + (((old & 0xFFFFFF) ^ 0x800000) - 0x800000) * 4
    patch("raised", 0x027A9490, struct.pack("<I", old), f"b {old_stub(f'{card}; bne 0x027a94cc; b {risen:#x}'):#x}")
    for where, at, height in (("menu", 0x0216E450, 0x0216E48C), ("talk", 0x02180D90, 0x02180DCC)):
        patch(where, at, "mov r0,#3", f"b {old_stub(f'{card}; bne {height:#x}; mov r0,#3; b {at + 4:#x}'):#x}")
    # walk6.bin moves when it loads, so there's no plain jump out of it and back
    small = old_stub(f"""{card}; addne pc,r12,#0x34; mov r0,#3; last: ldrb r2,[r6,r0]; cmp r2,#4; subhs r0,r0,#1; bhs last
        add pc,r12,#0xc""")
    patch("walk", 0x023B0150, "mov r0,#3; ldrb r2,[r6,r0]; cmp r2,#4", f"mov r12,pc; ldr pc,[pc,#-4]; .word {small:#x}")
    # Is any card up at all? (r3 is where a card is when it's down)
    patch("raised", 0x027A9688, "pop {r0,r3,r4,lr}", f"""b {old_stub(f"""ldr r0,={to['card'] + 16:#x}; ldr r4,[r0]; ldr r0,[r0,#20]; cmp r4,r3
        cmphs r0,r3; blo 0x027a96a0; pop {{r0,r3,r4,lr}}; b 0x027a968c; .ltorg"""):#x}""")

    assert len(code) <= END - CODE, len(code)
    rom.setFileByName("water/qmark.bin", bytes(raised))
    rom.setFileByName("water/walk6.bin", bytes(walk))
    for data, number in ((field, 17), *((others[name], number) for name, number in OTHERS)):
        ovs[number].data = bytes(data)
        rom.files[ovs[number].fileID] = ovs[number].save(compress=ovs[number].compressed)
    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(ovs)
    expand(arm9, CODE, code, 0)
    rom.arm9 = bytes(arm9)
    rom.saveToFile(str(source))
    return len(code), END - CODE
