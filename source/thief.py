"""Rebal.+ and Reimagined: a Thief's 15% more for ailments and lowered stats counts for abilities too, like Toxic Dagger, not only for spells. See
native/thief.c. Instant death stays as it is."""
import os
import struct
import subprocess

import scene_guests
from rebalance import expand

CODE, END = 0x026F7000, 0x026F7800      # Before scene_guests.py, also in what abilities.py keeps free


def _build(zig, work, source, names):
    folder = work / "thief"
    folder.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env.setdefault("ZIG_GLOBAL_CACHE_DIR", str(work / "zig-global"))
    env.setdefault("ZIG_LOCAL_CACHE_DIR", str(work / "zig-local"))

    def run(*args):
        subprocess.run([str(zig), *map(str, args)], check=True, env=env)

    run("cc", "-target", "thumb-freestanding-eabi", "-mcpu=arm946e_s", "-mthumb", "-Oz", "-fno-builtin",
        "-ffreestanding", "-fno-stack-protector", "-fno-unwind-tables", "-fno-asynchronous-unwind-tables",
        "-fno-jump-tables", "-Wall", "-Wextra", "-Werror", "-c", source, "-o", folder / "thief.o")
    (folder / "thief.ld").write_text("".join(f"{name} = {address:#x};\n" for name, address in names.items()) + f"""SECTIONS {{
  . = {CODE:#x}; .text : {{ KEEP(*(.start)) *(.text .text.*) *(.rodata .rodata.*) *(.data .data.*) *(.bss .bss.*) . = ALIGN(4); }}
  /DISCARD/ : {{ *(.ARM.*) *(.comment) *(.note*) *(.eh_frame*) }}
}}
""", encoding="utf-8")
    run("ld.lld", "-T", folder / "thief.ld", folder / "thief.o", "-o", folder / "thief.elf")
    run("objcopy", "-O", "binary", "--only-section=.text", folder / "thief.elf", folder / "thief.bin")
    code = (folder / "thief.bin").read_bytes()
    names = ("lift", "back")
    return code, {name: address - 1 for name, address in zip(names, struct.unpack_from(f"<{len(names)}I", code))}     # Thumb


def apply(source, zig, work, mod, asks):
    asm, rom = mod.asm, mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    arm9, ovs = bytearray(rom.arm9), rom.loadArm9Overlays()
    action, base = bytearray(ovs[24].data), ovs[24].ramAddress
    code, to = _build(zig, work, mod.NATIVE / "thief.c", dict(is_rebalanced=asks["is_rebalanced"]))
    code += bytes(-len(code) % 4)

    # The call of an ability's step for its ailment: r1 is who does it and r2 the target. It reads more from the stack, so the way
    # back can't go there.
    here = CODE + len(code)
    code += asm(f"""push {{r0-r3,r12,lr}}; mov r0,r1; mov r1,r2; blx {to['lift']}; pop {{r0-r3,r12,lr}}; str lr,[pc,#20]; blx r12
        push {{r0,r1}}; blx {to['back']}; pop {{r0,r1}}; ldr pc,[pc,#0]; mov r0,r0; .word 0""", here)
    mod._patch_buf142(action, base, 0x021EC92C, asm("blx r12", 0x021EC92C), asm(f"bl {here}", 0x021EC92C), "thief")

    ovs[24].data = bytes(action)
    rom.files[ovs[24].fileID] = ovs[24].save(compress=ovs[24].compressed)
    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(ovs)
    assert len(code) <= END - CODE and END <= scene_guests.CODE, len(code)
    expand(arm9, CODE, code, 0)
    rom.arm9 = bytes(arm9)
    rom.saveToFile(str(source))
    return len(code), END - CODE
