"""Build 161: the Carry Over page in the Modifiers menu, for Rebal.+ and Reimagined. Abilities, Stats, Passives and Spells
can each be Permanent or Equipped. Equipped only counts what belongs to someone's two current vocations.

The page itself is in modifiers147.c, and native/vocation_rules161.c does the first three. This makes its table from the
game's skills and connects it to the game. difficulty156.c does the spells.

The Spells row is also there for other things that come with a vocation's level. modifiers.py has the address of equipped()
in written["asks"]["equipped"], and _build below hands it to the C code. It returns a bit for every row on Equipped, 8 for
Spells, and 16 if the rows count at all. So with (equipped() & 24) == 16, Spells is on Permanent, and someone has what comes
with any vocation they have the level in, not only with their two. That's +0x16c + 2 * the vocation in their data."""
import os
import struct
import subprocess

from difficulties import _records
from modifiers import BLOCK_END, _section
from rebalance import expand

# Behind the rows and texts of alchemy_page.py: the page's title, each row with its two choices, what each choice does, and
# what the rows say in a difficulty where they do nothing. English and French are in modifiers147.c. The title is the
# English one until somebody who speaks the language has a better one.
TEXT = {
    "de": ("Carry Over|Talente|Dauerhaft|Aktiv|Werte|Dauerhaft|Aktiv|Passive|Dauerhaft|Aktiv|Zauber|Dauerhaft|Aktiv",
           "Talente durch Talentpunkte bleiben immer.|Talente durch Talentpunkte zählen nur mit ihrer Berufung.|"
           "Werte durch Talentpunkte bleiben immer.|Nur Werte der aktuellen Berufungen zählen.|"
           "Passive bleiben ab 100 Punkten in ihrer Berufung.|Nur Passive der aktuellen Berufungen zählen.|"
           "Zauber bleiben nach einem Berufungswechsel.|Nur Zauber der aktuellen Berufungen zählen.|"
           "Nur für Rebal.+ und Reimag."),
    "it": ("Carry Over|Abilità|Permanenti|Attive|Statistiche|Permanenti|Attive|Passive|Permanenti|Attive|"
           "Incantesimi|Permanenti|Attivi",
           "Le abilità dei punti abilità restano sempre.|Le abilità dei punti abilità contano solo con la loro vocazione.|"
           "Le statistiche dei punti abilità restano sempre.|Contano solo le statistiche delle vocazioni attuali.|"
           "Le passive restano con 100 punti nella loro vocazione.|Contano solo le passive delle vocazioni attuali.|"
           "Gli incantesimi restano dopo un cambio di vocazione.|Contano solo gli incantesimi delle vocazioni attuali.|"
           "Solo per Equil.+ e Reimag."),
    "es": ("Carry Over|Habilidades|Permanentes|Activas|Atributos|Permanentes|Activos|Pasivas|Permanentes|Activas|"
           "Conjuros|Permanentes|Activos",
           "Las habilidades de los puntos de destreza se quedan siempre.|"
           "Las habilidades de los puntos de destreza solo cuentan con su vocación.|"
           "Los atributos de los puntos se quedan siempre.|Solo cuentan los atributos de las vocaciones actuales.|"
           "Las pasivas se quedan con 100 puntos en su vocación.|Solo cuentan las pasivas de las vocaciones actuales.|"
           "Los conjuros se quedan al cambiar de vocación.|Solo cuentan los conjuros de las vocaciones actuales.|"
           "Solo para Equil.+ y Reimag."),
}

CODE, END = BLOCK_END, 0x026F3C00       # The last 2 KB before boss_brain.py's part
TABLE = "data/prm/skilltable.bin"
ABILITY, STAT, PASSIVE = range(3)       # The rows of the page
PASSIVES = {103, 163, 166, 262}         # Critical spells, Dually Deadly, Spry in a Crisis and the Sage's lower MP costs
TREE = 14                               # Vocation 1 has tree 15
KNACK = 254                             # Jack's Knack always counts: it's how people change vocations
API = "counts as_ bright colour".split()
TRAITS = 0x02170DD0                     # The trees of the Traits page, the ones of the Abilities page are in front of it
KNOWN, LEARNED = 0x02083B10, 0x027C6C00  # The game's function for a skill someone has, and Water's step at its start
LEARN = 0x0209A730                      # Someone gets skill points: this asks for what they have really learned


def table(skills):
    """Vocation * 4 + the row for the skills in the vocations' own trees, by number. Scrolls need no points."""
    rows = {values[0]: values for _, values in _records(skills, 102)}
    found = bytearray(max(rows) + 1)
    for skill, (_, tree, points, _, stat, *_) in rows.items():
        if tree > TREE and points and skill != KNACK:
            kind = ABILITY if stat == 1 else PASSIVE if skill in PASSIVES else STAT
            assert kind != STAT or 6 <= stat <= 16, skill
            found[skill] = (tree - TREE) * 4 + kind
    assert sum(value > 0 and value % 4 == PASSIVE for value in found) == len(PASSIVES) and max(found) < 13 * 4
    return bytes(found)


def _build(zig, work, source, equipped, skills):
    folder = work / "b161-vocations"
    folder.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env.setdefault("ZIG_GLOBAL_CACHE_DIR", str(work / "zig-global"))
    env.setdefault("ZIG_LOCAL_CACHE_DIR", str(work / "zig-local"))

    def run(*args):
        subprocess.run([str(zig), *map(str, args)], check=True, env=env)

    run("cc", "-target", "thumb-freestanding-eabi", "-mcpu=arm946e_s", "-mthumb", "-Oz", "-fno-builtin", "-ffreestanding",
        "-fno-stack-protector", "-fno-unwind-tables", "-fno-asynchronous-unwind-tables", "-fno-jump-tables", "-Wall",
        "-Wextra", "-Werror", f"-DSKILLS={len(skills)}", "-c", source, "-o", folder / "rules.o")
    (folder / "rules.ld").write_text(f"""equipped = {equipped:#x};
SECTIONS {{
  . = {CODE:#x}; .text : {{ KEEP(*(.start)) *(.text .text.*) *(.rodata .rodata.*) *(.data .data.*) *(.bss .bss.*) . = ALIGN(4); skills = .; }}
  /DISCARD/ : {{ *(.ARM.*) *(.comment) *(.note*) *(.eh_frame*) }}
}}
""", encoding="utf-8")
    run("ld.lld", "-e", "header", "-T", folder / "rules.ld", folder / "rules.o", "-o", folder / "rules.elf")
    run("objcopy", "-O", "binary", "--only-section=.text", folder / "rules.elf", folder / "rules.bin")
    code = (folder / "rules.bin").read_bytes()
    return code + skills + bytes(-len(skills) % 4), dict(zip(API, struct.unpack_from(f"<{len(API)}I", code)))


def apply(source, zig, work, mod, asks):
    asm, rom = mod.asm, mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    arm9, ovs = bytearray(rom.arm9), rom.loadArm9Overlays()
    alltrades, attributes = (bytearray(ovs[number].data) for number in (3, 4))
    parts = {"main": (arm9, 0x02000000), "alltrades": (alltrades, ovs[3].ramAddress), "attributes": (attributes, ovs[4].ramAddress)}
    code, to = _build(zig, work, mod.NATIVE / "vocation_rules161.c", asks["equipped"], table(bytes(rom.getFileByName(TABLE))))
    to = {name: address - 1 for name, address in to.items()}       # In the short form of instructions (Thumb)
    steps = {}
    for name, text in {
        "known": f"push {{r0-r3,r12,lr}}; blx {to['counts']}; cmp r0,#0; pop {{r0-r3,r12,lr}}; moveq r0,#0; bxeq lr; b {LEARNED}",
        # The page at Alltrades about another vocation, before and after it asks for the stats, and the one in Attributes
        "parchment": f"push {{r1-r3,r12,lr}}; mov r0,r5; blx {to['as_']}; pop {{r1-r3,r12,lr}}; mov r0,#12; smulbb r0,r1,r0; bx lr",
        "drawn": f"push {{r0-r3,r12,lr}}; mov r1,#0; blx {to['as_']}; mov r9,#0; pop {{r0-r3,r12,pc}}",
        "other": f"""push {{r1-r3,r12,lr}}; ldr r1,[pc,#16]; ldr r1,[r1,r9,lsl #2]; blx {to['as_']}
            pop {{r1-r3,r12,lr}}; b 0x0216062C; .word 0; .word 0x02170854""",
        "added": f"push {{r0-r2,r12,lr}}; mov r1,#0; blx {to['as_']}; ldr r3,[r10,#4]; pop {{r0-r2,r12,pc}}",
        # The names on the Abilities and Traits pages, and every line. Jack's Knack can be the only one in its tree that counts
        "tree": f"push {{r0-r3,r12,lr}}; ldr r0,[sp,#28]; mov r1,#7; mov r2,#15; blx {to['colour']}; mov r7,r0; pop {{r0-r3,r12,pc}}",
        "ability": f"""push {{r0,r2-r4,r12,lr}}; ldr r0,[sp,#28]; mov r1,r8; mov r2,r7; blx {to['colour']}; mov r1,r0
            pop {{r0,r2-r4,r12,pc}}""",
        "traits": f"""push {{r2,r3,r12,lr}}; ldr r0,[pc,#24]; add r0,r0,r3; mov r1,#7; mov r2,r7; blx {to['colour']}; mov r7,r0
            cmp r7,#15; pop {{r2,r3,r12,pc}}; .word {TRAITS}""",
        "line": f"""push {{r0,r2-r4,r12,lr}}; ldr r0,[sp,#48]; mov r1,r8; mov r2,r7; blx {to['colour']}; mov r1,r0
            pop {{r0,r2-r4,r12,pc}}""",
        "bright": f"push {{r0-r3,r12,lr}}; mov r0,#1; blx {to['bright']}; pop {{r0-r3,r12,lr}}; push {{r3-r11,lr}}; b 0x02161518",
        "grey": f"push {{r0,r2,r3,r12,lr}}; mov r0,#0; blx {to['bright']}; pop {{r0,r2,r3,r12,lr}}; ldrb r1,[r0,#2]; bx lr",
    }.items():
        steps[name] = CODE + len(code)
        code += asm(text, steps[name])
    assert len(code) <= END - CODE, len(code)
    expand(arm9, CODE, code, 0)

    def patch(where, at, old, new):
        """Same number of instructions in and out, and the old ones have to be there."""
        old, new = asm(old, at), asm(new, at)
        assert len(old) == len(new), hex(at)
        mod._patch_buf142(*parts[where], at, old, new, f"{where} vocations")

    patch("main", KNOWN, f"b {LEARNED}", f"b {steps['known']}")
    patch("main", LEARN, f"bl {KNOWN}", f"bl {LEARNED}")
    patch("alltrades", 0x02153D74, "smulbb r0,r1,r0", f"bl {steps['parchment']}")
    patch("alltrades", 0x02154058, "mov r9,#0", f"bl {steps['drawn']}")
    patch("attributes", 0x02160628, "b 0x023D1D60", f"b {steps['other']}")         # The page of another vocation
    patch("attributes", 0x02160814, "ldr r3,[r10,#4]", f"bl {steps['added']}")
    patch("attributes", 0x0215ECF0, f"bl {KNOWN}", f"bl {LEARNED}")                # Which abilities and traits the pages list
    patch("attributes", 0x02161E40, "mov r7,#15", f"bl {steps['tree']}")
    patch("attributes", 0x02161ED4, "mov r1,r7", f"bl {steps['ability']}")
    patch("attributes", 0x0216230C, "cmp r7,#15", f"bl {steps['traits']}")
    patch("attributes", 0x021624F8, "mov r1,r7", f"bl {steps['line']}")
    patch("attributes", 0x02161514, "push {r3-r11,lr}", f"b {steps['bright']}")    # The page of a vocation's spells
    patch("attributes", 0x02161BBC, "ldrb r1,[r0,#2]", f"bl {steps['grey']}")

    for number, data in ((3, alltrades), (4, attributes)):
        ovs[number].data = bytes(data)
        rom.files[ovs[number].fileID] = ovs[number].save(compress=ovs[number].compressed)
    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(ovs)
    rom.arm9 = bytes(arm9)
    rom.saveToFile(str(source))
    return to["counts"] + 1
