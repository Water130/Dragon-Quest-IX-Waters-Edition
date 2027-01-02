"""Build 165: after a battle, the game also says what the second vocation learns, its spells and its ability in Reimagined.
Before this, it only did that for the first one.

Everyone's page comes after the ones with both level-ups, so the second vocation's lines just follow the first one's there, with
the same sentence. Only what's really new: not what somebody can use already. See native/level_ups.c."""
import os
import struct
import subprocess

import abilities
import difficulties
from modifiers import LOADER, _section
from rebalance import expand

CODE, END = 0x026F8800, abilities.END       # The last part of what abilities.py keeps free
API = "before lines line".split()
SPELLS = difficulties.DATA + 16 + 68 + 24 + 12      # In memory.bin, see difficulty156.c


def _build(zig, work, source, names):
    folder = work / "level_ups"
    folder.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env.setdefault("ZIG_GLOBAL_CACHE_DIR", str(work / "zig-global"))
    env.setdefault("ZIG_LOCAL_CACHE_DIR", str(work / "zig-local"))

    def run(*args):
        subprocess.run([str(zig), *map(str, args)], check=True, env=env)

    run("cc", "-target", "thumb-freestanding-eabi", "-mcpu=arm946e_s", "-mthumb", "-Oz", "-fno-builtin",
        "-ffreestanding", "-fno-stack-protector", "-fno-unwind-tables", "-fno-asynchronous-unwind-tables",
        "-fno-jump-tables", "-Wall", "-Wextra", "-Werror", "-c", source, "-o", folder / "level_ups.o")
    (folder / "level_ups.ld").write_text("".join(f"{name} = {address:#x};\n" for name, address in names.items()) + f"""SECTIONS {{
  . = {CODE:#x}; .text : {{ KEEP(*(.start)) *(.text .text.*) *(.rodata .rodata.*) *(.data .data.*) *(.bss .bss.*) . = ALIGN(4); }}
  /DISCARD/ : {{ *(.ARM.*) *(.comment) *(.note*) *(.eh_frame*) }}
}}
""", encoding="utf-8")
    run("ld.lld", "-T", folder / "level_ups.ld", folder / "level_ups.o", "-o", folder / "level_ups.elf")
    run("objcopy", "-O", "binary", "--only-section=.text", folder / "level_ups.elf", folder / "level_ups.bin")
    code = (folder / "level_ups.bin").read_bytes()
    return code, {name: address - 1 for name, address in zip(API, struct.unpack_from(f"<{len(API)}I", code))}   # Thumb


def apply(source, zig, work, mod, asks):
    assert [one.vocation for one in abilities.ABILITIES] == list(range(1, 13))
    asm, rom = mod.asm, mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    arm9, ovs = bytearray(rom.arm9), rom.loadArm9Overlays()
    page, resident = bytearray(ovs[23].data), LOADER - _section(arm9, LOADER)

    def listed(module, place):
        """An address at the start of another module's code"""
        return struct.unpack_from("<I", arm9, _section(arm9, module.CODE) + 4 * place)[0]

    table = listed(abilities, len(abilities.API) + 1)      # Behind "joined"
    assert struct.unpack_from("<HB", arm9, _section(arm9, abilities.CODE) + table - abilities.CODE) == (abilities.ABILITIES[0].number, 1)
    code, to = _build(zig, work, mod.NATIVE / "level_ups.c",
                      dict(spells=SPELLS, abilities=table,
                           seen=listed(difficulties, difficulties.API.index("seen")), is_reimagined=asks["is_reimagined"]))

    def step(text):
        nonlocal code
        place = CODE + len(code)
        code += asm(text, place)
        return place

    def patch(data, base, at, old, new):
        mod._patch_buf142(data, base, at, asm(old, at), asm(new, at), "level-ups")

    here = step(f"push {{r0,r1,lr}}; blx {to['before']}; pop {{r0,r1,lr}}; b 0x027C2000")
    patch(arm9, resident, 0x027C8120, "bl 0x027C2000", f"bl {here}")
    # Is there anything to say, and is there another line? With more than four members the list is in another place, so these are
    # the instructions behind where that's looked up.
    for at, row in ((0x021F1150, "r8"), (0x021F249C, "r7")):
        here = step(f"push {{r1-r3,r12,lr}}; ldrb r0,[r0,#0x6c]; mov r1,{row}; blx {to['lines']}; pop {{r1-r3,r12,pc}}")
        patch(page, ovs[23].ramAddress, at, "ldrb r0,[r0,#0x6c]", f"bl {here}")
    here = step(f"push {{r0,r2,r3,r12,lr}}; ldrb r2,[r1,#0x1c]; mov r0,r7; ldr r1,[r5,#0x70]; blx {to['line']}; mov r1,r0; pop {{r0,r2,r3,r12,pc}}")
    patch(page, ovs[23].ramAddress, 0x021F23C8, "ldrb r1,[r1,#0x1c]", f"bl {here}")

    ovs[23].data = bytes(page)
    rom.files[ovs[23].fileID] = ovs[23].save(compress=ovs[23].compressed)
    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(ovs)
    assert len(code) <= END - CODE, len(code)
    expand(arm9, CODE, code, 0)
    rom.arm9 = bytes(arm9)
    rom.saveToFile(str(source))
    return len(code), END - CODE
