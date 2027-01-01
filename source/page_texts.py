"""Build 169: the Spells and Abilities pages of Attributes say what the chosen line does and what it costs, like the lists in
battle. The text is under a line at the bottom, the hand chooses with Up and Down or a tap, so these two don't zoom.

The rows are closer together for that, and eight spells fit in a column. A vocation with more of them has a second page, also
with the ones that had no room before. native/page_texts.c does the rest. It's behind the menu's own code, so it's only in
memory while the menu is."""
import os
import struct
import subprocess

import difficulties
import level_ups
import spell_names
from abilities import ABILITIES
from formats import archive, tagged
from rebalance import expand

MENU, WINDOWS, FILE, BASE = 4, 23, "water/qmark.bin", 0x02780000
CODE, END = 0x0217D940, 0x021842A0                  # Behind the menu's code, up to where the next overlay starts
STEPS, STEPS_END = 0x026F8B50, level_ups.END        # These are always in memory and see if the menu is there
OPEN = 0x023D9FFC                                   # 4 is Attributes
API = "turn fill numbers abilities paint icon keys".split()
SCRIPT, MOVES, FOLDERS = "data/menu/status.stb", "actdt_a.gp2 actdt_b.gp2".split(), ("data/prm/", "water/o/", "water/r/", "water/b/")
# The numbers in the menu's script, see traits_page.py: how many spells are in a column, where the second one starts, and for both
# pages where the names are and how far apart. The last one is the height of the line between the columns.
LAYOUT = ((0x1FEC, 10, 8), (0x21E4, 10, 8), (0x2214, 25, 23), (0x2070, 15, 18), (0x2268, 125, 145), (0x20DC, 13, 12), (0x22D4, 13, 12),
          (0x2B1C, 40, 35), (0x2D14, 40, 35), (0x2B7C, 17, 12), (0x2D74, 17, 12), (0x3014, 145, 105))


def _layout(script):
    script = bytearray(script)
    for at, old, new in LAYOUT:
        assert struct.unpack_from("<3I", script, at) == (3, 1, old), hex(at)
        struct.pack_into("<I", script, at + 8, new)
    return bytes(script)


def _records(rom, path):
    """Where every move's record is in one of the game's two files of them, {move: (place, MP)}"""
    data = bytes(rom.getFileByName(path))
    table = next(bytes(part) for name, part in archive(data)[1] if name.endswith("_en.nat"))
    start = data.find(table)
    assert start > 0 and data.find(table, start + 1) < 0, path     # Not compressed
    count, = struct.unpack_from("<I", table)
    rows = {at: struct.unpack_from("<3I", table, at) for at in range(4, 4 + 60 * (count & 0xFFF), 60)}
    return {number & 0xFFF: (start + at, cost & 0xFF) for at, (name, number, cost) in rows.items() if name != 0xFFFFFFFF}, data


def _tables(rom):
    """Which move a spell or a skill is, and where the game's files have its MP. In memory it only has those for the field."""
    spells = {record["values"][0]: record["values"][1] for record in tagged(rom.getFileByName("data/prm/spelltable.bin"))["records"]
              if record["tag"] == 102} | spell_names.ACTIONS
    skills = [{record["values"][0]: record["values"][3] for record in tagged(rom.getFileByName(folder + "skilltable.bin"))["records"]
               if record["tag"] == 102 and record["values"][4] == 1} for folder in FOLDERS[:3]]
    assert all(skills[1].get(skill) == move for skill, move in skills[2].items()) and sorted(spells) == list(range(len(spells)))
    size, lines = max(map(max, skills)) + 1, []
    wanted = set(spells.values()) | {move for table in skills for move in table.values()} | {one.number for one in ABILITIES}
    # Reimagined has its own file of the second kind, and the first one is the same as in Rebal.+
    files = [[_records(rom, (folder if folder != FOLDERS[3] or second else FOLDERS[0]) + name) for folder in FOLDERS]
             for second, name in enumerate(MOVES)]
    for move in sorted(wanted - {0}):
        second = move not in files[0][0][0]
        places = [table.get(move, (0,))[0] for table, _ in files[second]]
        # The code takes the first place that has this move in the file that's open
        for table, data in files[second]:
            if move not in table:
                continue
            first = next(at for at in places if int.from_bytes(data[at + 4:at + 8], "little") & 0xFFF == move)
            assert data[first + 8] == table[move][1], move
        lines.append(f"{{{move},{int(second)},{{{','.join(map(str, places))}}}}},")
    moves = [[table.get(skill, 0) for skill in range(size)] for table in skills[:2]]
    return f"""enum {{SKILLS={size},PLACES={len(FOLDERS)}}};
static const u16 spell_moves[]={{{','.join(str(spells[spell]) for spell in sorted(spells))}}};
static const u16 skill_moves[2][SKILLS]={{{','.join('{' + ','.join(map(str, one)) + '}' for one in moves)}}};
typedef struct {{u16 move,second;u32 at[PLACES];}} place;
static const place costs[]={{{''.join(lines)}{{0}}}};
"""


def _build(zig, work, source, tables, names):
    folder = work / "page_texts"
    folder.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env.setdefault("ZIG_GLOBAL_CACHE_DIR", str(work / "zig-global"))
    env.setdefault("ZIG_LOCAL_CACHE_DIR", str(work / "zig-local"))

    def run(*args):
        subprocess.run([str(zig), *map(str, args)], check=True, env=env)

    (folder / "page_texts.inc").write_text(tables, encoding="utf-8")
    run("cc", "-target", "thumb-freestanding-eabi", "-mcpu=arm946e_s", "-mthumb", "-Oz", "-fno-builtin",
        "-ffreestanding", "-fno-stack-protector", "-fno-unwind-tables", "-fno-asynchronous-unwind-tables",
        "-fno-jump-tables", "-Wall", "-Wextra", "-Werror", "-I", folder, "-c", source, "-o", folder / "page_texts.o")
    (folder / "page_texts.ld").write_text("".join(f"{name} = {address:#x};\n" for name, address in names.items()) + f"""SECTIONS {{
  . = {CODE:#x}; .text : {{ KEEP(*(.start)) *(.text .text.*) *(.rodata .rodata.*) *(.data .data.*) *(.bss .bss.*) . = ALIGN(4); }}
  /DISCARD/ : {{ *(.ARM.*) *(.comment) *(.note*) *(.eh_frame*) }}
}}
""", encoding="utf-8")
    run("ld.lld", "-T", folder / "page_texts.ld", folder / "page_texts.o", "-o", folder / "page_texts.elf")
    run("objcopy", "-O", "binary", "--only-section=.text", folder / "page_texts.elf", folder / "page_texts.bin")
    code = (folder / "page_texts.bin").read_bytes()
    return code, {name: address - 1 for name, address in zip(API, struct.unpack_from(f"<{len(API)}I", code))}   # Thumb


def apply(source, zig, work, mod, asks):
    """After everything that changes the files of the moves: their places are in the code"""
    asm, rom = mod.asm, mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    arm9, file, ovs = bytearray(rom.arm9), bytearray(rom.getFileByName(FILE)), rom.loadArm9Overlays()
    menu, windows = bytearray(ovs[MENU].data), bytearray(ovs[WINDOWS].data)
    code, to = _build(zig, work, mod.NATIVE / "page_texts.c", _tables(rom), dict(spells=level_ups.SPELLS, visit=asks["visit"]))

    def step(text):
        nonlocal code
        place = CODE + len(code)
        code += asm(text, place)
        return place

    def patch(data, base, at, old, new):
        mod._patch_buf142(data, base, at, asm(old, at), asm(new, at), "texts of the pages")

    fill = step(f"mov r0,r4; blx {to['fill']}; mov r9,r0; b 0x02161830")
    icon = step(f"push {{r4,lr}}; mov r2,r5; blx {to['icon']}; pop {{r4,pc}}")
    paint = step(f"push {{r0,r1,r4,lr}}; bl 0x021F8240; pop {{r0,r1}}; blx {to['paint']}; pop {{r4,pc}}")
    keys = step(f"push {{r4,lr}}; mov r2,r11; blx {to['keys']}; pop {{r4,pc}}")
    steps = asm(f"""ldr r2,[pc,#32]; ldr r2,[r2]; cmp r2,#{MENU}; bne 0x02012440; b {keys}
        ldr r12,[pc,#12]; ldr r12,[r12]; cmp r12,#{MENU}; bne 0x021F8240; b {paint}""", STEPS) + struct.pack("<I", OPEN)
    assert len(steps) <= STEPS_END - STEPS
    expand(arm9, STEPS, steps, 0)

    base = ovs[MENU].ramAddress
    for at in (0x021613AC, 0x021614B8):                                         # Left and Right, on the Spells page
        patch(menu, base, at, "bl 0x0215E9DC", f"blx {to['turn']}")
    patch(menu, base, 0x02161798, "b 0x02161828", f"b {fill}")
    patch(menu, base, 0x02161BF0, "bl 0x0215F6F4", f"blx {to['numbers']}")      # The end of both pages
    patch(menu, base, 0x021620D8, "bl 0x0215F6F4", f"blx {to['abilities']}")
    patch(file, BASE, 0x02790684, "bl 0x02790390", f"bl {icon}")                # Which small icon a line has
    patch(windows, ovs[WINDOWS].ramAddress, 0x021F806C, "bl 0x021F8240", f"bl {STEPS + 20}")
    for at in (0x021FC904, 0x021FC970):                                         # Up and Down
        patch(windows, ovs[WINDOWS].ramAddress, at, "bl 0x02012440", f"bl {STEPS}")

    assert base + len(menu) <= CODE and not ovs[MENU].bssSize
    menu += bytes(CODE - base - len(menu)) + code
    assert base + len(menu) <= END, len(code)
    for number, data in ((MENU, menu), (WINDOWS, windows)):
        ovs[number].data = bytes(data)
        ovs[number].ramSize = len(data)
        rom.files[ovs[number].fileID] = ovs[number].save(compress=ovs[number].compressed)
    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(ovs)
    rom.arm9 = bytes(arm9)
    rom.setFileByName(FILE, bytes(file))
    rom.setFileByName(SCRIPT, _layout(rom.getFileByName(SCRIPT)))
    rom.saveToFile(str(source))
    return len(code), END - CODE
