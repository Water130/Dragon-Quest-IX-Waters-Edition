"""Rebal.+ and Reimagined, for the Thief. A Thief's 15% more for ailments and lowered stats counts for abilities too, like Toxic Dagger, not only for
spells. And Itemised Kill, the Coup de Grace, lets the Thief who used it past all immunities for three rounds.
See native/thief.c. Instant death stays as it is.

Victimiser and Persecutter hit with both of two weapons, and twice with a Falcon blade, like Attack. They were two of the
moves that difficulties.py keeps at one hit.

Voice of Experience, the Armamentalist's, is the next build and in the same code. Every Fource of whoever used it is for the whole
party for three rounds."""
import os
import struct
import subprocess

import abilities
import euro152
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
ARMAMENTALIST = {512: {
    "en": "Earns a lot more experience<,> and the user<1>s Fources reach all allies for three turns.",
    "fr": "Rapporte bien plus d<1>exp<'e>rience<,> et ses Forces touchent tous les alli<'e>s pendant 3 tours.",
    "de": "Bringt viel mehr EP<,> und die Kr<:a>fte des Nutzers gelten drei Runden lang f<:u>r alle Verb<:u>ndeten.",
    "it": "D<`a> molta pi<`u> esperienza<,> e le Forze dell<1>utente raggiungono tutti i compagni per tre turni.",
    "es": "Da mucha m<'a>s experiencia<,> y las Fuerzas del usuario llegan a todos los aliados durante tres turnos."}}

# What comes in the battle right after the game's own line for them, in the same two difficulties. English is the owner's, the rest are
# drafts. The window only shows two lines. <AUTO=75> keeps a page for 75 frames and clears it, and without one the last page goes too early.
SAID = "data/prm/actmsg.gp2"
MESSAGES = {911: {
    "en": "<Cap><DEF_ART_ACTOR> calls on the secret arts of thieves!<AUTO=75>For three turns<,> no enemy is immune to "
          "<IF_ACTOR_M>his<IF_ACTOR_F>her<IF_ACTOR_N>its<ENDIF_ACTOR_MFN> ailments.<AUTO=75>",
    "fr": "<Cap><DEF_ART_ACTOR> fait appel aux arts secrets des voleurs<!><AUTO=75>Pendant trois tours<,> aucun ennemi n<1>est immunis<'e> "
          "contre ses alt<'e>rations.<AUTO=75>",
    "de": "<Cap><DEF_ART_ACTOR> greift auf die geheimen K<:u>nste der Diebe zur<:u>ck!<AUTO=75>Drei Runden lang ist kein Feind gegen "
          "<IF_ACTOR_M>seine<IF_ACTOR_F>ihre<IF_ACTOR_N>seine<ENDIF_ACTOR_MFN> Statuseffekte immun.<AUTO=75>",
    "it": "<Cap><DEF_ART_ACTOR> ricorre alle arti segrete dei ladri!<AUTO=75>Per tre turni nessun nemico <`e> immune alle sue anomalie.<AUTO=75>",
    "es": "<^!><Cap><DEF_ART_ACTOR> recurre a las artes secretas de los ladrones!<AUTO=75>Durante tres turnos<,> ning<'u>n enemigo es inmune "
          "a sus efectos de estado.<AUTO=75>"}}
VOICE = {914: {
    "en": "The elements surge around <DEF_ART_ACTOR>!<AUTO=75>For three turns<,> "
          "<IF_ACTOR_M>his<IF_ACTOR_F>her<IF_ACTOR_N>its<ENDIF_ACTOR_MFN> Fources will reach the whole party.<AUTO=75>",
    "fr": "Les <'e>l<'e>ments se d<'e>cha<^i>nent autour "
          "<IF_VOWEL_FR_ACTOR>d<1><ELSE_CONSONANT_FR_ACTOR>de <ENDIF_VOWEL_FR_ACTOR><ACTOR><!><AUTO=75>Pendant trois tours<,> ses Forces "
          "toucheront toute l<1><'e>quipe.<AUTO=75>",
    "de": "Die Elemente toben um <DEF_ART_ACTOR>!<AUTO=75>Drei Runden lang wirken "
          "<IF_ACTOR_M>seine<IF_ACTOR_F>ihre<IF_ACTOR_N>seine<ENDIF_ACTOR_MFN> Kr<:a>fte auf die ganze Gruppe.<AUTO=75>",
    "it": "Gli elementi si scatenano intorno a <DEF_ART_ACTOR>!<AUTO=75>Per tre turni le sue Forze raggiungeranno tutto il gruppo.<AUTO=75>",
    "es": "<^!>Los elementos se arremolinan en torno a <DEF_ART_ACTOR>!<AUTO=75>Durante tres turnos<,> sus Fuerzas llegar<'a>n a todo el "
          "grupo.<AUTO=75>"}}

# The moves of Rebal.+ and Reimagined. A bit says if a move hits again with a second weapon or a Falcon blade: Victimiser and Persecutter
MOVES, BOTH_HANDS, AGAIN = ("data/prm/actdt_b.gp2", "water/b/actdt_b.gp2"), (77, 80), 1 << 20


def _build(zig, work, source, names, armamentalist):
    folder = work / ("armamentalist" if armamentalist else "thief")
    folder.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env.setdefault("ZIG_GLOBAL_CACHE_DIR", str(work / "zig-global"))
    env.setdefault("ZIG_LOCAL_CACHE_DIR", str(work / "zig-local"))

    def run(*args):
        subprocess.run([str(zig), *map(str, args)], check=True, env=env)

    run("cc", "-target", "thumb-freestanding-eabi", "-mcpu=arm946e_s", "-mthumb", "-Oz", "-fno-builtin",
        "-ffreestanding", "-fno-stack-protector", "-fno-unwind-tables", "-fno-asynchronous-unwind-tables",
        "-fno-jump-tables", "-Wall", "-Wextra", "-Werror", *["-DARMAMENTALIST"] * armamentalist,
        "-c", source, "-o", folder / "thief.o")
    (folder / "thief.ld").write_text("".join(f"{name} = {address:#x};\n" for name, address in names.items()) + f"""SECTIONS {{
  . = {CODE:#x}; .text : {{ KEEP(*(.start)) *(.text .text.*) *(.rodata .rodata.*) *(.data .data.*) *(.bss .bss.*) . = ALIGN(4); }}
  /DISCARD/ : {{ *(.ARM.*) *(.comment) *(.note*) *(.eh_frame*) }}
}}
""", encoding="utf-8")
    run("ld.lld", "-T", folder / "thief.ld", folder / "thief.o", "-o", folder / "thief.elf")
    run("objcopy", "-O", "binary", "--only-section=.text", folder / "thief.elf", folder / "thief.bin")
    code = (folder / "thief.bin").read_bytes()
    names = ("lift", "back", "used", "count", "stays", "says", "tells") + ("all",) * armamentalist
    return code, {name: address - 1 for name, address in zip(names, struct.unpack_from(f"<{len(names)}I", code))}     # Thumb


def _descriptions(table, language, added):
    """One language's table with these behind the last one. The game looks for a number by halves, so they stay in order."""
    count, size = u32(table) & 4095, u32(table) >> 12
    start = 4 + 8 * count
    assert len(table) == start + size and u32(table, start - 8) < min(added) + LONGER
    texts, new = bytearray(table[start:]), b""
    for number, words in sorted(added.items()):
        assert len(lines(words[language])) <= LAST, (number, language)
        new += struct.pack("<2I", number + LONGER, len(texts))
        texts += words[language].encode("ascii") + b"\0"
    texts += bytes(-len(texts) % 4)
    return struct.pack("<I", count + len(added) | len(texts) << 12) + table[4:start] + new + bytes(texts)


def _messages(table, language, added):
    """One language's messages of the battle with these"""
    texts = euro152.nat(table)
    assert not texts.keys() & added.keys(), language
    return euro152.pack(texts | {number: words[language] for number, words in added.items()})


def _both_hands(data):
    """An archive of moves, with these two hitting as often as Attack"""
    new = bytearray(data)
    for name, table in archive(data)[1]:
        if "actdt" not in name:
            continue
        start = data.index(table) + 4
        places = [at for at in range(start, start + 60 * (u32(table) & 4095), 60) if u32(data, at + 4) & 4095 in BOTH_HANDS]
        assert len(places) == len(BOTH_HANDS) and not any(u32(data, at + 16) & AGAIN for at in places), name
        for at in places:
            struct.pack_into("<I", new, at + 16, u32(data, at + 16) | AGAIN)
    return bytes(new)


def apply(source, zig, work, mod, asks, armamentalist=False):
    asm, rom = mod.asm, mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    arm9, ovs = bytearray(rom.arm9), rom.loadArm9Overlays()
    battle, action = bytearray(ovs[0].data), bytearray(ovs[24].data)
    code, to = _build(zig, work, mod.NATIVE / "thief.c", dict(is_rebalanced=asks["is_rebalanced"], turns=abilities.TURNS), armamentalist)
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

    # A move that is in the round's list, before poison, the end of a spell and the like add theirs
    here = step(f"push {{r1,lr}}; mov r0,r4; mov r1,r6; blx {to['tells']}; pop {{r1,lr}}; ldrsb r0,[r1,#0x14]; bx lr")
    patch(battle, 0, 0x0215E214, "ldrsb r0,[r1,#0x14]", f"bl {here}")

    # The end of a round, after the poison, so it still hurts in the last one
    at = 0x0215E7DC
    before = abilities._branch(struct.unpack_from("<I", battle, at - ovs[0].ramAddress)[0], at, *EXTRA)
    here = step(f"push {{r4,lr}}; mov r4,r0; bl {before}; mov r0,r4; blx {to['count']}; pop {{r4,pc}}")
    patch(battle, 0, at, f"bl {before}", f"bl {here}")

    # What a confused enemy does without others around: one more choice outside of the story, running away
    here = step(f"push {{r3,lr}}; blx {to['stays']}; pop {{r3,pc}}")
    patch(battle, 0, 0x0215F760, "bl 0x020A36A4", f"bl {here}")

    # Whether a Fource is for the whole party: for its targets, and twice in the menu. Allies on tactics have a fourth one at
    # 0x021FD9A0 for what it's worth to them, and that stays.
    if armamentalist:
        here = step(f"push {{r3,lr}}; blx {to['all']}; pop {{r3,pc}}")
        for at in 0x021541B0, 0x021712F4, 0x02172110:
            patch(battle, 0, at, "bl 0x02083B10", f"bl {here}")

    # The description in the battle's list
    patch(battle, 0, 0x02179D78, "bl 0x020DD050", f"blx {to['says']}")
    data, added = rom.getFileByName(TEXTS), DESCRIPTIONS | (ARMAMENTALIST if armamentalist else {})
    rom.setFileByName(TEXTS, repack(data, {name: _descriptions(bytes(table), name[7:9], added) for name, table in archive(data)[1]}))

    data, added = rom.getFileByName(SAID), MESSAGES | (VOICE if armamentalist else {})
    rom.setFileByName(SAID, euro152.repack(data, {name: _messages(bytes(table), name[7:9], added) for name, table in archive(data)[1]}))

    for name in MOVES:
        rom.setFileByName(name, _both_hands(bytes(rom.getFileByName(name))))

    for overlay, data in ((0, battle), (24, action)):
        ovs[overlay].data = bytes(data)
        rom.files[ovs[overlay].fileID] = ovs[overlay].save(compress=ovs[overlay].compressed)
    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(ovs)
    assert len(code) <= END - CODE and END <= scene_guests.CODE, len(code)
    expand(arm9, CODE, code, 0)
    rom.arm9 = bytes(arm9)
    rom.saveToFile(str(source))
    return len(code), END - CODE
