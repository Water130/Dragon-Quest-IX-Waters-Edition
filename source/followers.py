"""Build 166: whoever follows somebody keeps up when Walking Speed is above 1x. Before this, people from the story like Ivor, and the
host's companions on a visitor's console, always walked at 1x and could end up under the ground. At 3x the party's own line got longer
and longer. See native/followers.c."""
import os
import struct
import subprocess

from modifiers import LOADER, _section, _target
from rebalance import expand

CODE, END = 0x026F8600, 0x026F8800      # Before level_ups.py, also in what abilities.py keeps free


def _build(zig, work, source, names):
    folder = work / "followers"
    folder.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env.setdefault("ZIG_GLOBAL_CACHE_DIR", str(work / "zig-global"))
    env.setdefault("ZIG_LOCAL_CACHE_DIR", str(work / "zig-local"))

    def run(*args):
        subprocess.run([str(zig), *map(str, args)], check=True, env=env)

    run("cc", "-target", "thumb-freestanding-eabi", "-mcpu=arm946e_s", "-mthumb", "-Oz", "-fno-builtin",
        "-ffreestanding", "-fno-stack-protector", "-fno-unwind-tables", "-fno-asynchronous-unwind-tables",
        "-fno-jump-tables", "-Wall", "-Wextra", "-Werror", "-c", source, "-o", folder / "followers.o")
    (folder / "followers.ld").write_text("".join(f"{name} = {address:#x};\n" for name, address in names.items()) + f"""SECTIONS {{
  . = {CODE:#x}; .text : {{ KEEP(*(.start)) *(.text .text.*) *(.rodata .rodata.*) *(.data .data.*) *(.bss .bss.*) . = ALIGN(4); }}
  /DISCARD/ : {{ *(.ARM.*) *(.comment) *(.note*) *(.eh_frame*) }}
}}
""", encoding="utf-8")
    run("ld.lld", "-T", folder / "followers.ld", folder / "followers.o", "-o", folder / "followers.elf")
    run("objcopy", "-O", "binary", "--only-section=.text", folder / "followers.elf", folder / "followers.bin")
    code = (folder / "followers.bin").read_bytes()
    return code, [address - 1 for address in struct.unpack_from("<2I", code)]      # Thumb


def apply(source, zig, work, mod):
    asm, rom = mod.asm, mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    arm9, ovs = bytearray(rom.arm9), rom.loadArm9Overlays()
    field, resident = bytearray(ovs[17].data), LOADER - _section(arm9, LOADER)

    def patch(data, base, at, old, new):
        mod._patch_buf142(data, base, at, asm(old, at), asm(new, at), "followers")

    # The step between the game and the Walking Speed row, see modifiers.py. Its fourth instruction goes to the row.
    at = _target(struct.unpack_from("<I", arm9, 0x33628)[0], 0x02033628) + 12
    row = _target(struct.unpack_from("<I", arm9, at - resident)[0], at)
    code, (walk, step) = _build(zig, work, mod.NATIVE / "followers.c", dict(walk147=row))
    patch(arm9, resident, at, f"bl {row}", f"blx {walk}")
    # The hero's own line, where r6 is 1 if the game looks for the ground and its stack has the place from before the step, and the
    # host's companions on a visitor's console
    for at, ground in ((0x0218E25C, "r6; add r2,sp,#0x60"), (0x0218E834, "#2")):
        here = CODE + len(code)
        code += asm(f"push {{r4,lr}}; mov r1,{ground}; blx {step}; pop {{r4,pc}}", here)
        patch(field, ovs[17].ramAddress, at, "bl 0x02037d98", f"bl {here}")

    ovs[17].data = bytes(field)
    rom.files[ovs[17].fileID] = ovs[17].save(compress=ovs[17].compressed)
    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(ovs)
    assert len(code) <= END - CODE, len(code)
    expand(arm9, CODE, code, 0)
    rom.arm9 = bytes(arm9)
    rom.saveToFile(str(source))
    return len(code), END - CODE
