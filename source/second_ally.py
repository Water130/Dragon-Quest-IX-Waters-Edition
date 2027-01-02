"""Build 165: the second ally of a Minstrel's buff (Rebal.+ and Reimagined) and of a Priest's healing is shown like the first.

Both already got what they should, but the scripts of those moves only look at one target. The camera stayed on the first ally
while the message and the number of the second one came. With two allies in the result the game now takes a script of its own
for the move, see ability_looks.py: the scene the game has for the whole party, Kabuff's or Multiheal's, with the effect of
this move. After an ability for its user only, both are shown as well. look() in native/second_ally.c decides.

The Minstrel's second buff still goes to the lowest stage of the same buff. Among allies with the same raised stage, it now goes
to the one whose buff ends first.

In Rebal.+ and Reimagined a buff also works on an ally at its highest stage: its turns start over. The game's check says no
there, but the function behind it already keeps the stage and sets the turns."""
import os
import struct
import subprocess

import ability_looks as looks
import rebalance
from rebalance import _section, expand

CODE, END = 0x026ED200, 0x026ED600          # In the part of the extra memory that two_weapons.py keeps free
SPELLS, SKILLS = "data/skill/actspl.nsarc", "data/skill/actskl.nsarc"
TWO = 1000                                  # What look() adds to a move's number
BUFFS, HEALS = (41, 45, 49, 56, 60), (30, 31, 32, 33)
# Abilities for their user only, with an effect for both: Oomph's, Spell Checker's, Insulate's or a light for the other stats
ALONE = {151: "em1300", 156: "em1240", 158: "em1300", 163: "em1260", 173: "em1200", 192: "em1300"}
KABUFF, MULTIHEAL = 42, 34
CHECKS = (0x02087794, 0x02087888, 0x0208797C, 0x02087A70, 0x02087B64, 0x02087C58, 0x02087D4C, 0x02087E40)
CHECK = "ldr r0,[r0,#0x58]; lsl r0,r0,#{}; asr r0,r0,#29; cmp r0,#2"


def _build(zig, work, source, asks):
    folder = work / "second-ally"
    folder.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env.setdefault("ZIG_GLOBAL_CACHE_DIR", str(work / "zig-global"))
    env.setdefault("ZIG_LOCAL_CACHE_DIR", str(work / "zig-local"))

    def run(*args):
        subprocess.run([str(zig), *map(str, args)], check=True, env=env)

    run("cc", "-target", "thumb-freestanding-eabi", "-mcpu=arm946e_s", "-mthumb", "-Oz", "-fno-builtin",
        "-ffreestanding", "-fno-stack-protector", "-fno-unwind-tables", "-fno-asynchronous-unwind-tables",
        "-fno-jump-tables", "-Wall", "-Wextra", "-Werror", "-c", source, "-o", folder / "second.o")
    (folder / "second.ld").write_text(f"""is_rebalanced = {asks['is_rebalanced']:#x};
everyone = {asks['everyone']:#x};
SECTIONS {{
  . = {CODE:#x}; .text : {{ KEEP(*(.start)) *(.text .text.*) *(.rodata .rodata.*) *(.data .data.*) *(.bss .bss.*) . = ALIGN(4); }}
  /DISCARD/ : {{ *(.ARM.*) *(.comment) *(.note*) *(.eh_frame*) }}
}}
""", encoding="utf-8")
    run("ld.lld", "-T", folder / "second.ld", folder / "second.o", "-o", folder / "second.elf")
    run("objcopy", "-O", "binary", "--only-section=.text", folder / "second.elf", folder / "second.bin")
    code = (folder / "second.bin").read_bytes()
    return code, [address - 1 for address in struct.unpack_from("<3I", code)]   # Thumb


def _scripts(rom, mod):
    """The scripts that show two allies, with names like sp1041.bact"""
    spells, skills = (mod.ndspy.narc.NARC(rom.getFileByName(name)) for name in (SPELLS, SKILLS))

    def script(archive, number):
        return archive.getFileByName(f"sp{number:03d}.bact")

    def add(archive, number, data):
        assert not archive.filenames.folders and len(archive.filenames.files) == len(archive.files)
        archive.filenames.files.append(f"sp{number + TWO}.bact")
        archive.files.append(data)

    for number in BUFFS + HEALS:
        add(spells, number, looks.for_two(script(spells, number), script(spells, KABUFF if number in BUFFS else MULTIHEAL)))
    for number, effect in ALONE.items():
        add(skills, number, looks.then_both(script(skills, number), script(spells, KABUFF), f"effect/{effect}.chr"))
    rom.setFileByName(SPELLS, spells.save())
    rom.setFileByName(SKILLS, skills.save())


def apply(source, zig, work, mod, asks):
    asm, rom = mod.asm, mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    arm9, ovs = bytearray(rom.arm9), rom.loadArm9Overlays()
    action, shown = bytearray(ovs[24].data), bytearray(ovs[25].data)
    code, (targets, look, renewed) = _build(zig, work, mod.NATIVE / "second_ally.c", asks)
    steps = {}
    for name, text in {
        "targets": f"push {{r1-r3,r12,lr}}; mov r1,r6; add r2,sp,#0x128; blx {targets}; and fp,r0,#0xff; pop {{r1-r3,r12,pc}}",
        "look": f"push {{r0,r1,r3,r12,lr}}; mov r0,r7; lsr r1,r2,#20; blx {look}; mov r2,r0; pop {{r0,r1,r3,r12,pc}}",
        # r1 is how far up the stage is. Only the highest one is for renewed(), everybody else can still be raised.
        "renewed": f"ldr r2,[r0,#0x58]; lsr r2,r2,r1; and r2,r2,#7; cmp r2,#2; movne r0,#1; bxne lr; push {{r3,lr}}; blx {renewed}; pop {{r3,pc}}",
    }.items():
        steps[name] = CODE + len(code)
        code += asm(text, steps[name])
    assert len(code) <= END - CODE, len(code)

    # rebalance.py's step for the targets
    at = 0x021EB820
    old, = struct.unpack_from("<I", action, at - ovs[24].ramAddress)
    assert rebalance.STEPS <= at + 8 + ((old & 0xFFFFFF) - ((old & 0x800000) << 1)) * 4 < rebalance.STEPS_END and old >> 24 == 0xEB
    mod._patch_buf142(action, ovs[24].ramAddress, at, struct.pack("<I", old), asm(f"bl {steps['targets']}", at), "second ally")
    at = 0x021DC720
    mod._patch_buf142(shown, ovs[25].ramAddress, at, asm("lsr r2,r2,#20", at), asm(f"bl {steps['look']}", at), "script for two")
    for i, at in enumerate(CHECKS):
        mod._patch_buf142(arm9, 0x02000000, at, asm(CHECK.format(29 - 3 * i), at),
                          asm(f"mov r1,#{3 * i}; b {steps['renewed']}", at) + asm(CHECK.format(29 - 3 * i), at)[8:], "highest stage")

    _scripts(rom, mod)
    for number, data in ((24, action), (25, shown)):
        ovs[number].data = bytes(data)
        rom.files[ovs[number].fileID] = ovs[number].save(compress=ovs[number].compressed)
    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(ovs)
    expand(arm9, CODE, code, 0)
    rom.arm9 = bytes(arm9)
    rom.saveToFile(str(source))
    return len(code), END - CODE
