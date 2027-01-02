"""Build 170: the burst behind a damage number glows when an enemy takes 150% or more because of what it is, in all four
difficulties.

The base game works that out for every hit but never shows it. native/damage_colours.c asks for the same numbers again and
marks the hit's result, and the mark goes along to the number on the screen as the highest bit of its amount, which is never
more than 32767. The number and the pictures stay the same, only the burst behind it gets a second palette, 32 bytes of
the 3D palette memory. If there's no room for it, it looks like any other hit.

Critical hits keep what they have. With friends connected every console works out the round itself, so all show the same."""
import os
import struct
import subprocess

from modifiers import LOADER, _section
from rebalance import expand

CODE, END = 0x026F9000, 0x026F9600          # Free, between off_hand.py's part and two_weapons.py's
AFTER = 0x027C8294                          # Resident code: a hit has worked, r0-r2 who, whom and the action
NUMBER = 0x021DA790                         # Overlay 25: the number of a hit, r5 its result
LOADED = 0x02166D98                         # Overlay 0: loads the pictures for the numbers
AMOUNT, BURST = 0x0203A12C, 0x0203A438      # Where the amount is read, and the burst drawn
NEW, LOAD, DRAW = 0x0203A49C, 0x02039F14, 0x02047564

# The colours of the burst behind the number: the tips, halfway, the middle
STOPS = (222, 74, 8), (255, 172, 49), (255, 238, 139)


def palette(burst):
    """The game's 15 colours for the burst, from dark to light between the STOPS. Colour 0 is see-through."""
    light = [3 * (colour & 31) + 6 * (colour >> 5 & 31) + (colour >> 10 & 31) for colour in burst[1:]]
    colours = [0]
    for value in light:
        share = (value - min(light)) / (max(light) - min(light)) * 2
        low, high = STOPS[share > 1:][:2]
        share -= share > 1
        colours.append(sum(round((a + (b - a) * share) * 31 / 255) << 5 * i for i, (a, b) in enumerate(zip(low, high))))
    return colours


def _build(zig, work, colours):
    folder = work / "damage_colours"
    folder.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env.setdefault("ZIG_GLOBAL_CACHE_DIR", str(work / "zig-global"))
    env.setdefault("ZIG_LOCAL_CACHE_DIR", str(work / "zig-local"))

    def run(*args):
        subprocess.run([str(zig), *map(str, args)], check=True, env=env)

    source = os.path.join(os.path.dirname(os.path.abspath(__file__)), "native", "damage_colours.c")
    (folder / "table.c").write_text("extern const unsigned short colours[16];\nconst unsigned short colours[16]={%s};\n"
                                    "extern void mark(void),load(void);extern unsigned palette;\n"
                                    "__attribute__((used,section(\".start\"))) void *const api[]={mark,load,&palette};\n"
                                    % ",".join(map(str, colours)), encoding="utf-8")
    for name, path in (("code", source), ("table", folder / "table.c")):
        run("cc", "-target", "thumb-freestanding-eabi", "-mcpu=arm946e_s", "-mthumb", "-Oz", "-fno-builtin",
            "-ffreestanding", "-fno-stack-protector", "-fno-unwind-tables", "-fno-asynchronous-unwind-tables",
            "-fno-jump-tables", "-Wall", "-Wextra", "-Werror", "-c", path, "-o", folder / f"{name}.o")
    (folder / "code.ld").write_text(f"""SECTIONS {{
  . = {CODE:#x}; .text : {{ KEEP(*(.start)) *(.text .text.*) *(.rodata .rodata.*) *(.data .data.*) . = ALIGN(4); }}
  /DISCARD/ : {{ *(.ARM.*) *(.comment) *(.note*) *(.eh_frame*) }}
}}
""", encoding="utf-8")
    run("ld.lld", "-T", folder / "code.ld", folder / "table.o", folder / "code.o", "-o", folder / "code.elf")
    run("objcopy", "-O", "binary", "--only-section=.text", folder / "code.elf", folder / "code.bin")
    code = (folder / "code.bin").read_bytes()
    return code, dict(zip(("mark", "load", "palette"), struct.unpack_from("<3I", code)))


def apply(source, zig, work, mod):
    asm = mod.asm
    rom = mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    pictures = mod.ndspy.narc.NARC(rom.getFileByName("data/bin/btarc.nsarc"))
    burst = struct.unpack_from("<16H", pictures.getFileByName("damage_waku.spr"), 4 + 16 + 32 * 32 // 2 + 4)
    code, to = _build(zig, work, palette(burst))
    arm9, overlays = bytearray(rom.arm9), rom.loadArm9Overlays()

    def word(at):
        return struct.unpack_from("<I", arm9, at - LOADER + _section(arm9, LOADER))[0]

    before = word(AFTER)
    assert before >> 24 == 0xEB
    before = AFTER + 8 + 4 * ((before & 0xFFFFFF ^ 0x800000) - 0x800000)
    steps = {}
    for name, text in {
        # r10 is the battle's calculation, r6 the action, and the game's numbers for this hit are where the stack was
        "mark": f"push {{r0-r3,r12,lr}}; mov r0,r10; add r1,sp,#24; mov r2,r6; blx {to['mark']:#x}; pop {{r0-r3,r12,lr}}; b {before:#x}",
        # The list of numbers has 16 places of 24 bytes at +0x550, +0x6D4 is the next one. 0 doesn't get one
        "number": f"""push {{r0,r4,r5,lr}}; ldr r4,[r0,#0x6D4]; ldr r12,[sp,#16]; ldr lr,[sp,#20]; push {{r12,lr}}; bl {NEW:#x}; add sp,sp,#8
            ldr r0,[sp]; ldr r1,[r5,#4]; tst r1,#1; ldrne r1,[r0,#0x6D4]; cmpne r1,r4; popeq {{r0,r4,r5,pc}}
            add r4,r4,r4,lsl #1; add r0,r0,r4,lsl #3; add r0,r0,#0x500; ldrh r1,[r0,#0x50]; orr r1,r1,#0x8000; strh r1,[r0,#0x50]; pop {{r0,r4,r5,pc}}""",
        "amount": "ldrh r6,[r8]; bic r6,r6,#0x8000; bx lr",
        # r5 is the list, r7 the place in it, r0 what's drawn now. +0x10 is its palette
        "draw": f"""add r3,r7,r7,lsl #1; add r3,r5,r3,lsl #3; add r3,r3,#0x500; ldrh r3,[r3,#0x50]; tst r3,#0x8000; beq {DRAW:#x}
            ldr r3,[pc,#36]; ldr r3,[r3]; cmp r3,#0; beq {DRAW:#x}
            push {{r4,r6,r7,lr}}; mov r4,r0; ldr r6,[r0,#0x10]; str r3,[r0,#0x10]; bl {DRAW:#x}; str r6,[r4,#0x10]; pop {{r4,r6,r7,pc}}
            .word {to['palette']:#x}""",
        "load": f"push {{r4,lr}}; bl {LOAD:#x}; blx {to['load']:#x}; pop {{r4,pc}}",
    }.items():
        steps[name] = CODE + len(code)
        code += asm(text, steps[name])
    at = steps["draw"] + 6 * 4
    offset = struct.unpack_from("<I", code, at - CODE)[0] & 0xFFF       # The word behind it
    assert at + 8 + offset == steps["load"] - 4, (hex(at), offset, hex(steps["load"]))
    assert len(code) <= END - CODE, len(code)

    def patch(data, start, at, old, new):
        mod._patch_buf142(data, start, at, asm(old, at), asm(new, at), f"damage colours {at:#x}")

    main = 0x02000000
    patch(arm9, LOADER - _section(arm9, LOADER), AFTER, f"bl {before:#x}", f"bl {steps['mark']:#x}")
    patch(arm9, main, AMOUNT, "ldrh r6,[r8]", f"bl {steps['amount']:#x}")
    patch(arm9, main, BURST, f"bl {DRAW:#x}", f"bl {steps['draw']:#x}")
    for number, at, old, new in ((25, NUMBER, NEW, "number"), (0, LOADED, LOAD, "load")):
        overlay = overlays[number]
        data = bytearray(overlay.data)
        patch(data, overlay.ramAddress, at, f"bl {old:#x}", f"bl {steps[new]:#x}")
        overlay.data = bytes(data)
        rom.files[overlay.fileID] = overlay.save(compress=overlay.compressed)
    expand(arm9, CODE, code, 0)
    rom.arm9 = bytes(arm9)
    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(overlays)
    rom.saveToFile(str(source))
