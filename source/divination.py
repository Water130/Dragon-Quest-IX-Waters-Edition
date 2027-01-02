"""Divination in battle, Reimagined only: it tells what an enemy will do next turn. The enemy picks its moves a round early and
keeps them, see native/divination.c. In battle it's an action of its own, for 4 MP. The one for the field stays as it is.
This puts the code in its own parts of the extra memory and connects it to the battle."""
import os
import struct
import subprocess

import ndspy.narc

import abilities
import ability_looks as looks
import damage_colours
import inn_models
import scene_guests
from boss_brain import HEAP
from euro152 import repack
from formats import archive, u32
from modifiers import _section
from rebalance import expand
from two_weapons import SOME

CODE, END = 0x026F7800, scene_guests.CODE     # Before scene_guests.py, also in what abilities.py keeps free
SECOND, SECOND_END = damage_colours.END, SOME    # Behind damage_colours.py
API = "ended begins turns pick state level known joins sentence".split()
FIELD, NUMBER, LIKE = 208, 971, 577           # The one for the field, the one for battles, and a move that does nothing
RECORD = dict(number=NUMBER, mp=4, side=1, usable=2, reach=abilities.ONE, type=abilities.SKILL, log=482, says=482, done=0)
DESCRIPTIONS = dict(en="Reveals what a single enemy will do next turn.",
                    fr="R<'e>v<`e>le ce qu<1>un seul ennemi fera au prochain tour.",
                    de="Verr<:a>t<,> was ein Feind in der n<:a>chsten Runde tut.",
                    it="Rivela cosa far<`a> un nemico nel prossimo turno.",
                    es="Revela lo que har<'a> un enemigo en el pr<'o>ximo turno.")
# What comes in front of the game's own sentence for the move: for the first turn and the ones after it. Then the word between an
# attack, a move with a name or a spell and who it's for, and what comes behind the sentences where that doesn't fit. Then what
# comes behind "Next turn" when a sentence doesn't begin with the monster's name.
# Last the sentences that are too long for the window's two lines with "Next turn" in front, for at least one of the monsters that
# use them. They come on a page of their own behind it, like the target. The game doesn't show a third line.
PAGE = "<AUTO=30>"
WORDS = dict(en=("Next turn<,> ", "Then ", "", " on", " on", PAGE + "Target: ", ": ", (185, 551, 907)),
             fr=("Au prochain tour<,> ", "Puis ", "", " sur", " sur", PAGE + "Cible<:> ", "<:> ",
                 (154, 185, 239, 271, 300, 305, 309, 397, 398, 411, 414, 551, 584, 907)),
             de=("N<:a>chste Runde: ", "Danach: ", "", " gegen", " auf", PAGE + "Ziel: ", ": ",
                 (11, 17, 18, 46, 48, 154, 185, 190, 228, 239, 271, 280, 283, 300, 305, 307, 312, 313, 329, 358, 386, 388, 392,
                  397, 398, 402, 410, 411, 551, 905, 907, 908)),
             it=("Nel prossimo turno ", "Poi ", "", " su", " su", PAGE + "Bersaglio: ", ": ",
                 (48, 154, 190, 228, 264, 280, 300, 305, 308, 310, 312, 358, 397, 402, 551, 584, 905, 906, 907)),
             es=("En el pr<'o>ximo turno<,> ", "Luego<,> ", " a", " contra", " contra", PAGE + "Objetivo: ", ": ",
                 (11, 44, 46, 154, 185, 207, 228, 239, 300, 302, 303, 305, 306, 309, 313, 358, 398, 408, 551, 907, 908)))


def _steps(numbers):
    """Each as the distance to the one before, in a byte"""
    out, at = "", 0
    for n in numbers:
        while n > at:
            step = min(n - at, 255)
            out, at = out + f"{step},", at + step
    return out


def _build(zig, work, source, asks, language):
    folder = work / "divination"
    folder.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env.setdefault("ZIG_GLOBAL_CACHE_DIR", str(work / "zig-global"))
    env.setdefault("ZIG_LOCAL_CACHE_DIR", str(work / "zig-local"))

    def run(*args):
        subprocess.run([str(zig), *map(str, args)], check=True, env=env)

    rows = (WORDS[one] for one in ("en" if language == "fr" else language, "fr"))
    (folder / "divination.inc").write_text("".join(
        '{{"{}","{}",{{"{}","{}","{}"}},"{}","{}",(const u8[]){{{}0}}}},\n'.format(*row[:7], _steps(row[7]))
        for row in rows), encoding="utf-8")
    run("cc", "-target", "thumb-freestanding-eabi", "-mcpu=arm946e_s", "-mthumb", "-Oz", "-fno-builtin",
        "-ffreestanding", "-fno-stack-protector", "-fno-unwind-tables", "-fno-asynchronous-unwind-tables",
        "-fno-jump-tables", "-Wall", "-Wextra", "-Werror", "-I", folder, "-c", source, "-o", folder / "divination.o")
    (folder / "divination.ld").write_text(f"""is_reimagined = {asks['is_reimagined']:#x};
SECTIONS {{
  . = {CODE:#x}; .text : {{ KEEP(*(.start)) *(.text .text.*) *(.data .data.*) *(.bss .bss.*) . = ALIGN(4); }}
  . = {SECOND:#x}; .second : {{ *(.second) *(.rodata .rodata.*) . = ALIGN(4); }}
  /DISCARD/ : {{ *(.ARM.*) *(.comment) *(.note*) *(.eh_frame*) }}
}}
""", encoding="utf-8")
    run("ld.lld", "-T", folder / "divination.ld", folder / "divination.o", "-o", folder / "divination.elf")
    parts = []
    for name in ("text", "second"):
        run("objcopy", "-O", "binary", f"--only-section=.{name}", folder / "divination.elf", folder / f"{name}.bin")
        part = (folder / f"{name}.bin").read_bytes()
        parts.append(part + bytes(-len(part) % 4))
    code = parts[0]
    # In the short form of instructions (Thumb)
    return parts, {name: address - 1 for name, address in zip(API, struct.unpack_from(f"<{len(API)}I", code))}


def _to(word, at, kind=0xEB):
    """Where a call goes, or a jump"""
    assert word >> 24 == kind, hex(word)
    return at + 8 + ((word & 0xFFFFFF ^ 0x800000) - 0x800000) * 4


def connect(asm, parts, to, word):
    """Both parts of the code, the second one with the small steps, and what goes where: address, old and new. `word` reads
    the battle's code."""
    code = parts[1]
    steps, patches = {}, []

    def step(name, text):
        nonlocal code
        steps[name] = SECOND + len(code)
        code += asm(text, steps[name])

    at = 0x0215D5F4          # What boss_brain.py and abilities.py do when a round begins comes first
    step("begins", f"push {{r3,lr}}; bl {_to(word(at), at)}; push {{r0-r3,r12,lr}}; mov r0,r4; blx {to['begins']}; pop {{r0-r3,r12,lr}}; pop {{r3,pc}}")
    patches.append((0, at, word(at), f"bl {steps['begins']}"))
    patches.append((0, 0x021697D4, "bl 0x0215E6E8", f"blx {to['ended']}"))
    patches.append((0, 0x0215DDB0, "bl 0x0215F57C", f"blx {to['turns']}"))
    patches.append((0, 0x021578D0, "bl 0x02159D94", f"blx {to['level']}"))
    step("pick", f"""push {{r0-r3,r12,lr}}; ldr r12,[sp,#24]; push {{r8,r9,r12,lr}}; blx {to['pick']}; add sp,sp,#16
        cmp r0,#0; strne r0,[sp]; pop {{r0-r3,r12,lr}}; bxne lr; push {{r3-r7,lr}}; b 0x0208A930""")
    patches.append((None, 0x0208A92C, "push {r3-r7,lr}", f"b {steps['pick']}"))
    # A character's battle list, right behind abilities.py's: sp+0x3C2 is the list and r8 how many
    step("known", f"add r11,sp,#0x300; push {{r0-r3,r12,lr}}; add r0,r11,#0xC2; mov r1,r8; blx {to['known']}; pop {{r0-r3,r12,pc}}")
    patches.append((26, 0x021DCB5C, "add r11,sp,#0x300", f"bl {steps['known']}"))
    at = 0x0217C3F0          # Which weapon an ability needs: none, as the one for the field
    step("row", f"sub r12,r1,#{NUMBER & ~255}; cmp r12,#{NUMBER & 255}; moveq r1,#{FIELD}; b {_to(word(at), at)}")
    patches.append((0, at, word(at), f"bl {steps['row']}"))
    # A sentence's text by its number. At sp+0xF4 there are 512 bytes, for sentences with items or a pause of their own.
    step("sentence", f"mov r2,r4; add r3,sp,#0xF4; push {{r12,lr}}; blx {to['sentence']}; pop {{r12,pc}}")
    patches.append((25, 0x021EE1E8, "bl 0x0216FCFC", f"bl {steps['sentence']}"))
    # Only the sentences of a step are loaded, by their numbers. What's above the 10 bits is which pick it's about.
    step("load", "ldr r12,[r0,#0x84]; cmp r1,#1024; lslge r1,r1,#22; lsrge r1,r1,#22; b 0x0216FDFC")
    patches.append((0, 0x0216FDF8, "ldr r12,[r0,#0x84]", f"b {steps['load']}"))
    at = 0x021CBCB4          # friends.py's step on the console that lets somebody in. It sends the message that the others get
    old = word(at, 17)
    assert old >> 25 == 0x7D, hex(old)
    let_in = at + 8 + ((old & 0xFFFFFF ^ 0x800000) - 0x800000) * 4 + (old >> 24 & 1) * 2
    step("lets_in", f"push {{r0-r3,r12,lr}}; blx {to['joins']}; pop {{r0-r3,r12,lr}}; ldr r12,let_in; bx r12; let_in: .word {let_in + 1:#x}")
    patches.append((17, at, old, f"bl {steps['lets_in']}"))
    at = 0x021CBDC0          # And where that message arrives
    step("joins", f"push {{r0-r3,r12,lr}}; blx {to['joins']}; pop {{r0-r3,r12,lr}}; b {_to(word(at, 17), at, 0xEA)}")
    patches.append((17, at, word(at, 17), f"b {steps['joins']}"))
    assert len(parts[0]) <= END - CODE and len(code) <= SECOND_END - SECOND, (len(parts[0]), len(code))
    return [parts[0], code], patches


def _moves(table, field, language):
    """One language of actdt_b with the one for battles behind the others, with the field's name"""
    count, size = u32(table) & 4095, u32(table) >> 12
    start, rows = 4 + 60 * count, abilities._rows(table)
    assert len(table) == start + size and max(rows) < NUMBER
    names = 4 + 60 * (u32(field) & 4095)
    old = abilities._rows(field)[FIELD]
    name = field[names + old[0]:field.index(0, names + old[0]) + 1]
    words = list(rows[LIKE])
    words[0], words[4], words[14] = size, 0x1000000, old[14]
    for part, value in RECORD.items():
        word, bit, width = abilities.PARTS[part]
        words[word] = words[word] & ~((1 << width) - 1 << bit) | value << bit
    texts = table[start:] + name
    texts += bytes(-len(texts) % 4)
    return struct.pack("<I", count + 1 | len(texts) << 12) + table[4:start] + struct.pack("<15I", *words) + texts


def _descriptions(table, language):
    count, size = u32(table) & 4095, u32(table) >> 12
    start = 4 + 8 * count
    assert len(table) == start + size and max(struct.unpack_from(f"<{2 * count}I", table, 4)[::2]) < NUMBER
    texts = table[start:] + DESCRIPTIONS[language].encode("ascii") + b"\0"
    texts += bytes(-len(texts) % 4)
    return struct.pack("<I", count + 1 | len(texts) << 12) + table[4:start] + struct.pack("<2I", NUMBER, size) + texts


def _files(rom):
    field = {name[8:10]: bytes(table) for name, table in archive(rom.getFileByName(abilities.FIELD))[1] if name.startswith("actdt_a_")}
    for file in abilities.FILES:
        data = rom.getFileByName(file)
        rom.setFileByName(file, repack(data, {name: _moves(bytes(table), field[name[8:10]], name[8:10])
                                              for name, table in archive(data)[1] if name.startswith("actdt_b_")}))
    data = rom.getFileByName(abilities.TEXTS)
    rom.setFileByName(abilities.TEXTS, repack(data, {name: _descriptions(bytes(table), name[7:9]) for name, table in archive(data)[1]}))
    scripts = ndspy.narc.NARC(rom.getFileByName(abilities.SCRIPTS))
    assert not scripts.filenames.folders and len(scripts.filenames.files) == len(scripts.files)
    scripts.filenames.files.append(f"sp{NUMBER}.bact")
    scripts.files.append(looks.divination())
    rom.setFileByName(abilities.SCRIPTS, scripts.save())


def apply(source, zig, work, mod, asks, language):
    asm, rom = mod.asm, mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    arm9, ovs = bytearray(rom.arm9), rom.loadArm9Overlays()
    changed = {number: bytearray(ovs[number].data) for number in (0, 17, 25, 26)}
    parts, to = _build(zig, work, mod.NATIVE / "divination.c", asks, language)
    parts, patches = connect(asm, parts, to, lambda at, number=0: u32(changed[number], at - ovs[number].ramAddress))
    for number, at, old, new in patches:
        old = struct.pack("<I", old) if isinstance(old, int) else asm(old, at)
        data, base = (arm9, 0x02000000) if number is None else (changed[number], ovs[number].ramAddress)
        mod._patch_buf142(data, base, at, old, asm(new, at), "Divination")
    _files(rom)
    for number, data in changed.items():
        ovs[number].data = bytes(data)
        rom.files[ovs[number].fileID] = ovs[number].save(compress=ovs[number].compressed)
    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(ovs)
    # inn_models.py ends the game's own part of the extra memory below this
    size, = struct.unpack_from("<I", arm9, _section(arm9, 0x023D6000) + 0x023DFDFC - 0x023D6000)
    assert size == inn_models.CODE - HEAP and inn_models.END <= CODE < END <= SECOND < SECOND_END == SOME, hex(size)
    for address, code in zip((CODE, SECOND), parts):
        expand(arm9, address, code, 0)
    rom.arm9 = bytes(arm9)
    rom.saveToFile(str(source))
    return len(parts[0]), END - CODE, len(parts[1]), SECOND_END - SECOND
