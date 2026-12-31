"""Build 159: two weapons or two shields, see native/two_weapons156.c. This puts that code in the rest of
the two places that rebalance.py uses, in the extra memory, and behind the Equip and Attributes screens'
own code, and connects it to the game."""
import os
import struct
import subprocess

import left_hand
from modifiers import LOADER, _section
from rebalance import CODE_END, STEPS_END, expand

MODELS, HEAP_END = 0x026FA000, 0x02700000    # The last 25 KB of the extra memory, together with SOME
MORE = 0x026FE010                           # The rest of the code, behind the six models
SCREEN, STATUS = 5, 4                       # The overlays of the Equip and Attributes screens
SOME, SOME_END = 0x026F9C00, MODELS         # A part of the code
BLOCKS = 0x026EBC00                         # The game's part ends here. Up to SOME, each other part has 4 KB
NO_SHIELD = 0x5200                          # All weapons have a lower number than this, all shields a higher one
# The kinds of weapon for the first two icons of those screens, all hand-drawn. The number is how light a pixel is,
# in the three greys of the game's own sword, which isn't here because the game already has it.
TABS = (
    # spear       knife       wand        whip
    "....3.....  ........3.  ...1331...  ...3333...",
    "...332....  .......332  ..133332..  ..32..33..",
    "..33322...  ......3332  ..333332..  .32....32.",
    "..33322...  .....3332.  ..333322..  .32.33.32.",
    "..33322...  ....3332..  ..133221..  .32..3332.",
    "...332....  ....332...  ...1221...  ..32......",
    "..11311...  .13.32....  ...1331...  ..332.....",
    "....3.....  ..133.....  ....32....  ...332....",
    "....3.....  ...331....  ....32....  ....332...",
    "....3.....  ..32.31...  ....32....  .....332..",
    "....3.....  .32.......  ....32....  ......332.",
    "....2.....  .1........  ....21....  .......11.",
    # staff       claws       fan         axe
    "........31  ...3..3..3  ....33....  .33...32..",
    ".......332  ..33.33.33  .33.33.33.  .333..32..",
    "......332.  ..32.32.32  .33.33.33.  3333333322",
    "......32..  .33.33.33.  3.333333.3  3333333322",
    ".....332..  .32.32.32.  33.3333.33  3333333322",
    "....332...  33.33.33..  333.33.333  3333..32..",
    "...332....  32.32.32..  .33333333.  .333..32..",
    "..332.....  33.33.33..  ..332233..  .33...32..",
    "..32......  333333332.  ...1331...  ......32..",
    ".332......  .33333332.  ....33....  ......32..",
    "332.......  ..1111111.  ....32....  ......32..",
    "12........  ..3333332.  ....11....  ......21..",
    # hammer      boomerang   bow
    ".33333332.  .......33.  .333......",
    "3333333332  .....33332  .12333....",
    "3333333332  ...333332.  .1..333...",
    "3333333332  ..33332...  .1...332..",
    "3333333322  .33332....  .1....33..",
    ".22222221.  .3332.....  .1....332.",
    "...1331...  .3332.....  .1....332.",
    "....32....  .33332....  .1....33..",
    "....32....  ..33332...  .1...332..",
    "....32....  ...333332.  .1..333...",
    "....32....  .....33332  .12333....",
    "....21....  .......32.  .333......",
)


def _art():
    """The pictures as 12 rows each, two bits for each pixel."""
    rows = [line.split() for line in TABS]
    pictures = [[row[column] for row in rows[start:start + 12]]
                for start in range(0, len(rows), 12) for column in range(len(rows[start]))]
    assert len(pictures) == 11 and all(len(line) == 10 for picture in pictures for line in picture)
    return b"".join(struct.pack("<I", sum(int(dot) << 2 * x for x, dot in enumerate(line.replace(".", "0"))))
                    for picture in pictures for line in picture)


def _build(zig, work, source, names, start, at, screen, status, extra):
    folder = work / "b156"
    folder.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env.setdefault("ZIG_GLOBAL_CACHE_DIR", str(work / "zig-global"))
    env.setdefault("ZIG_LOCAL_CACHE_DIR", str(work / "zig-local"))

    def run(*args):
        return subprocess.run([str(zig), *map(str, args)], check=True, env=env)

    run("cc", "-target", "thumb-freestanding-eabi", "-mcpu=arm946e_s", "-mthumb", "-Oz", "-fno-builtin",
        "-ffreestanding", "-fno-stack-protector", "-fno-unwind-tables", "-fno-asynchronous-unwind-tables",
        "-fno-jump-tables", "-Wall", "-Wextra", "-Werror", "-c", source, "-o", folder / "two.o")
    values = "".join(f"{name} = {value:#x};\n" for name, value in names.items())
    api = "twice second model tidy grid equip mixed tabs names strength compared worn order hand back both reach shorter choose part clock cutter lap counter alone lent".split()
    (folder / "two.ld").write_text(f"""{values}SECTIONS {{
  . = {screen:#x}; .screen : {{ {' '.join(f'LONG({name})' for name in api)} *(.screen .screen.data) *(.text .text.*) *(.rodata .rodata.*) . = ALIGN(4); }}
  . = {status:#x}; .status : {{ *(.status .status.*) . = ALIGN(4); }}
  . = {SOME:#x}; .some : {{ *(.some) . = ALIGN(4); }}
  . = {extra:#x}; .far : {{ *(.far .far.data) . = ALIGN(4); }}
  . = {at:#x}; .other : {{ *(.other) *(.other.data) . = ALIGN(4); }}
  . = {start:#x}; .resident : {{ *(.resident .resident.data) . = ALIGN(4); }}
  /DISCARD/ : {{ *(.ARM.*) *(.comment) *(.note*) *(.eh_frame*) }}
}}
""", encoding="utf-8")
    run("ld.lld", "-T", folder / "two.ld", folder / "two.o", "-o", folder / "two.elf")
    parts = []
    for name in ("resident", "other", "some", "screen", "status", "far"):
        run("objcopy", "-O", "binary", f"--only-section=.{name}", folder / "two.elf", folder / f"{name}.bin")
        parts.append((folder / f"{name}.bin").read_bytes())
    return *parts, dict(zip(api, struct.unpack_from(f"<{len(api)}I", parts[3])))


def apply(source, zig, work, mod, rebalanced, other, start, at):
    """`other` has the addresses of rebalance.py's functions. Its code ends at `start` and its small steps at `at`."""
    asm, rom = mod.asm, mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    arm9, ovs = bytearray(rom.arm9), rom.loadArm9Overlays()
    fight, screen, action = (bytearray(ovs[number].data) for number in (0, SCREEN, 24))
    field, person, show = (bytearray(ovs[number].data) for number in (17, 23, 25))
    resident, main = LOADER - _section(arm9, LOADER), 0x02000000
    status = bytearray(ovs[STATUS].data)
    screen += bytes(-len(screen) % 4)
    status += bytes(-len(status) % 4)
    names = {"rebalanced": rebalanced, "models": MODELS, "cut_files": MORE, "art": ovs[SCREEN].ramAddress + len(screen),
             "status_art": ovs[STATUS].ramAddress + len(status), **{name: other[name] | 1 for name in ("refresh", "damage", "bonus")}}
    screen += _art()
    status += _art()
    # The movement of someone's attack is loaded each time. With two weapons, the one for two cuts is one of ours, and those
    # are behind the game's own in the same file.
    data, cuts, spot, sign = left_hand.files(rom, mod.ndspy)
    rom.setFileByName(left_hand.FILE, data)
    trails, trail_spot, trail_sign = left_hand.trails(rom)
    code, small, some, more, last, far, to = _build(
        zig, work, mod.NATIVE / "two_weapons156.c", names, start, at,
        ovs[SCREEN].ramAddress + len(screen), ovs[STATUS].ramAddress + len(status), MORE + 4 * 2 * len(cuts))
    rest = b"".join(struct.pack("<2I", *cut) for cut in cuts) + far
    to = {name: address & ~1 for name, address in to.items()}
    screen += more
    status += last

    steps = {}
    kind = f"cmp r2,#1; bxhi lr; cmp r1,#{NO_SHIELD}; movlt r2,#0; movge r2,#1; bx lr"
    for name, text in {
        # Bag: weapons always go to the weapons' list and shields to theirs, also when they come from the other place
        "add": "mov r2,r4; " + kind.replace("bx lr", "mov r4,r2; bx lr"),
        "remove": "mov r2,r6; " + kind.replace("bx lr", "mov r6,r2; bx lr"),
        "count": "mvn r3,#0; " + kind,
        "find": "push {r3,lr}; bl COUNT; mvn r12,#0; pop {r3,pc}",
        # Attack without the second weapon's
        "attack": "ldr r2,[r2,#8]; cmp r1,#9; ldrbeq r12,[r3,#8]; tsteq r12,#15; biceq r2,r2,#0xff; biceq r2,r2,#0x300; cmp lr,#0; bx lr",
        "preview": "ldr r1,[r1,#8]; cmp r0,#9; ldrbeq r12,[r2,#8]; tsteq r12,#15; biceq r1,r1,#0xff; biceq r1,r1,#0x300; cmp lr,#0; bx lr",
        "second": f"push {{r7,lr}}; blx {to['second']}; pop {{r7,pc}}",
        "order": f"push {{r3,lr}}; mov r1,r11; mov r2,r6; ldrsh r3,[sp,#0xda]; blx {to['order']}; bl 0x02074958; pop {{r3,pc}}",
        # Before each hit, and after the last one
        "hand": f"push {{r3,lr}}; mov r0,r7; mov r1,r11; mov r2,r4; mov r3,r8; blx {to['hand']}; pop {{r3,lr}}; ldr r0,[sp,#0x84]; bx lr",
        "back": f"push {{r3,lr}}; blx {to['back']}; pop {{r3,lr}}; cmp r8,#3; bx lr",
        "guard": f"add r0,r6,#0x200; ldrsh r0,[r0,#0xac]; cmp r0,#{NO_SHIELD}; lsl r0,r5,#1; movlt r0,r5; bx lr",
        "model": f"cmp r9,#9; bne 0x02032698; ldr r1,[sp,#0x14]; push {{r3,lr}}; blx {to['model']}; pop {{r3,pc}}",
    }.items():
        steps[name] = at + len(small)
        small += asm(text.replace("COUNT", str(steps.get("count"))), steps[name])

    own = {}
    for name, text in {
        "grid": f"push {{r0,lr}}; blx {to['grid']}; cmp r0,#0; pop {{r0,lr}}; bxne lr; b OLD",
        "place": "add r0,r9,#0x3d00; ldrb r0,[r0,#0xbc]; cmp r0,#1; addls r7,r0,#7; mov r0,r5; bx lr",
        "equip": f"push {{r3,lr}}; mov r3,r9; blx {to['equip']}; pop {{r3,pc}}",
        "off": "cmp r7,#8; moveq r1,#1; cmp r7,#7; moveq r1,#0; b 0x02083748",
        "back": f"ldr r12,[pc,#28]; ldrb r12,[r12]; cmp r12,#0; beq 0x0207cb48; mov r1,r3; mov r2,#1; mov r3,#1; b 0x0207c388; nop; .word {to['mixed']}",
        "tabs": f"push {{r0,lr}}; blx {to['tabs']}; pop {{r0,lr}}; b 0x02155d6c",
        # Someone else on one of those tabs: they may have another kind of weapon, or no use for a second shield
        "switch": "push {r4,lr}; mov r4,r0; bl 0x02155544; add r0,r4,#0x3d00; ldrb r1,[r0,#0xbc]; cmp r1,#1; pophi {r4,pc}; "
                  "mov r1,#0; strb r1,[r0,#0xaa]; ldr r1,[r0,#0xcc]; orr r1,r1,#0x340; str r1,[r0,#0xcc]; mov r0,r4; bl 0x021555c0; pop {r4,pc}",
    }.items():
        own[name] = ovs[SCREEN].ramAddress + len(screen)
        if name == "grid":
            place = 0x021555C0 - ovs[SCREEN].ramAddress
            word = struct.unpack_from("<I", screen, place)[0]
            assert word >> 24 == 0xEA
            text = text.replace("OLD", str(0x021555C0 + 8 + ((word & 0xFFFFFF ^ 0x800000) - 0x800000) * 4))
        screen += asm(text, own[name])

    for name, text in {
        "compare": f"push {{r0-r3,r12,lr}}; lsr r0,r0,#0x1c; blx {to['compared']}; str r0,[sp]; pop {{r0-r3,r12,pc}}",
        "strength": f"push {{r3,lr}}; mov r1,r8; mov r2,r4; blx {to['strength']}; pop {{r3,pc}}",
    }.items():
        steps[name] = SOME + len(some)
        some += asm(text, steps[name])
    # The person on the Equip and Attributes screens: the largest swords need a weapon's memory in the shield's
    # place too. Those two have room for it, the screen for a new character does not (Attributes returns to 0x021FC600).
    hook = struct.unpack("<I", asm(f"b {own['grid']}", 0x021555C0))[0]
    steps["room"] = at + len(small)
    small += asm("ldr r10,[r8,r9,lsl #2]; cmp r9,#9; bxne lr; ldrh r0,[sp,#0x1c]; cmp r0,#0xc600; ldreq r10,[r8,#0x20]; bxeq lr; "
                 f"ldr r0,[pc,#16]; ldr r0,[r0]; ldr r1,[pc,#12]; cmp r0,r1; ldreq r10,[r8,#0x20]; bx lr; .word 0x021555C0; .word {hook:#x}",
                 steps["room"])
    # The file with its white trails comes just before it. Where that is gets remembered, and with two weapons it's changed.
    seen, sign, trail_sign = MORE + len(rest), int.from_bytes(sign, "little"), int.from_bytes(trail_sign, "little")
    rest += bytes(4) + b"".join(new for _, new in trails)
    copy = "; ".join(f"add r0,r3,#{place}" + "; ldm r12!,{r1,r2,r4}; stm r0!,{r1,r2,r4}" * (len(new) // 12) for place, new in trails)
    length = copy.count(";") + 1
    for name, text in {
        "trails": f"ldr r12,[r3,#{trail_spot}]; push {{r4}}; ldr r4,[pc,#16]; cmp r12,r4; ldreq r12,[pc,#12]; streq r3,[r12]; "
                  f"pop {{r4}}; b 0x02057DF0; .word {trail_sign}; .word {seen}",
        "follow": f"push {{r4,lr}}; ldr r12,[pc,#{4 * (9 + length)}]; ldr r3,[r12],#4; cmp r3,#0; popeq {{r4,pc}}; "
                  f"ldr r0,[r3,#{trail_spot}]; ldr r1,[pc,#{4 * (5 + length)}]; cmp r0,r1; popne {{r4,pc}}; mov r0,#0; str r0,[r12,#-4]; "
                  f"{copy}; pop {{r4,pc}}; .word {seen}; .word {trail_sign}",
        "cuts": f"push {{r0-r3,r12,lr}}; ldr r2,[r1,#4]; ldr r2,[r2,#{spot}]; ldr r3,[pc,#24]; cmp r2,r3; movne r1,#0; blx {to['choose']}; "
                f"cmp r0,#0; blne FOLLOW; pop {{r0-r3,r12,lr}}; b 0x02036814; .word {sign}",
        # How far someone's movement is, for the moment of the first hit, and each step of the effects' movements
        "part": f"push {{r1,lr}}; mov r0,r5; blx {to['part']}; pop {{r1,pc}}",
        "lap": f"str r4,[r10,#0x1c]; ldr r0,[pc,#24]; ldr r0,[r0]; cmp r0,r10; bxne lr; push {{r3,lr}}; mov r0,r10; blx {to['lap']}; pop {{r3,pc}}; .word {to['cutter']}",
        "clock": f"str r7,[r10,#0x1c]; ldr r0,[pc,#24]; ldr r0,[r0]; cmp r0,#0; bxeq lr; push {{r3,lr}}; mov r0,r10; blx {to['clock']}; pop {{r3,pc}}; .word {to['cutter']}",
    }.items():
        steps[name] = MORE + len(rest)
        rest += asm(text.replace("FOLLOW", str(steps.get("follow"))), steps[name])
    for name, text in {
        "reach": f"push {{r3,lr}}; mov r1,r6; mov r2,r4; blx {to['reach']}; pop {{r3,pc}}",
        "shorter": f"push {{r3,lr}}; mov r0,r6; mov r1,r5; blx {to['shorter']}; pop {{r3,pc}}",
        "counter": f"push {{r3,lr}}; mov r1,r5; blx {to['counter']}; pop {{r3,pc}}",
        # Whether this hit rolls for itself, and between how many hits the chance is split
        "alone": f"push {{r3,lr}}; mov r0,r4; blx {to['alone']}; pop {{r3,lr}}; cmp r0,#0; ldreq r0,[sp,#0x68]; bx lr",
        "share": f"push {{r0-r2,lr}}; mov r0,r4; blx {to['alone']}; cmp r0,#0; mov r3,r11; movne r3,r0; pop {{r0-r2,pc}}",
        # The kind of weapon that hits. It returns with "greater than", like it was called.
        "which": f"ldr r0,[pc,#20]; ldr r0,[r0]; cmp r0,r5; ldreq r0,[r5,#0x2bc]; ldrne r0,[r5,#0x29c]; cmp sp,#0; bx lr; .word {to['lent']}",
    }.items():
        steps[name] = MORE + len(rest)
        rest += asm(text, steps[name])
    room = [start + len(code) - CODE_END, at + len(small) - STEPS_END, SOME + len(some) - SOME_END,
            MORE + len(rest) - HEAP_END]
    assert max(room) <= 0, room
    arm9[start - resident:start - resident + len(code)] = code
    arm9[at - resident:at - resident + len(small)] = small

    where = {"main": (arm9, main), "resident": (arm9, resident), "fight": (fight, ovs[0].ramAddress),
             "screen": (screen, ovs[SCREEN].ramAddress), "status": (status, ovs[STATUS].ramAddress),
             "action": (action, ovs[24].ramAddress), "show": (show, ovs[25].ramAddress),
             "field": (field, ovs[17].ramAddress), "person": (person, ovs[23].ramAddress),
             "extra": (arm9, 0x023D6000 - _section(arm9, 0x023D6000))}

    def patch(part, place, old, new):
        old, new = (text if isinstance(text, bytes) else asm(text, place) for text in (old, new))
        assert len(old) == len(new), hex(place)
        mod._patch_buf142(*where[part], place, old, new, f"{part} two weapons")

    patch("main", 0x020850E0, "add r1,r0,#0x200; ldrsh r1,[r1,#0xac]", asm("ldr pc,[pc,#-4]", 0) + struct.pack("<I", to["twice"] | 1))
    patch("main", 0x020DD728, "push {r3-r5,lr}; mov r5,r0", asm("ldr pc,[pc,#-4]", 0) + struct.pack("<I", to["worn"] | 1))
    patch("main", 0x0207C3A8, "mov r2,r4", f"bl {steps['add']}")
    patch("main", 0x0207C4B0, "mov r2,r6", f"bl {steps['remove']}")
    patch("main", 0x0207C7C0, "mvn r3,#0", f"bl {steps['count']}")
    patch("main", 0x0207CAC4, "mvn r12,#0", f"bl {steps['find']}")
    patch("main", 0x02084528, "ldrne r2,[r2,#8]", f"blne {steps['attack']}")
    patch("main", 0x0208491C, "ldrne r1,[r1,#8]", f"blne {steps['preview']}")
    patch("main", 0x02084058, "lsr r0,r0,#0x1c", f"bl {steps['compare']}")
    patch("action", 0x021E80AC, "ldrh r0,[r0,#8]", f"bl {steps['strength']}")
    # A Falcon blade in each hand makes four hits
    patch("action", 0x021E8EA8, "movne r0,#1; strbne r0,[r8,#0x7a]; lslne r9,r9,#1", "mulne r9,r0,r9; movne r0,#1; strbne r0,[r8,#0x7a]")
    # Which targets the second weapon hits
    patch("action", 0x021E8EA0, "bl 0x020850e0", f"bl {steps['reach']}")
    patch("action", 0x021E8F90, "mov r0,r6", f"bl {steps['shorter']}")
    patch("action", 0x021EBE88, "ldr r0,[sp,#0x84]", f"bl {steps['hand']}")
    patch("action", 0x021ED110, "cmp r8,#3", f"bl {steps['back']}")
    patch("action", 0x021EC6EC, "bl 0x02074958", f"bl {steps['order']}")
    # Who can't be countered
    patch("action", 0x021EA558, "ldr r0,[r0]", f"bl {steps['counter']}")
    # Critical hits: each hand has its own roll and its own weapon's skill
    patch("action", 0x021EC310, "ldr r0,[sp,#0x68]", f"bl {steps['alone']}")
    patch("action", 0x021EC328, "mov r3,r11", f"bl {steps['share']}")
    patch("main", 0x02085B20, "ldrgt r0,[r5,#0x29c]", f"blgt {steps['which']}")
    patch("show", 0x021E2934, "bl 0x02057DF0", f"bl {steps['trails']}")
    patch("show", 0x021E2734, "bl 0x02036814", f"bl {steps['cuts']}")
    patch("show", 0x021E4914, "ldr r0,[r5,#0x24]", f"bl {steps['part']}")
    patch("main", 0x02035428, "str r4,[r10,#0x1c]", f"bl {steps['lap']}")
    patch("main", 0x02035060, "str r7,[r10,#0x1c]", f"bl {steps['clock']}")
    patch("resident", 0x027C6C84, f"blx {other['refresh']}", f"blx {to['tidy']}")
    patch("resident", 0x027C8264, f"blx {other['damage']}", f"bl {steps['second']}")
    patch("field", 0x021B3B88, "bl 0x02032698", f"bl {steps['model']}")
    patch("person", 0x021E4F88, "ldr r10,[r8,r9,lsl #2]", f"bl {steps['room']}")
    patch("extra", 0x023DFDFC, struct.pack("<I", HEAP_END - 0x02401000), struct.pack("<I", BLOCKS - 0x02401000))
    # How someone stands in battle, from a table with a line of 28 bytes for each kind of weapon. A shield in the
    # weapon's place would be the line after the last one, so it gets the first, the same as no weapon.
    patch("field", 0x02191848, "ldr r2,[r4,#0x29c]; mov r1,#0x1c; lsl r2,r2,#0x17; lsr r2,r2,#0x1b; mla r7,r2,r1,r0",
          "ldrb r2,[r4,#0x29c]; cmp r2,#0xc0; movhs r2,#0; rsb r2,r2,r2,lsl #3; add r7,r0,r2,lsr #2")
    # A Transmog look for the shield needs a real shield too, or it would replace the second weapon's
    patch("resident", 0x027B7C5C, "cmp r6,#1", f"cmp r6,#{NO_SHIELD}")      # On the map and in battle
    patch("resident", 0x027B4B38, "cmp r12,#1", f"cmp r12,#{NO_SHIELD}")    # In the menus
    # Blocking needs a real shield
    patch("main", 0x02085BA8, "cmp r0,#0", f"cmp r0,#{NO_SHIELD}")
    patch("main", 0x02085C10, "mov r0,r5", f"bl {steps['guard']}")    # The shield skills count for both shields
    patch("fight", 0x021561A4, "cmp r1,#0", f"cmp r1,#{NO_SHIELD}")
    patch("fight", 0x02156F54, "cmp r0,#0", f"cmp r0,#{NO_SHIELD}")
    patch("action", 0x021EC5F8, "cmp r0,#0", f"cmp r0,#{NO_SHIELD}")

    patch("screen", 0x021555C0, bytes(screen[0x021555C0 - ovs[SCREEN].ramAddress:][:4]), f"b {own['grid']}")
    patch("screen", 0x021551CC, "bl 0x02155d6c", f"bl {own['tabs']}")
    patch("screen", 0x021551DC, "bl 0x02155544", f"bl {own['switch']}")
    patch("screen", 0x02157FFC, "mov r0,r5", f"bl {own['place']}")
    patch("screen", 0x021580BC, "bl 0x0208359c", f"bl {own['equip']}")
    patch("screen", 0x02157CA4, "bl 0x02083748", f"bl {own['off']}")
    patch("screen", 0x021582A8, "bl 0x0207cb48", f"bl {own['back']}")

    for place in (0x0215FA50, 0x021601C8):
        patch("status", place, "bl 0x0215ef14", f"blx {to['names']}")

    ovs[SCREEN].ramSize, ovs[STATUS].ramSize = len(screen), len(status)
    for number, data in ((0, fight), (STATUS, status), (SCREEN, screen), (17, field), (23, person), (24, action), (25, show)):
        ovs[number].data = bytes(data)
        rom.files[ovs[number].fileID] = ovs[number].save(compress=ovs[number].compressed)
    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(ovs)
    expand(arm9, MORE, rest, 0)
    expand(arm9, SOME, some, 0)
    rom.arm9 = bytes(arm9)
    rom.saveToFile(str(source))
    return room, len(more), to
