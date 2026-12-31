"""Build 160: what Rebal.+ and Reimagined do, see native/rebalance156.c. This puts that code
in memory that two_weapons.py keeps free, and connects it to the game."""
import os
import struct
import subprocess

from battle_popup import _table
from modifiers import LOADER, SCALING, _section

CODE, END = 0x02705020, 0x02706000          # Behind the second weapons' models
ENEMY_RULE = 0x021F66CC                        # If an enemy may use a move now, and on whom
OLD, CODE_END = 0x027B9D18, 0x027BA3EC      # An old text function that a later build replaced, for two_weapons.py
STEPS, STEPS_END = 0x027B1AF4, 0x027B1EE4   # Where Build 156's new_game.py had a part of its code
RATES = 0x023D2028                          # How much stronger enemies get, from Build 85
LEVELS, GROWTH = 0x023D1000, 0x023D3000     # Two more parts of the ARM9 file with their own address
SHARE = 0x027B16B0                          # Water's healing for a second ally, with the amounts on the stack
API = "rates turns protection spell_list refresh targets damage cover ailment finish raise tier bonus seeds bright place health magic".split()


def expand(arm9, address, code, size):
    """Another block of the ARM9 file that the game copies to its place when it starts: the code, then `size` zeros"""
    params, table, blocks = _table(arm9)
    start, stop = struct.unpack_from("<II", arm9, params)
    assert len(code) % 4 == 0 and all(address + len(code) + size <= base or base + length + bss <= address for base, length, bss in blocks)
    end = table + 12 * len(blocks)
    arm9[end:end] = struct.pack("<3I", address, len(code), size)
    arm9[table:table] = code
    struct.pack_into("<II", arm9, params, start + len(code), stop + len(code) + 12)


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
        "-fno-jump-tables", "-Wall", "-Wextra", "-Werror", "-c", source, "-o", folder / "rebalance.o")
    (folder / "rebalance.ld").write_text(f"""is_rebalanced = {asks['is_rebalanced']:#x};
is_reimagined = {asks['is_reimagined']:#x};
SECTIONS {{
  . = {CODE:#x}; .text : {{ KEEP(*(.start)) *(.text .text.*) *(.rodata .rodata.*) *(.data .data.*) *(.bss .bss.*) . = ALIGN(4); }}
  /DISCARD/ : {{ *(.ARM.*) *(.comment) *(.note*) *(.eh_frame*) }}
}}
""", encoding="utf-8")
    run("ld.lld", "-T", folder / "rebalance.ld", folder / "rebalance.o", "-o", folder / "rebalance.elf")
    run("objcopy", "-O", "binary", "--only-section=.text", folder / "rebalance.elf", folder / "rebalance.bin")
    code = (folder / "rebalance.bin").read_bytes()
    # In the short form of instructions (Thumb)
    return code, {name: address - 1 for name, address in zip(API, struct.unpack_from(f"<{len(API)}I", code))}


def apply(source, zig, work, mod, asks):
    asm, rom = mod.asm, mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    arm9, ovs = bytearray(rom.arm9), rom.loadArm9Overlays()
    fight, attributes, action = (bytearray(ovs[number].data) for number in (0, 4, 24))
    code, to = _build(zig, work, mod.NATIVE / "rebalance156.c", asks)
    bases = {"resident": LOADER, "scaling": SCALING, "levels": LEVELS, "growth": GROWTH}
    parts = {name: (arm9, base - _section(arm9, base)) for name, base in bases.items()}
    parts["main"] = (arm9, 0x02000000)
    parts["fight"], parts["action"] = (fight, ovs[0].ramAddress), (action, ovs[24].ramAddress)
    parts["attributes"] = attributes, ovs[4].ramAddress

    def patch(where, at, old, new):
        """Same number of instructions in and out, and the old ones have to be there."""
        old, new = (part if isinstance(part, bytes) else asm(part, at) for part in (old, new))
        assert len(old) == len(new), hex(at)
        mod._patch_buf142(*parts[where], at, old, new, f"{where} rebalance")

    code += bytes(-len(code) % 4)
    more = {}
    for name, text in {
        "finish": f"push {{r2,r3,r12,lr}}; ldr r2,[r7,r4,lsl #2]; add r3,r10,r4,lsl #2; ldr r3,[r3,#0x7c]; blx {to['finish']}; pop {{r2,r3,r12,pc}}",
        "raise": f"push {{r1-r3,r12,lr}}; ldr r0,[sp,#24]; mov r1,r7; mov r2,r9; blx {to['raise']}; pop {{r1-r3,r12,pc}}",
        "other": f"""push {{r1-r3,r12,lr}}; ldr r1,[pc,#16]; ldr r1,[r1,r9,lsl #2]; blx {to['seeds']}
            pop {{r1-r3,r12,lr}}; b 0x0216062C; .word 0; .word 0x02170854""",
        "bright": f"push {{r0-r3,r12,lr}}; mov r0,#1; blx {to['bright']}; pop {{r0-r3,r12,lr}}; push {{r3-r11,lr}}; b 0x02161518",
        "grey": f"push {{r0,r2,r3,r12,lr}}; mov r0,#0; blx {to['bright']}; pop {{r0,r2,r3,r12,lr}}; ldrb r1,[r0,#2]; bx lr",
        # The skills that raise max. MP, with the Luminary's 268 behind the game's own
        "mana": f".word {80 | 84 << 16}, {101 | 105 << 16}, {261 | 268 << 16}, 0xFFFF",
    }.items():
        more[name] = CODE + len(code)
        code += asm(text, more[name])
    assert len(code) <= END - CODE, len(code)
    at = OLD - parts["resident"][1]
    assert arm9[at:at + 4] == asm("push {r4-r11,lr}", OLD) and arm9[at - 4:at] == struct.pack("<I", 0x0205AC50)

    # Small steps between the game's registers and the code
    small, steps = b"", {}
    for name, text in {
        "rates": f"push {{r0-r3,r12,lr}}; mov r0,r7; mov r2,r5; blx {to['rates']}; mov r7,r0; pop {{r0-r3,r12,pc}}",
        "spells": f"""cmp r5,#3; poplo {{r4-r6,pc}}; mov r4,r0; bl {asks['is_rebalanced']}
            cmp r0,#0; moveq r0,r4; movne r0,#0x3F800000; pop {{r4-r6,pc}}""",
        "turns": f"push {{r1-r3,r12,lr}}; mov r0,r4; mov r1,r5; blx {to['turns']}; pop {{r1-r3,r12,pc}}",
        "protection": f"push {{r1-r3,r12,lr}}; blx {to['protection']}; pop {{r1-r3,r12,pc}}",
        "place": f"push {{r1-r3,r12,lr}}; mov r0,r5; blx {to['place']}; pop {{r1-r3,r12,pc}}",
        "learned": f"push {{r0-r3,r12,lr}}; blx {to['spell_list']}; mov r4,r0; pop {{r0-r3,r12,pc}}",
        "known": f"push {{r1-r3,r12,lr}}; blx {to['spell_list']}; pop {{r1-r3,r12,pc}}",
        "targets": f"push {{r1-r3,r12,lr}}; mov r1,r6; add r2,sp,#0x128; blx {to['targets']}; and fp,r0,#0xff; pop {{r1-r3,r12,pc}}",
        "share": f"""push {{r0-r3,r12,lr}}; bl {asks['is_rebalanced']}; cmp r0,#0; beq done; mov r2,#0xAA00; orr r2,r2,#0xAB
            ldr r0,[sp,#24]; mul r1,r0,r2; lsr r1,r1,#16; str r1,[sp,#24]; ldr r0,[sp,#28]; mul r1,r0,r2; lsr r1,r1,#16; str r1,[sp,#28]
            done: pop {{r0-r3,r12,lr}}; b {SHARE}""",
        "cover": f"push {{r1-r3,r12,lr}}; bl 0x02154C68; mov r1,r8; mov r2,r4; ldr r3,[r10,#0x10]; blx {to['cover']}; pop {{r1-r3,r12,pc}}",
        "ailment": f"push {{r1-r3,r12,lr}}; bl 0x0200C7D4; mov r1,r9; mov r2,r8; blx {to['ailment']}; pop {{r1-r3,r12,pc}}",
    }.items():
        steps[name] = STEPS + len(small)
        small += asm(text, steps[name])
    assert len(small) <= STEPS_END - STEPS, len(small)
    at = STEPS - parts["resident"][1]
    assert not any(arm9[at:STEPS_END - parts["resident"][1]])      # new_game.py empties it
    arm9[at:at + len(small)] = small

    table = struct.pack("<I", RATES)
    assert arm9[0x027B6F50 - parts["resident"][1]:][:4] == table
    patch("resident", 0x027B6EB8, "bl 0x023D2004", f"blx {to['tier']}")
    # The three places that ask if enemies' stats change here, with the enemy's numbers in r5
    patch("scaling", 0x023D28AC, "bl 0x023D2000", f"bl {steps['place']}")
    for at in (0x027B68BC, 0x027B6920):
        patch("resident", at, "mov r0,#0xD2000; orr r0,r0,#0x2300000; blx r0", f"mov r0,r5; blx {to['place']}; mov r0,r0")
    patch("resident", 0x027B6ED8, "ldr r7,[pc,#0x70]; add r7,r7,r1,lsl #1", f"ldr r7,[pc,#0x70]; bl {steps['rates']}")
    patch("resident", 0x027B6AA4, "pop {r4-r6,pc}", f"b {steps['spells']}")
    patch("fight", 0x0215F66C, "mov r0,r4", f"bl {steps['turns']}")
    patch("resident", 0x027B40F8, "mov r0,#92", f"bl {steps['protection']}")

    # The passives
    patch("resident", 0x027C82C4, f"bl {SHARE}", f"bl {steps['share']}")
    patch("action", 0x021EBF4C, "bl 0x02154C68", f"bl {steps['cover']}")
    patch("fight", 0x02156A7C, "bl 0x0200C7D4", f"bl {steps['ailment']}")

    # Water's passives that others replace: a Warrior's 10% less damage, a Gladiator ignoring some Defence, and one more
    # turn for a Minstrel's buffs. To have the last one instead of a second ally, leave out this line and the patch at
    # 0x021EB820 below.
    patch("resident", 0x027B4090, "mov r0,r5", "b 0x027B40D0")
    patch("resident", 0x027B1064, "push {r4-r7,r11,lr}", "bx lr")
    patch("resident", 0x027B1900, "push {r4-r9,r11,lr}", "bx lr")

    # What allies on tactics do
    patch("action", 0x021F9C78, "bl 0x0200B9BC", f"bl {more['finish']}")
    patch("action", 0x021FDDE8, "ldr r0,[sp,#4]", f"bl {more['raise']}")

    # Spells by level, and working out someone's stats again
    patch("levels", 0x023D1CD0, "ldr r4,[pc,#0x40]", f"bl {steps['learned']}")
    patch("growth", 0x023D38C0, "ldr r0,[pc,#0x34]", f"bl {steps['known']}")
    patch("resident", 0x027C6C84, "bl 0x027C1400", f"blx {to['refresh']}")

    # Four passives from the vocations' own skill trees
    patch("attributes", 0x0215ECF0, "bl 0x02083B10", f"blx {to['bonus']}")     # The list of traits
    for place in (0x020483A0, 0x02048488, 0x020DD2D0):     # Lower MP costs: used outside of battles, enough for it, shown and in battle
        patch("main", place, "bl 0x02083B10", f"blx {to['bonus']}")
    patch("fight", 0x02156334, "bl 0x02083B10", f"blx {to['bonus']}")          # Spry in a Crisis
    # Critical spells: the game looked at the skill itself. Now it goes the way of the weapons' critical hits, right behind it.
    patch("main", 0x02085AF0, "ldrb r1,[r5,#0x8F8]; tst r1,#0x80", "mov r6,#103; b 0x02085B58")
    patch("main", 0x02085B70, "bl 0x02083B10", f"blx {to['bonus']}")
    # Max. HP and MP go by the table of the difficulty, not only by a list
    patch("main", 0x020862E4, "bl 0x02083B10", f"blx {to['health']}")
    patch("main", 0x02086350, "bl 0x02083B10", f"blx {to['magic']}")
    patch("main", 0x0208638C, struct.pack("<I", 0x020E8AAE), struct.pack("<I", more["mana"]))
    patch("attributes", 0x02160628, "b 0x023D1D60", f"b {more['other']}")     # The page of another vocation
    patch("attributes", 0x02161514, "push {r3-r11,lr}", f"b {more['bright']}")     # The page of a vocation's spells
    patch("attributes", 0x02161BBC, "ldrb r1,[r0,#2]", f"bl {more['grey']}")

    # Members five and six get their list from the function for monsters, so this is behind both of them.
    patch("action", 0x021EB820, "and fp,r0,#0xff", f"bl {steps['targets']}")
    patch("resident", 0x027C8264, "bl 0x027C0A90", f"blx {to['damage']}")

    for number, data in ((0, fight), (4, attributes), (24, action)):
        ovs[number].data = bytes(data)
        rom.files[ovs[number].fileID] = ovs[number].save(compress=ovs[number].compressed)
    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(ovs)
    expand(arm9, CODE, code, 0)
    rom.arm9 = bytes(arm9)
    rom.saveToFile(str(source))
    return to, OLD, STEPS + len(small)
