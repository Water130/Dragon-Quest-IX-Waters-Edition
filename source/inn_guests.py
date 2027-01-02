"""Build 171: the guests on the inn's upper floors, those the reputation brings (history/reputation58.c) and the base game's own.

Cards: vocations have capitals for women too. In the base game only the men's have them in English, Italian and Spanish, where the
women's words are a list of their own. In French women shared the men's words, now they have their own. Only the card uses them.

Titles: our guests only had five, and women had the men's. Now every second one has their own vocation as their title, like a
player who never chose one, and the others one of sixteen from the list a player can choose from. Women get the word for women, 50
or 100 further on. The base game adds that when a guest arrives, at 0x021722a4. Who has a treasure map is decided before that.

Talk: the game has sixteen ways of speaking, eight for men and eight for women. Our guests only used one of each, and in texts that
depend on it, everyone counted as a woman.

All of this is settled once per guest and stays in the save. See native/inn_guests.c."""
import os
import struct
import subprocess

from euro152 import repack
from formats import archive, tagged
from rebalance import expand

CODE, END = 0x026ED600, 0x026EDB00          # In the part of the extra memory that two_weapons.py keeps free
FILE, BASE = "water/qmark.bin", 0x02780000  # Where the reputation's code is in memory
ADDED = 0x02784F80                          # There it's done with new guests, whether there were any or not
WORDS = "data/bin/tlkpcstr.gp2"
WOMEN = 71      # The first of the twelve. The men's are 1 to 12.
CAPITALS = {
    "fr": "Guerri<`e>re,Pr<^e>tresse,Mage,Artiste martiale,Voleuse,Troubadour,Gladiatrice,Armagicienne,Paladine,Sage,Sommit<'e>,Ranger",
    "en": "Warrior,Priest,Mage,Martial Artist,Thief,Minstrel,Gladiator,Armamentalist,Paladin,Sage,Luminary,Ranger",
    "it": "Guerriera,Sacerdotessa,Maga,Lottatrice,Ladra,Clown,Gladiatrice,Maestra d<1>armi,Paladina,Saggia,Artista,Esploratrice",
    "es": "Guerrera,Sacerdotisa,Maga,Experta en artes marciales,Ladrona,Juglaresa,Gladiadora,Armamentalista,Paladina,Sabia,Estrella,Guardabosques",
}


def _capitals(rom):
    data = rom.getFileByName(WORDS)
    files, changed = dict(archive(data)[1]), {}
    for language, words in CAPITALS.items():
        name = f"tlkpcstr_{language}.bin"
        text = bytearray(files[name])
        count, start, length, strings = struct.unpack_from("<4I", text)
        rows = {row["values"][0]: row for row in tagged(text)["records"] if row["tag"] == 103}

        def old(number):
            at = start + rows[number]["values"][1]
            return bytes(text[at:text.index(0, at)]).decode("ascii")

        more = b""
        for number, word in enumerate(words.split(","), WOMEN):
            before = old(number)
            if before not in (word.lower(), old(number - WOMEN + 1)):
                raise ValueError(f"{name} {number}: {before}")
            at = start + rows[number]["values"][1]
            if len(word) == len(before):
                text[at:at + len(word)] = word.encode("ascii")
            else:                                   # In French she shares the man's word
                struct.pack_into("<I", text, rows[number]["offset"] + 8, length + len(more))
                more, strings = more + word.encode("ascii") + b"\0", strings + 1
        text = text[:start + length] + more
        struct.pack_into("<2I", text, 8, length + len(more), strings)
        text += b"\xFF" * (-len(text) % 16)
        after = {row["values"][0]: row["values"][1] for row in tagged(text)["records"] if row["tag"] == 103}
        assert [bytes(text[start + after[n]:text.index(0, start + after[n])]).decode("ascii")
                for n in range(WOMEN, WOMEN + 12)] == words.split(","), language
        changed[name] = bytes(text)
    rom.setFileByName(WORDS, repack(data, changed))


def _build(zig, work, source):
    folder = work / "inn-guests"
    folder.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env.setdefault("ZIG_GLOBAL_CACHE_DIR", str(work / "zig-global"))
    env.setdefault("ZIG_LOCAL_CACHE_DIR", str(work / "zig-local"))

    def run(*args):
        subprocess.run([str(zig), *map(str, args)], check=True, env=env)

    run("cc", "-target", "thumb-freestanding-eabi", "-mcpu=arm946e_s", "-mthumb", "-Oz", "-fno-builtin",
        "-ffreestanding", "-fno-stack-protector", "-fno-unwind-tables", "-fno-asynchronous-unwind-tables",
        "-fno-jump-tables", "-Wall", "-Wextra", "-Werror", "-c", source, "-o", folder / "guests.o")
    (folder / "guests.ld").write_text(f"""SECTIONS {{
  . = {CODE:#x}; .text : {{ KEEP(*(.start)) *(.text .text.*) *(.rodata .rodata.*) . = ALIGN(4); }}
  /DISCARD/ : {{ *(.ARM.*) *(.comment) *(.note*) *(.eh_frame*) }}
}}
""", encoding="utf-8")
    run("ld.lld", "-T", folder / "guests.ld", folder / "guests.o", "-o", folder / "guests.elf")
    run("objcopy", "-O", "binary", "--only-section=.text", folder / "guests.elf", folder / "guests.bin")
    code = (folder / "guests.bin").read_bytes()
    return code, [address - 1 for address in struct.unpack_from("<I", code)]   # Thumb


def apply(source, zig, work, mod):
    asm, rom = mod.asm, mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    arm9 = bytearray(rom.arm9)
    data = bytearray(rom.getFileByName(FILE))
    _capitals(rom)
    code, (guests,) = _build(zig, work, mod.NATIVE / "inn_guests.c")

    def step(text):
        nonlocal code
        place = CODE + len(code)
        code += asm(text, place)
        return place

    def patch(buffer, base, at, old, new, what):
        mod._patch_buf142(buffer, base, at, asm(old, at), asm(new, at), what)

    here = step(f"push {{r0-r3,r12,lr}}; blx {guests}; pop {{r0-r3,r12,lr}}; mov r6,#0; b {ADDED + 4}")
    patch(data, BASE, ADDED, "mov r6,#0", f"b {here}", "the inn's guests")
    rom.setFileByName(FILE, bytes(data))

    assert len(code) <= END - CODE, len(code)
    expand(arm9, CODE, code, 0)
    rom.arm9 = bytes(arm9)
    rom.saveToFile(str(source))
    return len(code), END - CODE
