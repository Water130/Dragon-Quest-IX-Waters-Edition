"""Rebal.+ and Reimagined: moves that use Attack but only hit with the main hand also get the second weapon's share, as part of
the same hits. Miracle Slash heals a quarter of what it does, so it heals more too. See native/one_hit.c."""
import os
import struct
import subprocess

from ndspy import fnt

import ability_looks
import off_hand
import two_weapons
from abilities import SCRIPTS
from battle_popup import _table
from modifiers import _section
from rebalance import expand

CODE, END = 0x026F8DC0, off_hand.END        # Behind off_hand.py's part
MULTISLICE = "sp962.bact"                   # Its script
HAND = 0x021EBE88                           # Before each hit, overlay 24
HANDS = "push {r3,lr}; mov r0,r7; mov r1,r11; mov r2,r4; mov r3,r8; "    # How that step starts


def _build(zig, work, source, names):
    folder = work / "one_hit"
    folder.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env.setdefault("ZIG_GLOBAL_CACHE_DIR", str(work / "zig-global"))
    env.setdefault("ZIG_LOCAL_CACHE_DIR", str(work / "zig-local"))

    def run(*args):
        subprocess.run([str(zig), *map(str, args)], check=True, env=env)

    run("cc", "-target", "thumb-freestanding-eabi", "-mcpu=arm946e_s", "-mthumb", "-Oz", "-fno-builtin",
        "-ffreestanding", "-fno-stack-protector", "-fno-unwind-tables", "-fno-asynchronous-unwind-tables",
        "-fno-jump-tables", "-Wall", "-Wextra", "-Werror", "-c", source, "-o", folder / "one_hit.o")
    (folder / "one_hit.ld").write_text("".join(f"{name} = {address:#x};\n" for name, address in names.items()) + f"""SECTIONS {{
  . = {CODE:#x}; .text : {{ KEEP(*(.start)) *(.text .text.*) *(.rodata .rodata.*) . = ALIGN(4); }}
  /DISCARD/ : {{ *(.ARM.*) *(.comment) *(.note*) *(.eh_frame*) }}
}}
""", encoding="utf-8")
    run("ld.lld", "-T", folder / "one_hit.ld", folder / "one_hit.o", "-o", folder / "one_hit.elf")
    run("objcopy", "-O", "binary", "--only-section=.text", folder / "one_hit.elf", folder / "one_hit.bin")
    code = (folder / "one_hit.bin").read_bytes()
    return code, {name: address - 1 for name, address in zip(("share", "turn"), struct.unpack_from("<2I", code))}   # Thumb


def _blx(word, at):
    """Where a blx to Thumb code goes, or None"""
    return at + 8 + ((word & 0xFFFFFF ^ 0x800000) - 0x800000) * 4 + (word >> 23 & 2) if word >> 25 == 0x7D else None


def apply(source, zig, work, mod):
    asm, rom = mod.asm, mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    arm9, ovs = bytearray(rom.arm9), rom.loadArm9Overlays()
    action, base = bytearray(ovs[24].data), ovs[24].ramAddress
    screen = bytes(ovs[two_weapons.SCREEN].data)
    pictures = two_weapons._art()
    both, = struct.unpack_from("<I", screen, screen.index(pictures) + len(pictures) + 4 * off_hand.LIST["both"])

    def place(at):
        part, = (start for start, length, _ in _table(arm9)[2] if start <= at < start + length)
        return at - part + _section(arm9, part)

    def word(at):
        return struct.unpack_from("<I", arm9, place(at))[0]

    def jump(value, at):
        return at + 8 + ((value & 0xFFFFFF ^ 0x800000) - 0x800000) * 4

    # The step in front of each hit, and the last of those behind its damage
    old, = struct.unpack_from("<I", action, HAND - base)
    step, start = jump(old, HAND), asm(HANDS, 0)
    assert old >> 24 == 0xEB and arm9[place(step):place(step) + len(start)] == start
    hand = _blx(word(step + len(start)), step + len(start))
    at = jump(word(off_hand.HIT), off_hand.HIT)
    first, end = (struct.unpack("<I", asm(text, 0))[0] for text in ("push {r7,lr}", "pop {r7,pc}"))
    while (word(at), word(at + 8)) != (first, end):     # The others go on to the next one with their first b
        at = next(here for here in range(at, at + 32, 4) if word(here) >> 24 == 0xEA)
        at = jump(word(at), at)
    last = at + 4
    second = _blx(word(last), last)
    assert None not in (hand, second)
    own = struct.unpack_from("<3I", arm9, place(off_hand.CODE))[2]

    code, to = _build(zig, work, mod.NATIVE / "one_hit.c", dict(both=both, second=second + 1, hand=hand + 1, own=own))
    here = CODE + len(code)
    code += asm(f"{HANDS}blx {hand}; mov r0,r7; mov r1,r11; mov r2,r4; mov r3,r8; blx {to['turn']}; "
                "pop {r3,lr}; ldr r0,[sp,#0x84]; bx lr", here)
    assert len(code) <= END - CODE, len(code)
    mod._patch_buf142(arm9, last - place(last), last, asm(f"blx {second}", last), asm(f"blx {to['share']}", last), "one hit")
    mod._patch_buf142(action, base, HAND, struct.pack("<I", old), asm(f"bl {here}", HAND), "one hit")
    ovs[24].data = bytes(action)
    rom.files[ovs[24].fileID] = ovs[24].save(compress=ovs[24].compressed)
    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(ovs)
    expand(arm9, CODE, code, 0)
    rom.arm9 = bytes(arm9)
    scripts = mod.ndspy.narc.NARC(rom.getFileByName(SCRIPTS))
    scripts.setFileByName(MULTISLICE, ability_looks.one_movement(scripts.getFileByName(MULTISLICE)))
    rom.setFileByName(SCRIPTS, scripts.save())
    folder, name = ability_looks.SLICES.split("/")
    rom.filenames["data"]["chara"].folders.append((folder, fnt.Folder(files=[name], firstID=len(rom.files))))
    rom.files.append(ability_looks.slices(rom, mod.ndspy))
    rom.saveToFile(str(source))
    return len(code), END - CODE
