"""Build 171: in Rebal.+ and Reimagined a party of five meets at least one enemy more than a party of four would, and a party of
six at least two more. history/party6_enemy_density.py (v20) already has more enemies for them, but with six a single enemy only
became two and a pair became three. With five it was nearly always one more already. Original and Rebal. stay that way.

What four would meet is the game's own numbers, kept to what the place allows. The missing enemies come to the smallest group,
one by one, and there are never more than seven. Chest monsters and metal slimes stay as they are. See native/more_enemies.c."""
import os
import struct
import subprocess

from rebalance import expand

CODE, END = 0x026ED000, 0x026ED200          # In the part of the extra memory that two_weapons.py keeps free
BEFORE, DENSITY = 0x0209B2A0, 0x023D1E80    # r4 is the battle and r3 how many enemies the place allows. Water's step comes next
AFTER = 0x0209B33C                          # The game has taken away what's too much


def _build(zig, work, source, asks):
    folder = work / "more-enemies"
    folder.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env.setdefault("ZIG_GLOBAL_CACHE_DIR", str(work / "zig-global"))
    env.setdefault("ZIG_LOCAL_CACHE_DIR", str(work / "zig-local"))

    def run(*args):
        subprocess.run([str(zig), *map(str, args)], check=True, env=env)

    run("cc", "-target", "thumb-freestanding-eabi", "-mcpu=arm946e_s", "-mthumb", "-Oz", "-fno-builtin",
        "-ffreestanding", "-fno-stack-protector", "-fno-unwind-tables", "-fno-asynchronous-unwind-tables",
        "-fno-jump-tables", "-Wall", "-Wextra", "-Werror", "-c", source, "-o", folder / "enemies.o")
    (folder / "enemies.ld").write_text(f"""is_rebalanced = {asks['is_rebalanced']:#x};
SECTIONS {{
  . = {CODE:#x}; .text : {{ KEEP(*(.start)) *(.text .text.*) *(.rodata .rodata.*) *(.data .data.*) *(.bss .bss.*) . = ALIGN(4); }}
  /DISCARD/ : {{ *(.ARM.*) *(.comment) *(.note*) *(.eh_frame*) }}
}}
""", encoding="utf-8")
    run("ld.lld", "-T", folder / "enemies.ld", folder / "enemies.o", "-o", folder / "enemies.elf")
    run("objcopy", "-O", "binary", "--only-section=.text", folder / "enemies.elf", folder / "enemies.bin")
    code = (folder / "enemies.bin").read_bytes()
    return code, struct.unpack_from("<2I", code)


def apply(source, zig, work, mod, asks):
    asm, rom = mod.asm, mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    arm9 = bytearray(rom.arm9)
    code, (before, after) = _build(zig, work, mod.NATIVE / "more_enemies.c", asks)
    steps = []
    for text in (f"push {{r0-r3,r12,lr}}; mov r0,r4; mov r1,r3; blx {before - 1}; pop {{r0-r3,r12,lr}}; b {DENSITY}",
                 f"push {{r0-r3,r12,lr}}; mov r0,r4; blx {after - 1}; pop {{r0-r3,r12,lr}}; cmp r6,#2; bx lr"):
        steps.append(CODE + len(code))
        code += asm(text, steps[-1])
    assert len(code) <= END - CODE, len(code)
    for at, old, new in ((BEFORE, f"b {DENSITY}", f"b {steps[0]}"), (AFTER, "cmp r6,#2", f"bl {steps[1]}")):
        mod._patch_buf142(arm9, 0x02000000, at, asm(old, at), asm(new, at), "main more enemies")
    expand(arm9, CODE, code, 0)
    rom.arm9 = bytes(arm9)
    rom.saveToFile(str(source))
    return len(code), END - CODE
