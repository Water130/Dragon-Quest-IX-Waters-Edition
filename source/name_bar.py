"""Build 148: the name bar of a party of five or six, see native/name_bar148.c for the drawing.

There are four copies of that bar: FIELD in overlay 2 for the menu, RAISED in water/qmark.bin for
cards that rise when somebody's HP change, and the small one on the map in overlay 3 and in
water/walk6.bin. All four now send their pictures and sprites through the same code. It lies in
RAISED, which is always loaded, and replaces the old HP and MP bars and the old upload there, so it
takes no new memory."""
import os
import struct
import subprocess

from modifiers import LOADER, _section

QMARK, FIELD, RAISED, SMALL = 0x02780000, 0x0216E3C0, 0x027A9400, 0x02180D40
WALK6 = 0x023B0100                          # The address walk6.bin is made for, it moves when it loads
CARD, CARD_END = RAISED + 0x1300, RAISED + 0x1800
REST, REST_END = RAISED + 0x187C, RAISED + 0x1B00
STUBS, STUBS_END = RAISED + 0x1B24, RAISED + 0x1B80
API = "card148 sprite148 begin148 small_sprite148 small_begin148".split()


def _build(zig, work, source):
    folder = work / "b148"
    folder.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env.setdefault("ZIG_GLOBAL_CACHE_DIR", str(work / "zig-global"))
    env.setdefault("ZIG_LOCAL_CACHE_DIR", str(work / "zig-local"))

    def run(*args):
        subprocess.run([str(zig), *map(str, args)], check=True, env=env)

    # Thumb code, or it wouldn't fit.
    run("cc", "-target", "thumb-freestanding-eabi", "-mcpu=arm946e_s", "-Oz", "-fno-builtin", "-ffreestanding",
        "-fno-stack-protector", "-fno-unwind-tables", "-fno-asynchronous-unwind-tables", "-fno-jump-tables",
        "-Wall", "-Wextra", "-Werror", "-c", source, "-o", folder / "name_bar.o")
    (folder / "name_bar.ld").write_text(f"""
SECTIONS {{
  . = {CARD:#x}; .card : {{ *(.card) . = ALIGN(4); }}
  . = {REST:#x}; .rest : {{ *(.rest) . = ALIGN(4); }}
  .api 0 : {{ {" ".join(f"LONG({name});" for name in API)} }}
  .other 0 : {{ *(.text*) *(.rodata*) *(.data*) *(.bss*) }}
  /DISCARD/ : {{ *(.ARM.*) *(.comment) *(.note*) *(.eh_frame*) }}
}}
""", encoding="utf-8")
    run("ld.lld", "-e", API[0], "-T", folder / "name_bar.ld", folder / "name_bar.o", "-o", folder / "name_bar.elf")
    parts = {}
    for name in ("card", "rest", "api", "other"):
        run("objcopy", "-O", "binary", f"--only-section=.{name}", folder / "name_bar.elf", folder / f"{name}.bin")
        parts[name] = (folder / f"{name}.bin").read_bytes()
    assert not parts["other"]
    return parts["card"], parts["rest"], dict(zip(API, struct.unpack(f"<{len(API)}I", parts["api"])))


def _blx(at, to):
    """A call from ARM to Thumb code."""
    offset = (to & ~1) - at - 8
    return struct.pack("<I", 0xFA000000 | (offset & 2) << 23 | offset >> 2 & 0xFFFFFF)


def apply(source, zig, work, mod):
    asm, rom = mod.asm, mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    arm9, ovs = bytearray(rom.arm9), rom.loadArm9Overlays()
    menu, field = bytearray(ovs[2].data), bytearray(ovs[3].data)
    qmark, walk6 = (bytearray(rom.getFileByName(f"water/{name}.bin")) for name in ("qmark", "walk6"))
    card, rest, to = _build(zig, work, mod.NATIVE / "name_bar148.c")
    where = {"resident": (arm9, LOADER - _section(arm9, LOADER)), "qmark": (qmark, QMARK), "walk6": (walk6, WALK6 - 0x100),
             "menu": (menu, ovs[2].ramAddress), "field": (field, ovs[3].ramAddress)}

    def patch(name, at, old, new):
        """The old instructions have to be there."""
        old, new = (code if isinstance(code, bytes) else asm(code, at) for code in (old, new))
        assert len(old) == len(new), hex(at)
        mod._patch_buf142(*where[name], at, old, new, f"{name} name bar")

    def fill(at, end, code, old=b""):
        assert at + len(code) <= end, f"{at:#x}: {len(code)} bytes"
        patch("qmark", at, old.ljust(len(code), b"\0"), code)

    # The old bars and the old upload go, with the gaps behind them.
    old = bytes(qmark[CARD - QMARK:CARD_END - QMARK])
    assert not any(old[0x74:0x200]) and not any(old[0x29C:])
    for name, base in (("menu", FIELD), ("qmark", RAISED)):
        for at in (base + 0xE50, base + 0xE64):
            patch(name, at, f"bl {base + 0x1300}", "mov r0,r0")
    fill(CARD, CARD_END, card.ljust(CARD_END - CARD, b"\0"), old)
    fill(REST, REST_END, rest)

    stubs = {}
    code = b""
    for name, text in (("big", f"mov r2,#1; ldr r12,[pc]; bx r12; .word {to['card148']}"),
                       ("small", "push {r3,lr}; sub r0,lr,#0x10; mov r0,r0; mov r5,#0; pop {r3,pc}")):
        stubs[name] = STUBS + len(code)
        code += asm(text, stubs[name])
    at = stubs["small"] + 8
    code = code[:at - STUBS] + _blx(at, to["small_begin148"]) + code[at - STUBS + 4:]
    fill(STUBS, STUBS_END, code)

    # The two large ones
    for at, picture, size, saved in ((0x027B2B10, "r7", 0x14, "r4-r11"), (0x027B33D0, "r9", 0x1C, "r4-r11")):
        end = f"mov r0,{picture}; add sp,sp,#{size}; pop {{{saved},lr}}"
        patch("resident", at, f"add r1,r4,#0x1500; {end}; bx r1", f"mov r1,r4; {end}; b {stubs['big']}")
    for at in (0x027B3804, 0x027B3884):
        patch("resident", at, "bl 0x027B2800", _blx(at, to["begin148"]))
    for at in (0x027BA760, 0x027BA7C8):
        patch("resident", at, "bl 0x027B2B30", _blx(at, to["sprite148"]))

    # The two small ones
    for name, base in (("field", SMALL), ("walk6", WALK6)):
        patch(name, base + 0x0C, "mov r5,#0", f"bl {stubs['small']}")
        patch(name, base + 0xD0, "bl 0x0205AC50", _blx(base + 0xD0, to["small_sprite148"]))
        patch(name, base + 0xA00, "push {r4-r11,lr}; sub sp,sp,#4; mov r4,r0; ldr r0,[pc,#0x8c]; ldr r8,[r0]; mov r0,#0x180",
              f"sub r1,pc,#0xa00; sub r1,r1,#8; mov r2,#0; ldr r12,[pc]; bx r12; .word {to['card148']}")
    # walk6.bin lists its calls to other places. The one in the old upload makes room for the new one.
    count, table = struct.unpack_from("<2I", walk6, 0x2C)[0], struct.unpack_from("<I", walk6, 0x28)[0]
    calls = [at for at in range(table, table + 4 * count, 4)
             if struct.unpack_from("<I", walk6, at)[0] == 0x40000000 | 0x100 + 0xA6C]
    assert len(calls) == 1
    struct.pack_into("<I", walk6, calls[0], 0x40000000 | 0x100 + 0x0C)

    for number, data in ((2, menu), (3, field)):
        ovs[number].data = bytes(data)
        rom.files[ovs[number].fileID] = ovs[number].save(compress=ovs[number].compressed)
    rom.setFileByName("water/qmark.bin", bytes(qmark))
    rom.setFileByName("water/walk6.bin", bytes(walk6))
    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(ovs)
    rom.arm9 = bytes(arm9)
    rom.saveToFile(str(source))
    return len(card), len(rest)
