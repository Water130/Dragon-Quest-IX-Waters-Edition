"""Build 170: with two weapons, the Attack the menus show also counts what the off hand adds, in Attributes, Tactics, Whole Party,
on the Equip screen, in shops and with the skill points. So a second weapon shows more Attack there, and a shield instead of it
shows less. In battle, the off hand hits with what its own kind of weapon gets from skills,
and no longer with the main hand's. With the same kind in both hands nothing changes there. See native/off_hand.c."""
import os
import struct
import subprocess

import two_weapons
from abilities import _thumb
from battle_popup import _table
from modifiers import _section
from rebalance import expand

CODE, END = 0x026F8C00, 0x026F9000          # The extra memory behind abilities.py's part
API = "now change hits".split()
# two_weapons.py keeps a list of its functions in the Equip screen's own code, behind the pictures
LIST = {"second": 1, "compared": 10, "both": 15}
HIT = 0x027C8264                            # Each hit's damage goes through here, and then through several steps
# In second(): r5 has the person and r6 their Attack, and r1 gets the off hand's
OWN = bytes.fromhex("a520 8300 e958 8968 174a 1140 711a 2800 eb18 1b6a 9b68 1340 c918 b142 00d3 3100")
# {overlay: ((place, instruction, which register gets the Attack, where the person's data is), ...)}
PAGES = {
    2: ((0x0215E724, "ldrh r2,[r1,#0x34]", "r2", "mov r0,r6"),               # Whole Party
        (0x0215FF00, "ldrh r1,[r3,#0x34]", "r1", "sub r0,r3,#0x3c")),        # Tactics
    4: ((0x02160588, "ldrh r1,[r1,#0x34]", "r1", "sub r0,r1,#0x3c"),),       # Attributes
    13: ((0x02184BCC, "ldrh r0,[r0,#0x34]", "r0", "mov r0,r6"),),            # Skill points
}
SAVED = "r0 r1 r2 r3 r12".split()


def _build(zig, work, source, names):
    folder = work / "off_hand"
    folder.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env.setdefault("ZIG_GLOBAL_CACHE_DIR", str(work / "zig-global"))
    env.setdefault("ZIG_LOCAL_CACHE_DIR", str(work / "zig-local"))

    def run(*args):
        subprocess.run([str(zig), *map(str, args)], check=True, env=env)

    run("cc", "-target", "thumb-freestanding-eabi", "-mcpu=arm946e_s", "-mthumb", "-Oz", "-fno-builtin",
        "-ffreestanding", "-fno-stack-protector", "-fno-unwind-tables", "-fno-asynchronous-unwind-tables",
        "-fno-jump-tables", "-Wall", "-Wextra", "-Werror", "-c", source, "-o", folder / "off_hand.o")
    (folder / "off_hand.ld").write_text("".join(f"{name} = {address:#x};\n" for name, address in names.items()) + f"""SECTIONS {{
  . = {CODE:#x}; .text : {{ KEEP(*(.start)) *(.text .text.*) *(.rodata .rodata.*) . = ALIGN(4); }}
  /DISCARD/ : {{ *(.ARM.*) *(.comment) *(.note*) *(.eh_frame*) }}
}}
""", encoding="utf-8")
    run("ld.lld", "-T", folder / "off_hand.ld", folder / "off_hand.o", "-o", folder / "off_hand.elf")
    run("objcopy", "-O", "binary", "--only-section=.text", folder / "off_hand.elf", folder / "off_hand.bin")
    code = (folder / "off_hand.bin").read_bytes()
    return code, {name: address - 1 for name, address in zip(API, struct.unpack_from(f"<{len(API)}I", code))}   # Thumb


def apply(source, zig, work, mod):
    asm, rom = mod.asm, mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    arm9, ovs = bytearray(rom.arm9), rom.loadArm9Overlays()
    screen = bytes(ovs[two_weapons.SCREEN].data)
    pictures = two_weapons._art()
    assert screen.count(pictures) == 1
    listed = {name: struct.unpack_from("<I", screen, screen.index(pictures) + len(pictures) + 4 * place)[0]
              for name, place in LIST.items()}
    code, to = _build(zig, work, mod.NATIVE / "off_hand.c", {name: listed[name] for name in ("both", "compared")})

    def step(text):
        nonlocal code
        place = CODE + len(code)
        code += asm(text, place)
        return place

    def patch(data, base, at, old, new):
        mod._patch_buf142(data, base, at, asm(old, at), asm(new, at), "off hand")

    here = step(f"push {{r0,r1,r3,lr}}; bl 0x02083e38; pop {{r0,r1}}; blx {to['change']}; pop {{r3,pc}}")
    patch(arm9, 0x02000000, 0x020DD9BC, "bl 0x02083e38", f"bl {here}")
    for number, places in PAGES.items():
        data = bytearray(ovs[number].data)
        for at, old, register, person in places:
            saved = ",".join(name for name in SAVED if name != register)
            result = f"mov {register},r0; " if register != "r0" else ""
            here = step(f"push {{{saved},lr}}; {person}; blx {to['now']}; {result}pop {{{saved},pc}}")
            patch(data, ovs[number].ramAddress, at, old, f"bl {here}")
        ovs[number].data = bytes(data)
        rom.files[ovs[number].fileID] = ovs[number].save(compress=ovs[number].compressed)
    # The last of the steps behind a hit's damage calls second()
    def word(at):
        part, = (base for base, length, _ in _table(arm9)[2] if base <= at < base + length)
        return struct.unpack_from("<I", arm9, at - part + _section(arm9, part))[0]

    def target(at):
        return at + 8 + ((word(at) & 0xFFFFFF ^ 0x800000) - 0x800000) * 4

    at = target(HIT)
    while word(at + 4) >> 25 == 0x7D and word(at + 12) >> 24 == 0xEA:    # blx to one of ours, then on to the next step
        at = target(at + 12)
    second = target(at + 4) + (word(at + 4) >> 23 & 2)
    assert word(at + 4) >> 25 == 0x7D and second == listed["second"] - 1, hex(second)
    base = two_weapons.SOME - _section(arm9, two_weapons.SOME)
    place = bytes(arm9).index(OWN, second - base) + base
    assert place - second < 0x100
    here = step(f"push {{r3,lr}}; blx {to['hits']}; pop {{r3,pc}}")
    # movs r0,r5; movs r1,r6; blx here; movs r1,r0; movs r0,r5; b to the end of it
    new = struct.pack("<HHIHHH", 0x0028, 0x0031, _thumb(place + 4, here), 0x0001, 0x0028, 0xE000 | (len(OWN) - 16) // 2)
    mod._patch_buf142(arm9, base, place, OWN[:len(new)], new, "off hand hits")

    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(ovs)
    assert len(code) <= END - CODE, len(code)
    expand(arm9, CODE, code, 0)
    rom.arm9 = bytes(arm9)
    rom.saveToFile(str(source))
    return len(code), END - CODE
