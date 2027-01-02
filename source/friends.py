"""Build 163: the difficulties and the Modifiers count while friends are connected, too. Before this, everything was on
its normal choice there.

Every console works out the whole battle, so everyone plays with the host's difficulty and with the host's choices in all
other rows that change the game. A visitor's own ones come back after the visit, and they stay in their save. What only
changes a player's own screen, like Message Speed, and the two rows for vocations stay everyone's own. See native/friends.c."""
import os
import struct
import subprocess

import abilities
from modifiers import LOADER, _section
from rebalance import expand

CODE, END = 0x026EDC00, 0x026EE000      # In the part of the extra memory that two_weapons.py keeps free. together.py is behind it
API = "talk told let_in joins joined remember count_fighters fighters tick known".split()
MESSAGES = 0x021D7F98                   # What to do with each type of message


def _build(zig, work, source, asks):
    folder = work / "friends"
    folder.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env.setdefault("ZIG_GLOBAL_CACHE_DIR", str(work / "zig-global"))
    env.setdefault("ZIG_LOCAL_CACHE_DIR", str(work / "zig-local"))

    def run(*args):
        subprocess.run([str(zig), *map(str, args)], check=True, env=env)

    run("cc", "-target", "thumb-freestanding-eabi", "-mcpu=arm946e_s", "-mthumb", "-Oz", "-fno-builtin",
        "-ffreestanding", "-fno-stack-protector", "-fno-unwind-tables", "-fno-asynchronous-unwind-tables",
        "-fno-jump-tables", "-Wall", "-Wextra", "-Werror", f"-DSHARED={asks['shared']:#x}u", f"-DTURNS={abilities.TURNS:#x}u",
        f"-DJOINED={abilities.CODE + 4 * len(abilities.API):#x}u",
        "-c", source, "-o", folder / "friends.o")
    (folder / "friends.ld").write_text(f"""visit = {asks['visit']:#x};
SECTIONS {{
  . = {CODE:#x}; .text : {{ KEEP(*(.start)) *(.text .text.*) *(.rodata .rodata.*) *(.data .data.*) *(.bss .bss.*) . = ALIGN(4); }}
  /DISCARD/ : {{ *(.ARM.*) *(.comment) *(.note*) *(.eh_frame*) }}
}}
""", encoding="utf-8")
    run("ld.lld", "-T", folder / "friends.ld", folder / "friends.o", "-o", folder / "friends.elf")
    run("objcopy", "-O", "binary", "--only-section=.text", folder / "friends.elf", folder / "friends.bin")
    code = (folder / "friends.bin").read_bytes()
    return code, dict(zip(API, struct.unpack_from(f"<{len(API)}I", code)))


def apply(source, zig, work, mod, asks):
    """`asks`: what modifiers.py knows, for the rows that are the same for everyone and where a visitor has the host's"""
    assert bin(asks["shared"]).count("1") <= 16             # They go in one message
    asm, rom = mod.asm, mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    arm9, ovs = bytearray(rom.arm9), rom.loadArm9Overlays()
    field = bytearray(ovs[17].data)
    resident = 0x023D6000 - _section(arm9, 0x023D6000)
    code, to = _build(zig, work, mod.NATIVE / "friends.c", asks)
    arm = {name: address - 1 for name, address in to.items()}       # In the short form of instructions (Thumb)
    code += bytes(-len(code) % 4)
    joining = CODE + len(code)
    code += asm(f"""push {{r0-r3}}; mov r0,r8; blx {arm['joins']}; pop {{r0-r3}}; bl 0x021B848C
        mov r0,r10; blx {arm['joined']}; b 0x021CBDC4""", joining)
    counting = CODE + len(code)
    code += asm(f"ldrb r0,[r8,#0x50]; blx {arm['count_fighters']}; b 0x023DAD60", counting)
    word = lambda at: struct.unpack_from("<I", field, at - ovs[17].ramAddress)[0]

    def patch(where, at, old, new):
        old, new = (part if isinstance(part, bytes) else asm(part, at) for part in (old, new))
        assert len(old) == len(new), hex(at)
        data, base = (field, ovs[17].ramAddress) if where == "field" else (arm9, resident)
        mod._patch_buf142(data, base, at, old, new, f"{where} friends")

    patch("field", 0x021951E4, "bl 0x021D48F0", f"blx {arm['talk']}")
    # The map's own step, or modifiers.py's in its place
    step = word(0x0218C6C4)
    assert step >> 24 == 0xEB, hex(step)
    target = 0x0218C6CC + (((step & 0xFFFFFF) ^ 0x800000) - 0x800000) * 4
    ticking = CODE + len(code)
    code += asm(f"push {{r0,lr}}; blx {arm['tick']}; pop {{r0,lr}}; b {target:#x}", ticking)
    patch("field", 0x0218C6C4, struct.pack("<I", step), f"bl {ticking}")
    patch("field", 0x021CBCB4, "bl 0x0205E340", f"blx {arm['let_in']}")
    patch("field", 0x021CBDC0, "bl 0x021B848C", f"b {joining}")
    for number, name in ((0x44, "told"), *((0x45 + part, "remember") for part in range(12)), (0x52, "known")):
        at = MESSAGES + 4 * number
        nothing = word(at)
        assert word(nothing) == 0xE12FFF1E, hex(number)     # The game does nothing with this type
        patch("field", at, struct.pack("<I", nothing), struct.pack("<I", to[name]))
    # How many fight, for the enemies' strength. Everyone's console gets the same list when a battle begins.
    patch("resident", 0x023DAD1C, "bne 0x023DAD60", f"bne {counting}")

    ovs[17].data = bytes(field)
    rom.files[ovs[17].fileID] = ovs[17].save(compress=ovs[17].compressed)
    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(ovs)
    assert len(code) <= END - CODE, len(code)
    expand(arm9, CODE, code, 0)
    rom.arm9 = bytes(arm9)
    rom.saveToFile(str(source))
    return len(code), END - CODE
