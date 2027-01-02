"""Build 162: how bosses in Rebal.+ and Reimagined choose their moves and who they hit, see native/boss_brain156.c for what it does.
This puts that code in its own 4 KB of the extra memory, which two_weapons.py keeps free, and connects it to the game."""
import os
import struct
import subprocess

from modifiers import LOADER, _section
from rebalance import ENEMY_RULE, expand
from two_weapons import BLOCKS, SOME

CODE, END = 0x026F3C00, 0x026F4C00
HEAP = 0x02401000                             # Where the extra memory starts, its size is at 0x023DFDFC
API = "choose chosen next healed first aim".split()


def _build(zig, work, source, asks):
    folder = work / "b156"
    folder.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env.setdefault("ZIG_GLOBAL_CACHE_DIR", str(work / "zig-global"))
    env.setdefault("ZIG_LOCAL_CACHE_DIR", str(work / "zig-local"))

    def run(*args):
        subprocess.run([str(zig), *map(str, args)], check=True, env=env)

    run("cc", "-target", "thumb-freestanding-eabi", "-mcpu=arm946e_s", "-mthumb", "-Oz", "-fno-builtin",
        "-ffreestanding", "-fno-stack-protector", "-fno-unwind-tables", "-fno-asynchronous-unwind-tables",
        "-fno-jump-tables", "-Wall", "-Wextra", "-Werror",
        *["-DBUILD163"] * ("everyone" in asks), "-c", source, "-o", folder / "brain.o")
    (folder / "brain.ld").write_text(f"""is_rebalanced = {asks['is_rebalanced']:#x};
is_reimagined = {asks['is_reimagined']:#x};
everyone = {asks.get('everyone', 0):#x};
SECTIONS {{
  . = {CODE:#x}; .text : {{ KEEP(*(.start)) *(.text .text.*) *(.rodata .rodata.*) *(.data .data.*) *(.bss .bss.*) . = ALIGN(4); }}
  /DISCARD/ : {{ *(.ARM.*) *(.comment) *(.note*) *(.eh_frame*) }}
}}
""", encoding="utf-8")
    run("ld.lld", "-T", folder / "brain.ld", folder / "brain.o", "-o", folder / "brain.elf")
    run("objcopy", "-O", "binary", "--only-section=.text", folder / "brain.elf", folder / "brain.bin")
    code = (folder / "brain.bin").read_bytes()
    # In the short form of instructions (Thumb)
    return code, {name: address - 1 for name, address in zip(API, struct.unpack_from(f"<{len(API)}I", code))}


def apply(source, zig, work, mod, asks):
    asm, rom = mod.asm, mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    arm9, ovs = bytearray(rom.arm9), rom.loadArm9Overlays()
    fight = bytearray(ovs[0].data)
    code, to = _build(zig, work, mod.NATIVE / "boss_brain156.c", asks)
    parts = {name: (arm9, base - _section(arm9, base)) for name, base in {"resident": LOADER, "extra": 0x023D6000}.items()}
    parts["main"], parts["fight"] = (arm9, 0x02000000), (fight, ovs[0].ramAddress)

    def word(where, at):
        data, base = parts[where]
        return struct.unpack_from("<I", data, at - base)[0]

    def patch(where, at, old, new):
        old, new = (part if isinstance(part, bytes) else asm(part, at) for part in (old, new))
        assert len(old) == len(new), hex(at)
        mod._patch_buf142(*parts[where], at, old, new, f"{where} boss brain")

    # What two_weapons.py put in for the second weapon's damage: this goes first and then on to it
    hit = 0x027C8264
    step = word("resident", hit)
    assert step >> 24 == 0xEB, hex(step)
    before = hit + 8 + ((step & 0xFFFFFF ^ 0x800000) - 0x800000) * 4

    # Small steps between the game's registers and the code
    code += bytes(-len(code) % 4)
    steps = {}
    for name, text in {
        "choose": f"""push {{r0-r3,r12,lr}}; blx {to['choose']}; str r0,[sp,#8]; cmp r0,#0; pop {{r0-r3,r12,lr}}
            moveq r0,#0; bxeq lr; b {ENEMY_RULE}""",
        "chosen": f"push {{r1-r3,r12,lr}}; mov r0,r7; ldr r1,[sp,#28]; blx {to['chosen']}; ldr r0,[r7,#0x18]; pop {{r1-r3,r12,pc}}",
        "next": f"push {{r0-r3,r12,lr}}; mov r0,r4; blx {to['next']}; mov r6,#0; pop {{r0-r3,r12,pc}}",
        "healed": f"push {{r0-r3,r12,lr}}; blx {to['healed']}; pop {{r0-r3,r12,lr}}; b {before}",
        "first": f"push {{r0-r3,r12,lr}}; blx {to['first']}; cmp r0,#0; strne r0,[sp]; pop {{r0-r3,r12,lr}}; bxne lr; bx r6",
        "aim": f"""push {{r0-r3,r12,lr}}; mov r0,r8; add r1,sp,#48; add r2,sp,#32; mov r3,r5; blx {to['aim']}
            mov r9,r0; cmp r5,#0; pop {{r0-r3,r12,pc}}""",
    }.items():
        steps[name] = CODE + len(code)
        code += asm(text, steps[name])
    assert len(code) <= END - CODE, len(code)

    patch("main", 0x0208A9B8, "blx r6", f"bl {steps['first']}")
    patch("main", 0x0208A340, f"bl {ENEMY_RULE}", f"bl {steps['choose']}")
    patch("main", 0x0208A350, "ldr r0,[r7,#0x18]", f"bl {steps['chosen']}")
    patch("fight", 0x0215D5F4, "mov r6,#0", f"bl {steps['next']}")
    patch("fight", 0x021550DC, "cmp r5,#0", f"bl {steps['aim']}")
    patch("resident", hit, struct.pack("<I", step), f"bl {steps['healed']}")
    # two_weapons.py ends the game's own part of the extra memory below this
    assert word("extra", 0x023DFDFC) == BLOCKS - HEAP and BLOCKS <= CODE < END <= SOME

    ovs[0].data = bytes(fight)
    rom.files[ovs[0].fileID] = ovs[0].save(compress=ovs[0].compressed)
    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(ovs)
    expand(arm9, CODE, code, 0)
    rom.arm9 = bytes(arm9)
    rom.saveToFile(str(source))
    return len(code), END - CODE
