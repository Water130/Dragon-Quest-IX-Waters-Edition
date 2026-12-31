"""Build 162: HP of the legacy bosses in Rebal.+ and Reimagined by boss and level, see native/boss_endgame.c. This puts that code
in its own 4 KB of the extra memory, which two_weapons.py keeps free. The game copies it there when it starts, in every
difficulty, and rebalance156.c finds it there."""
import os
import struct
import subprocess

from modifiers import _section
from rebalance import expand
from two_weapons import BLOCKS, SOME

CODE, END = 0x026F1C00, 0x026F2000            # The other 3 KB are for the Alchemy page, see modifiers.py
HEAP, SIZE_AT = 0x02401000, 0x023DFDFC        # Where the extra memory starts, and where its size is


def _build(zig, work, source):
    folder = work / "b156-endgame"
    folder.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env.setdefault("ZIG_GLOBAL_CACHE_DIR", str(work / "zig-global"))
    env.setdefault("ZIG_LOCAL_CACHE_DIR", str(work / "zig-local"))

    def run(*args):
        subprocess.run([str(zig), *map(str, args)], check=True, env=env)

    run("cc", "-target", "thumb-freestanding-eabi", "-mcpu=arm946e_s", "-mthumb", "-Oz", "-fno-builtin",
        "-ffreestanding", "-fno-stack-protector", "-fno-unwind-tables", "-fno-asynchronous-unwind-tables",
        "-fno-jump-tables", "-Wall", "-Wextra", "-Werror", "-c", source, "-o", folder / "endgame.o")
    (folder / "endgame.ld").write_text(f"""SECTIONS {{
  . = {CODE:#x}; .text : {{ KEEP(*(.start)) *(.text .text.*) *(.rodata .rodata.*) *(.data .data.*) *(.bss .bss.*) . = ALIGN(4); }}
  /DISCARD/ : {{ *(.ARM.*) *(.comment) *(.note*) *(.eh_frame*) }}
}}
""", encoding="utf-8")
    run("ld.lld", "-T", folder / "endgame.ld", folder / "endgame.o", "-o", folder / "endgame.elf")
    run("objcopy", "-O", "binary", "--only-section=.text", folder / "endgame.elf", folder / "endgame.bin")
    code = (folder / "endgame.bin").read_bytes()
    entry = struct.unpack_from("<I", code)[0]
    assert CODE < entry < CODE + len(code) and entry & 1, hex(entry)
    return code


def apply(source, zig, work, mod):
    rom = mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    arm9 = bytearray(rom.arm9)
    code = _build(zig, work, mod.NATIVE / "boss_endgame.c")
    code += bytes(-len(code) % 4)
    assert len(code) <= END - CODE, len(code)
    # two_weapons.py ends the game's own part of the extra memory below this
    size, = struct.unpack_from("<I", arm9, _section(arm9, 0x023D6000) + SIZE_AT - 0x023D6000)
    assert size == BLOCKS - HEAP and BLOCKS <= CODE < END <= SOME, hex(size)
    expand(arm9, CODE, code, 0)
    rom.arm9 = bytes(arm9)
    rom.saveToFile(str(source))
    return len(code), END - CODE
