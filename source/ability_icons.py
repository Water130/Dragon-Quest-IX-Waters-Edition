"""Build 160: the small icons beside the abilities are the vocation icons without their tile, in the same colours.

They're on the Abilities pages of Attributes, in the list of spells and abilities in the menu and in the one in battle.
The icons beside spells and weapon skills are the ones from before. native/ability_icons160.c draws them."""
import os
import struct
import subprocess
from pathlib import Path

FILE, BASE = "water/qmark.bin", 0x02780000    # Where the file is in memory, while it is
CODE, CODE_END = 0x0278F140, 0x0278FFF0       # Two parts of it that nothing uses
ART, ART_END = 0x027AF040, 0x027AF3F0
PAINT = 0x02790940                            # Draws one of Water's small pictures, see history/actions67.py
# These run at any time, so they're in memory that always stays. They check if the file is there, by its last number.
HOOKS, HOOKS_END = 0x027CBF90, 0x027CC000
LOADED = 0x027AFFFC, 0x64000000
COPY = 0x0204C900                             # Writes a window's tiles to the screen's
LIST, PAGE, FLUSH = 0x0204CC58, 0x0204FC38, 0x020C8300    # Before a list goes to the screen (it's in r10), or a window (r5)
HAND, PICTURE = 0x0204FAD4, 0x0204E1D8        # Draws the grey hand's four parts, each with the game's code for pictures
CHECK = f"ldr ip,={LOADED[0]}; ldr ip,[ip]; cmp ip,#{LOADED[1]}"
HOOK = f"""{CHECK}; beq {CODE + 4}; stmdb sp!,{{lr}}; b {COPY + 4}
    {CHECK}; beq {CODE + 12}; b {PICTURE}
    mov r2,r5; b window; mov r2,r10
    window: {CHECK}; beq {CODE + 8}; b {FLUSH}"""
HAND_AT, PAGE_AT, LIST_AT = 6, 11, 13         # Which instructions of these the calls go to

# White, light grey, grey, dark grey, the bow's string, dark brown, brown, light brown, tan, light blue, blue, navy,
# pale blue, light yellow, yellow, ochre, green, wine red, pink and light pink, as the DS has them
COLOURS = dict(w=0x739C, a=0x6318, b=0x4631, l=0x35AD, s=0x294A, d=0x08AA, e=0x1152, u=0x19B6, k=0x265A, f=0x7EF0,
               g=0x65A6, n=0x40E3, t=0x7F77, h=0x3F9F, j=0x16DC, i=0x09D5, q=0x2228, r=0x2091, m=0x351C, o=0x567F)
INKS = 0, 1, 3, *range(15, 32)                # Their numbers. The others are the text's colours.
# The Ranger's bow is eleven wide. It starts one pixel further left than the others.
ICONS = """
    Warrior     Priest      Mage        Martial-Artist
    ........ww  ....f.....  ....h.....  ....kkk...
    .......wwb  ...fgf....  ...hih....  ..kkkwkkk.
    ......wwb.  ..fgggf...  hhhiiihhh.  kkkwkkkwk.
    .....wwb..  ...fgf....  .hiiiiih..  kwkkekekek
    .u..wwb...  ...fgf....  ..hiiih...  ekekekekue
    .euwwb....  ...fgf....  .hihihih..  ukekueueku
    ..eub.....  ..fgfgf...  .hh.u.hh..  .eueuuwkke
    ..ueu.....  gfgf.fgfg.  ....u.....  .....kuee.
    .u..eu....  fgf...fgf.  ....u.....
    ue........  gfg...gfg.  ....u.....
                            ....u.....

    Thief       Minstrel    Gladiator   Armamentalist
    .......kuu  ....mo....  .ab.ll.ba.  ..jjjhhh..
    ....b.euuk  ....rmo...  abb.ll.bba  .jjjhhhhh.
    ....hjii..  ....rrmo..  abbbllbbba  ijjjhhgghh
    .....hj...  ....r.rmo.  abbbedbbba  iijjhgnngh
    ....hhhj..  ....r..rm.  abb.ed.bba  ieeihgnngg
    ...aba....  ....r..rm.  .ab.ed.ba.  iieeitgnng
    ..aba.....  ....r.rmo.  ....ed....  tieeitffgg
    abba......  .ommr.....  ....ed....  ttiittfffg
                .mrrm.....  ....ed....  .tttttfff.
                .ommo.....  ....ed....  ..tttfff..

    Paladin     Sage        Luminary    Ranger
    ..bbbbbb..  ..qqqqqqqb  ....h.....  .......ww..
    bbbffggbbb  .bbbbbbqqb  ...hih....  .......bw..
    bffffggggb  qqqqqqqqqb  ..hjejh...  ......b..jh
    bffffggggb  qbawabqqqb  jieeeeeij.  .....b..si.
    bffffggggb  qawwwaqqqb  .hieeeih..  ....b..s.i.
    bbfffgggbb  qweeewqqqb  ..heeeh...  ...b..s..i.
    .bfffgggb.  qwwwwwqqqb  ..iejei...  ..b..s...i.
    .bbffggbb.  qawwwaqqqb  .hej.jeh..  wb..s...hj.
    ..bbfgbb..  qbawabqqqb  .jh...hj..  .w.s...hj..
    ...bbbb...  qqqqqqqqb.              ..jiiiij...
                                        ..h........
"""


def icons():
    """The twelve icons in the vocations' order, each a list of rows that are eleven wide."""
    found = []
    for block in ICONS.strip("\n").split("\n\n"):
        names, *rows = (line[4:] for line in block.split("\n"))
        starts = [at for at, letter in enumerate(names) if letter != " " and names[at - 1:at] in ("", " ")]
        for start, end in zip(starts, starts[1:] + [None]):
            icon = [row for row in (line[start:end].strip() for line in rows) if row]
            assert len({len(row) for row in icon}) == 1 and len(icon[0]) in (10, 11) and len(icon) <= 11, names
            found.append([row.rjust(11, ".") for row in icon])
    assert len(found) == 12
    return found


def art():
    """The colours, then where every icon is, its height and how far it's from the old one's top, then the icons: how
    many bytes to the pixels, the numbers of its colours, and the pixels, two a byte."""
    numbers = dict(zip(COLOURS, INKS, strict=True))
    colours, table, data = [0] * 32, b"", b""
    for letter, number in numbers.items():
        colours[number] = COLOURS[letter]
    for rows in icons():
        used = sorted(set("".join(rows)) - {"."})
        table += struct.pack("<HBb", 64 + 12 * 4 + len(data), len(rows), (10 - len(rows)) // 2)
        data += bytes([len(used) + 1, *(numbers[letter] for letter in used)])
        for row in rows:
            dots = [used.index(letter) + 1 if letter != "." else 0 for letter in row] + [0]
            data += bytes(a | b << 4 for a, b in zip(dots[::2], dots[1::2]))
    return struct.pack("<32H", *colours) + table + data


def compile_code(zig, work):
    folder = work / "ability_icons"
    folder.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env.setdefault("ZIG_GLOBAL_CACHE_DIR", str(work / "zig-global"))
    env.setdefault("ZIG_LOCAL_CACHE_DIR", str(work / "zig-local"))

    def run(*args):
        subprocess.run([str(zig), *map(str, args)], check=True, env=env)

    source = Path(__file__).parent / "native" / "ability_icons160.c"
    run("cc", "-target", "thumb-freestanding-eabi", "-mcpu=arm946e_s", "-mthumb", "-Oz", "-fno-builtin", "-ffreestanding",
        "-fno-stack-protector", "-fno-unwind-tables", "-fno-asynchronous-unwind-tables", "-fno-jump-tables",
        "-Wall", "-Wextra", "-Werror", f"-DART_AT={ART:#x}", "-c", source, "-o", folder / "code.o")
    (folder / "code.ld").write_text(f"""old_painter = {PAINT + 4:#x}; game_painter = {PICTURE:#x}; game_flush = {FLUSH:#x}; game_copy_rest = {COPY + 4:#x};
SECTIONS {{
  . = {CODE:#x}; .text : {{ KEEP(*(.start)) *(.text .text.*) *(.rodata .rodata.*) . = ALIGN(4); }}
  .bss (NOLOAD) : {{ *(.bss .bss.*) . = ALIGN(4); }}
  ASSERT(. <= {CODE_END:#x}, "The code for the ability icons is too long")
  /DISCARD/ : {{ *(.ARM.*) *(.comment) *(.note*) *(.eh_frame*) }}
}}
""", encoding="utf-8")
    run("ld.lld", "-e", hex(CODE), "-T", folder / "code.ld", folder / "code.o", "-o", folder / "code.elf")
    run("objcopy", "-O", "binary", "--only-section=.text", folder / "code.elf", folder / "code.bin")
    return (folder / "code.bin").read_bytes()


def apply(path, zig, work, mod):
    rom = mod.ndspy.rom.NintendoDSRom.fromFile(str(path))
    arm9, data = bytearray(rom.arm9), bytearray(rom.getFileByName(FILE))
    resident = mod.AUTOLOAD7_BASE142 - mod._al7_file_off(arm9)[0]
    hooks = mod.asm(HOOK, HOOKS)
    for part, base, at, end, new in ((data, BASE, CODE, CODE_END, compile_code(zig, work)), (data, BASE, ART, ART_END, art()),
                                     (arm9, resident, HOOKS, HOOKS_END, hooks)):
        assert len(new) <= end - at and not any(part[at - base:end - base]), hex(at)
        part[at - base:at - base + len(new)] = new
    for part, base, at, old, new, name in (
            (data, BASE, PAINT, "push {r4-r11,lr}", f"b {CODE}", "small pictures"),
            (arm9, 0x02000000, COPY, "stmdb sp!,{lr}", f"b {HOOKS}", "a window's tiles"),
            (arm9, 0x02000000, LIST, f"bl {FLUSH}", f"bl {HOOKS + 4 * LIST_AT}", "a list that's been drawn"),
            (arm9, 0x02000000, PAGE, f"bl {FLUSH}", f"bl {HOOKS + 4 * PAGE_AT}", "a window that's been drawn"),
            (arm9, 0x02000000, HAND, f"bl {PICTURE}", f"bl {HOOKS + 4 * HAND_AT}", "the grey hand")):
        mod._patch_buf142(part, base, at, mod.asm(old, at), mod.asm(new, at), name)
    rom.arm9 = bytes(arm9)
    rom.setFileByName(FILE, bytes(data))
    rom.saveToFile(str(path))
