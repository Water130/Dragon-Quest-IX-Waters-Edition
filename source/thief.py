"""Rebal.+ and Reimagined, for the Thief. A Thief's 15% more for ailments and lowered stats counts for abilities too, like Toxic Dagger, not only for
spells. And Itemised Kill, the Coup de Grace, lets the Thief who used it past all immunities for three rounds, as the first
one to act. See native/thief.c. Instant death stays as it is."""
import os
import struct
import subprocess

import abilities
import scene_guests
from descriptions import LAST, lines, repack
from formats import archive, u32
from modifiers import LOADER, _section
from rebalance import expand

CODE, END = 0x026F7000, 0x026F7800      # Before scene_guests.py, also in what abilities.py keeps free
EXTRA = 0x026E0000, 0x027D0000          # Where the steps of this mod can be

# What the battle's list says about them in Rebal.+ and Reimagined, in the letters of the game. All but English are drafts.
TEXTS, LONGER = "data/prm/actexp.gp2", 0x800        # LONGER like in thief.c
DESCRIPTIONS = {509: {
    "en": "Guarantees an item<,> and the user<1>s ailments ignore immunities for three turns.",
    "fr": "Assure un butin<,> et les alt<'e>rations de l<1>utilisateur ignorent les immunit<'e>s pendant 3 tours.",
    "de": "Sichert Beute<,> und Statuseffekte des Nutzers ignorieren drei Runden lang Immunit<:a>ten.",
    "it": "Assicura un oggetto<,> e le anomalie inflitte dall<1>utente ignorano le immunit<`a> per tre turni.",
    "es": "Asegura un objeto<,> y sus efectos de estado ignoran las inmunidades durante tres turnos."}}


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
    names = ("lift", "back", "used", "first", "count", "stays", "says")
    return code, {name: address - 1 for name, address in zip(names, struct.unpack_from(f"<{len(names)}I", code))}     # Thumb


def _descriptions(table, language):
    """One language's table with these behind the last one. The game looks for a number by halves, so they stay in order."""
    count, size = u32(table) & 4095, u32(table) >> 12
    start = 4 + 8 * count
    assert len(table) == start + size and u32(table, start - 8) < min(DESCRIPTIONS) + LONGER
    texts, new = bytearray(table[start:]), b""
    for number, words in sorted(DESCRIPTIONS.items()):
        assert len(lines(words[language])) <= LAST, (number, language)
        new += struct.pack("<2I", number + LONGER, len(texts))
        texts += words[language].encode("ascii") + b"\0"
    texts += bytes(-len(texts) % 4)
    return struct.pack("<I", count + len(DESCRIPTIONS) | len(texts) << 12) + table[4:start] + new + bytes(texts)


def apply(source, zig, work, mod, asks):
    asm, rom = mod.asm, mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    arm9, ovs = bytearray(rom.arm9), rom.loadArm9Overlays()
    battle, action = bytearray(ovs[0].data), bytearray(ovs[24].data)
    code, to = _build(zig, work, mod.NATIVE / "thief.c", dict(is_rebalanced=asks["is_rebalanced"], turns=abilities.TURNS))
    code += bytes(-len(code) % 4)

    def step(text):
        nonlocal code
        here = CODE + len(code)
        code += asm(text, here)
        return here

    def patch(buffer, overlay, at, old, new):
        mod._patch_buf142(buffer, ovs[overlay].ramAddress, at, asm(old, at), asm(new, at), "thief")

    # Around the game's three places that go by resistances, with r1 as who does it and r2 as the target: an ability's step for
    # its ailment, the look at a spell, and a weapon's own ailment. They read more from the stack, so the way back can't go there.
    for at, old, call, ability in ((0x021EC92C, "blx r12", "blx r12", 1), (0x021EC4E0, "bl 0x02156648", "bl 0x02156648", 0),
                                   (0x021ECF04, "bl 0x021E4C04", "bl 0x021E4C04", 0)):
        here = step(f"""push {{r0-r3,r12,lr}}; mov r0,r1; mov r1,r2; mov r2,#{ability}; blx {to['lift']}; pop {{r0-r3,r12,lr}}
            str lr,[pc,#20]; {call}; push {{r0,r1}}; blx {to['back']}; pop {{r0,r1}}; ldr pc,[pc,#0]; mov r0,r0; .word 0""")
        patch(action, 24, at, old, f"bl {here}")

    # A move that is done, before what abilities.py or a later step put in there
    at = 0x027C8264 - LOADER + _section(arm9, LOADER)
    before = abilities._branch(struct.unpack_from("<I", arm9, at)[0], 0x027C8264, *EXTRA)
    here = step(f"push {{r0-r3,r12,lr}}; mov r0,r1; mov r1,r2; blx {to['used']}; pop {{r0-r3,r12,lr}}; b {before}")
    arm9[at:at + 4] = asm(f"bl {here}", 0x027C8264)

    # The order of a round: Agility times a number from the dice. The one with the highest goes first.
    here = step(f"push {{r3,lr}}; bl 0x0200C7D4; add r1,r7,r9,lsl #1; ldrsh r1,[r1]; blx {to['first']}; pop {{r3,pc}}")
    patch(battle, 0, 0x0215D83C, "bl 0x0200C7D4", f"bl {here}")

    # The end of a round, after the poison, so it still hurts in the last one
    at = 0x0215E7DC
    before = abilities._branch(struct.unpack_from("<I", battle, at - ovs[0].ramAddress)[0], at, *EXTRA)
    here = step(f"push {{r4,lr}}; mov r4,r0; bl {before}; mov r0,r4; blx {to['count']}; pop {{r4,pc}}")
    patch(battle, 0, at, f"bl {before}", f"bl {here}")

    # What a confused enemy does without others around: one more choice outside of the story, running away
    here = step(f"push {{r3,lr}}; blx {to['stays']}; pop {{r3,pc}}")
    patch(battle, 0, 0x0215F760, "bl 0x020A36A4", f"bl {here}")

    # The description in the battle's list
    patch(battle, 0, 0x02179D78, "bl 0x020DD050", f"blx {to['says']}")
    data = rom.getFileByName(TEXTS)
    rom.setFileByName(TEXTS, repack(data, {name: _descriptions(bytes(table), name[7:9]) for name, table in archive(data)[1]}))

    for overlay, data in ((0, battle), (24, action)):
        ovs[overlay].data = bytes(data)
        rom.files[ovs[overlay].fileID] = ovs[overlay].save(compress=ovs[overlay].compressed)
    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(ovs)
    assert len(code) <= END - CODE and END <= scene_guests.CODE, len(code)
    expand(arm9, CODE, code, 0)
    rom.arm9 = bytes(arm9)
    rom.saveToFile(str(source))
    return len(code), END - CODE
