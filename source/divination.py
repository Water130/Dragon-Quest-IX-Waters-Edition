"""Divination in battle, Reimagined only: an enemy picks its next moves a round early and keeps them, see native/divination.c.
This puts that code in its own part of the extra memory and connects it to the battle."""
import os
import struct
import subprocess

import scene_guests
from boss_brain import HEAP
from modifiers import _section
from rebalance import expand
from two_weapons import BLOCKS, SOME

CODE, END = 0x026F7800, scene_guests.CODE     # Before scene_guests.py, also in what abilities.py keeps free
API = "ended begins turns pick look state level".split()


def _build(zig, work, source, asks):
    folder = work / "divination"
    folder.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env.setdefault("ZIG_GLOBAL_CACHE_DIR", str(work / "zig-global"))
    env.setdefault("ZIG_LOCAL_CACHE_DIR", str(work / "zig-local"))

    def run(*args):
        subprocess.run([str(zig), *map(str, args)], check=True, env=env)

    run("cc", "-target", "thumb-freestanding-eabi", "-mcpu=arm946e_s", "-mthumb", "-Oz", "-fno-builtin",
        "-ffreestanding", "-fno-stack-protector", "-fno-unwind-tables", "-fno-asynchronous-unwind-tables",
        "-fno-jump-tables", "-Wall", "-Wextra", "-Werror", "-c", source, "-o", folder / "divination.o")
    (folder / "divination.ld").write_text(f"""is_reimagined = {asks['is_reimagined']:#x};
SECTIONS {{
  . = {CODE:#x}; .text : {{ KEEP(*(.start)) *(.text .text.*) *(.rodata .rodata.*) *(.data .data.*) *(.bss .bss.*) . = ALIGN(4); }}
  /DISCARD/ : {{ *(.ARM.*) *(.comment) *(.note*) *(.eh_frame*) }}
}}
""", encoding="utf-8")
    run("ld.lld", "-T", folder / "divination.ld", folder / "divination.o", "-o", folder / "divination.elf")
    run("objcopy", "-O", "binary", "--only-section=.text", folder / "divination.elf", folder / "divination.bin")
    code = (folder / "divination.bin").read_bytes()
    # In the short form of instructions (Thumb)
    return code + bytes(-len(code) % 4), {name: address - 1 for name, address in zip(API, struct.unpack_from(f"<{len(API)}I", code))}


def _to(word, at):
    """Where a call goes"""
    assert word >> 24 == 0xEB, hex(word)
    return at + 8 + ((word & 0xFFFFFF ^ 0x800000) - 0x800000) * 4


def connect(asm, code, to, word):
    """The code with its small steps, and what goes where: address, old and new. `word` reads the battle's code."""
    steps, patches = {}, []

    def step(name, text):
        nonlocal code
        steps[name] = CODE + len(code)
        code += asm(text, steps[name])

    at = 0x0215D5F4          # What boss_brain.py and abilities.py do when a round begins comes first
    step("begins", f"push {{r3,lr}}; bl {_to(word(at), at)}; push {{r0-r3,r12,lr}}; mov r0,r4; blx {to['begins']}; pop {{r0-r3,r12,lr}}; pop {{r3,pc}}")
    patches.append((0, at, word(at), f"bl {steps['begins']}"))
    patches.append((0, 0x021697D4, "bl 0x0215E6E8", f"blx {to['ended']}"))
    patches.append((0, 0x0215DDB0, "bl 0x0215F57C", f"blx {to['turns']}"))
    patches.append((0, 0x021578D0, "bl 0x02159D94", f"blx {to['level']}"))
    step("pick", f"""push {{r0-r3,r12,lr}}; ldr r12,[sp,#24]; push {{r8,r9,r12,lr}}; blx {to['pick']}; add sp,sp,#16
        cmp r0,#0; strne r0,[sp]; pop {{r0-r3,r12,lr}}; bxne lr; push {{r3-r7,lr}}; b 0x0208A930""")
    patches.append((None, 0x0208A92C, "push {r3-r7,lr}", f"b {steps['pick']}"))
    assert len(code) <= END - CODE, len(code)
    return code, patches


def apply(source, zig, work, mod, asks):
    asm, rom = mod.asm, mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    arm9, ovs = bytearray(rom.arm9), rom.loadArm9Overlays()
    fight, base = bytearray(ovs[0].data), ovs[0].ramAddress
    code, to = _build(zig, work, mod.NATIVE / "divination.c", asks)
    code, patches = connect(asm, code, to, lambda at: struct.unpack_from("<I", fight, at - base)[0])
    for overlay, at, old, new in patches:
        old = struct.pack("<I", old) if isinstance(old, int) else asm(old, at)
        mod._patch_buf142(*((arm9, 0x02000000) if overlay is None else (fight, base)), at, old, asm(new, at), "Divination")
    ovs[0].data = bytes(fight)
    rom.files[ovs[0].fileID] = ovs[0].save(compress=ovs[0].compressed)
    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(ovs)
    # two_weapons.py ends the game's own part of the extra memory below this
    size, = struct.unpack_from("<I", arm9, _section(arm9, 0x023D6000) + 0x023DFDFC - 0x023D6000)
    assert size == BLOCKS - HEAP and BLOCKS <= CODE < END <= SOME, hex(size)
    expand(arm9, CODE, code, 0)
    rom.arm9 = bytes(arm9)
    rom.saveToFile(str(source))
    return len(code), END - CODE
