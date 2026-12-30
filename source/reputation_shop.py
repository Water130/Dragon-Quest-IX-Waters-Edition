"""Build 158: the page of the reputation shop, with the game's own L and R buttons around the category.

The name of the category is written out between L and R, which change it. The page number has the two arrows that the
game puts around a number, and LEFT and RIGHT turn the page. The reputation rank is next to the gold, in the same window.
That window is 16 pixels wider for it, so the windows after it are 128 bytes later in the screen's memory. Under "How
many?" the discount is in brackets to the right of the total. native/reputation_shop158.c draws all of it.

It also fixes five things on that page: the item pictures were missing with four party members, their blue and purple
were orange and grey, the categories were in English in German, Italian and Spanish, "None Held" was cut off in these
languages, and the window at the top named a picture as the window behind it, so the game read an address that doesn't
exist.
"""
import os
from pathlib import Path
import struct
import subprocess

from euro152 import archive, col, repack

# The word in front of the rank, here and in the Reputation box. The original game has a word for this in English, French
# and Italian. German and Spanish are drafts. In the shop the word and the rank have 46 pixels next to a gold of seven
# digits. The box has its own small letters, so another word may need new ones in native/reputation_box158.c.
RANK = {"en": "Rank", "fr": "Rang", "de": "Rang", "it": "Rango", "es": "Rango"}
# The categories, 54 pixels between L and R. The words for German, Italian and Spanish are drafts.
CATEGORIES = {
    "en": ("All", "Items", "Weapons", "Armour", "Accessories"),
    "fr": ("Tous", "Objets", "Armes", "Armures", "Accessoires"),
    "de": ("Alle", "Gegenstände", "Waffen", "Rüstungen", "Zubehör"),
    "it": ("Tutti", "Oggetti", "Armi", "Armature", "Accessori"),
    "es": ("Todos", "Objetos", "Armas", "Armaduras", "Accesorios"),
}
# "None Held" where it's too long for the box. The new words are in the game too, on other pages.
NONE_HELD = {"de": ("Keine im Besitz", "Keine dabei"), "it": ("Non ne possiedi", "Nessuno"), "es": ("No se posee", "No se tiene")}
TEXTS, NONE = "data/menu/str_da10.gp2", 45

DQVC, BASE, END = 4, 0x021536E0, 0x0217C19C     # The shop's overlay. It has room up to 0x021842A0.
LIMIT = 0x021842A0
# The page's layout: where a number is, what it was and what it is now
LAYOUT = {
    0x716C: (11, 13), 0x734C: (11, 13), 0x7334: (20, 18),       # The gold window: width twice, and where it starts
    0x71FC: (75, 91), 0x7268: (73, 89),                         # The coin and the number stay where they were
    0x7074: (2912, 3040),                                       # In the screen's memory: the list,
    0xA668: (15392, 15520), 0xA9E8: (20864, 20992), 0xB038: (22272, 22400),     # and the three under it
}
# The same three with characters 5 and 6: pairs of a place in the layout and a number
PARTY = {0x021748C8: (0xA668, 13472, 13600), 0x021748D0: (0xA9E8, 20160, 20288), 0x021748D8: (0xB038, 21568, 21696)}

# Which windows have item pictures. The list is 30x11 tiles in this shop with six, and 30x13 with four.
MENU_FILE, MENU_BASE, PICTURES = "water/qmark.bin", 0x02780000, 0x0279084C
PICTURES_OLD = """mov r2,#0; cmp r5,#11; beq 0x027908BC; cmp r5,#12; bne 0x027908D0
    ldr r0,[r1]; mov r5,#1; cmp r0,#3; mov r0,#0; bne 0x027908D4; b 0x027908F0"""
PICTURES_NEW = """mov r2,#0; sub r0,r5,#11; cmp r0,#2; bhi 0x027908D0; cmp r0,#1; bne 0x027908BC
    ldr r0,[r1]; cmp r0,#3; bne 0x027908D0; mov r5,#1; b 0x027908F0"""

# The two colours of the item pictures that this page didn't have, blue and purple, normal and dimmed. Only the pictures
# use them here. Orange and grey were in their place, so a slimedrop was orange.
COLOURS_FILE, BLUE, PURPLE = "data/menu/bdqas.gp2", 7, 12
COLOURS = {0x60BC: (0x7F0B, 0x6031), 0x60DC: (0x5E28, 0x6031)}


def build(zig, work, source, start, words, count, places="", number=158):
    """The code for that place in memory, which begins with the addresses of its `count` functions and the words"""
    folder, name = work / "b158", Path(source).stem
    folder.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env.setdefault("ZIG_GLOBAL_CACHE_DIR", str(work / "zig-global"))
    env.setdefault("ZIG_LOCAL_CACHE_DIR", str(work / "zig-local"))

    def run(*args):
        subprocess.run([str(zig), *map(str, args)], check=True, env=env)

    run("cc", "-target", "arm-freestanding-eabi", "-mcpu=arm946e_s", "-marm", "-Os", "-fno-builtin", "-ffreestanding",
        "-fno-stack-protector", "-fno-unwind-tables", "-fno-asynchronous-unwind-tables", "-fno-jump-tables",
        "-fno-sanitize=all", f"-DBUILD={number}", "-Wall", "-Wextra", "-Werror", "-c", source, "-o", folder / f"{name}.o")
    (folder / f"{name}.ld").write_text(f"""SECTIONS {{
  {places}. = {start:#x}; .text : {{ KEEP(*(.start)) words = .; . += {len(words)}; *(.text .text.*) *(.rodata .rodata.*) *(.data .data.*) *(.bss .bss.* COMMON) . = ALIGN(4); }} =0
  /DISCARD/ : {{ *(.ARM.*) *(.comment) *(.note*) *(.eh_frame*) }}
}}
""", encoding="utf-8")
    run("ld.lld", "-e", "words", "-T", folder / f"{name}.ld", folder / f"{name}.o", "-o", folder / f"{name}.elf")
    run("objcopy", "-O", "binary", "--only-section=.text", folder / f"{name}.elf", folder / f"{name}.bin")
    code, at = bytearray((folder / f"{name}.bin").read_bytes()), 4 * count
    entries = struct.unpack_from(f"<{count}I", code)
    assert code[at:at + len(words)] == bytes(len(words)) and not any(entry & 3 for entry in entries)
    code[at:at + len(words)] = words
    return bytes(code), entries


def _none_held(gp2):
    """The shorter words, in the place of the old ones"""
    texts, updates = dict(archive(gp2)[1]), {}
    for language, (old, new) in NONE_HELD.items():
        name = f"str_da10_{language}.bin"
        data = bytearray(texts[name])
        start = struct.unpack_from("<I", data, 4)[0]
        at, = (struct.unpack_from("<I", data, o + 8)[0] for o in range(16, start - 11, 12)
               if struct.unpack_from("<2I", data, o) == (0x01020067, NONE))
        old, new = col([old]), col([new])
        at += start
        assert data[at:at + len(old)] == old and len(new) <= len(old), language
        data[at:at + len(old)] = new.ljust(len(old), b"\0")
        updates[name] = bytes(data)
    return repack(gp2, updates)


def _colours(gp2):
    files = {}
    for name, data in archive(gp2)[1]:
        data = bytearray(data)
        for at, colours in COLOURS.items():
            for ink, colour in zip((BLUE, PURPLE), colours):
                assert struct.unpack_from("<H", data, at + 2 * ink)[0] == {BLUE: 0x031F, PURPLE: 0x5294}[ink], name
                struct.pack_into("<H", data, at + 2 * ink, colour)
        files[name] = bytes(data)
    assert len(files) == 5
    return repack(gp2, files)


def apply(source, zig, work, mod, language):
    asm, rom = mod.asm, mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    ovs = rom.loadArm9Overlays()
    shop, layout = bytearray(ovs[DQVC].data), bytearray(rom.getFileByName("data/menu/auction.stb"))
    assert ovs[DQVC].ramAddress == BASE and len(shop) == END - BASE and not ovs[DQVC].bssSize

    # The game reads the French texts in French and these in any other language.
    words = b"".join(col([word]).ljust(16, b"\0") for l in (language if language != "fr" else "en", "fr")
                     for word in (RANK[l], *CATEGORIES[l]))
    assert len(words) == 2 * 6 * 16
    code, (window, draw, ready, following, previous, total) = build(
        zig, work, mod.NATIVE / "reputation_shop158.c", END, words, 6)
    assert END + len(code) <= LIMIT, len(code)
    shop += code

    def patch(at, old, new):
        mod._patch_buf142(shop, BASE, at, asm(old, at), asm(new, at), "reputation shop")

    patch(0x021750FC, "push {r4-r8,lr}", f"b {window}")
    patch(0x0217C18C, "mov r0,r5; bl 0x02175320", f"mov r0,r5; bl {draw}")
    patch(0x0217C17C, "mov r1,r7; bl 0x02174EB4", f"mov r1,r7; bl {ready}")
    patch(0x021756F8, "push {r11,lr}", f"b {following}")
    patch(0x0217570C, "push {r11,lr}", f"b {previous}")
    patch(0x02159440, "bl 0x02156F6C", f"bl {total}")
    for at, (place, old, new) in PARTY.items():
        mod._patch_buf142(shop, BASE, at, struct.pack("<2I", place, old), struct.pack("<2I", place, new), "reputation shop with six")
    for at, (old, new) in LAYOUT.items():
        mod._patch_buf142(layout, 0, at, struct.pack("<3I", 3, 1, old)[8:], struct.pack("<I", new), "reputation shop layout")

    pictures = bytearray(rom.getFileByName(MENU_FILE))
    old, new = asm(PICTURES_OLD, PICTURES), asm(PICTURES_NEW, PICTURES)
    assert len(old) == len(new)
    mod._patch_buf142(pictures, MENU_BASE, PICTURES, old, new, "item pictures with four")
    rom.setFileByName(MENU_FILE, bytes(pictures))
    rom.setFileByName("data/menu/auction.stb", bytes(layout))
    rom.setFileByName(TEXTS, _none_held(rom.getFileByName(TEXTS)))
    rom.setFileByName(COLOURS_FILE, _colours(rom.getFileByName(COLOURS_FILE)))

    ovs[DQVC].data = bytes(shop)
    ovs[DQVC].ramSize = len(shop)
    rom.files[ovs[DQVC].fileID] = ovs[DQVC].save(compress=ovs[DQVC].compressed)
    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(ovs)
    rom.saveToFile(str(source))
    return len(code)
