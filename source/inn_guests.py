"""Build 179: the guests on the inn's upper floors, those the reputation brings (history/reputation58.c) and the base game's own.

Cards: vocations have capitals for women too. In the base game only the men's have them in English, Italian and Spanish, where the
women's words are a list of their own. In French women shared the men's words, now they have their own. Only the card uses them.

Titles: our guests only had five, and women had the men's. Now every second one has their own vocation as their title, like a
player who never chose one, and the others one of sixteen from the list a player can choose from. Women get the word for women, 50
or 100 further on. The base game adds that when a guest arrives, at 0x021722a4. Who has a treasure map is decided before that.

Talk: the game has sixteen ways of speaking, eight for men and eight for women. Our guests only used one of each, and in texts that
depend on it, everyone counted as a woman.

Names: from the ones the game suggests for a new character, which are for men or for women and different in every language. Before,
they were put together from two halves. In an older save, a guest whose name doesn't fit gets a new one, once. Nobody has the same.

In a sentence: capitals in English, as on the card, and small letters in French. The words themselves are also used elsewhere, so
only the guest's own copy changes.

All of this is settled once per guest and stays in the save. See native/inn_guests.c."""
import os
import struct
import subprocess

from euro152 import nat, repack
from formats import archive, tagged
from rebalance import expand

CODE, END = 0x026ED600, 0x026EDB00          # In the part of the extra memory that two_weapons.py keeps free
CAPITAL = END - 40                          # Where word() puts an English title with capitals
FILE, BASE = "water/qmark.bin", 0x02780000  # Where the reputation's code is in memory
ADDED = 0x02784F80                          # There it's done with new guests, whether there were any or not
NAMED, MARKED = 0x02785A38, 0x02785DE0      # A new guest's name, and the mark for guests from an older build
TALK, HEADING = 0x02189FB0, 0x0218799C      # Overlay 8: the title in what a guest says, and above their records
NAMES, LENGTH = 0x027867A4, 9               # The list of 360 names that were put together from two halves
NAME_FILE = "data/bin/menu/str_cm.gp2"      # The names the game suggests for a new character: from 20000 for men, 21000 for women
MEN = {
    "en": "Irving Armin Aidan Amadeus Alonso Alec Edmund Edwin Elliot Oliver Otto Gabriel Giles Gunther Gilbert Clarence "
          "Clement Conrad Solomon Russell Chester Norbert Basil Harold Vincent Fabian Hugh Franz Matthew Ewan Lester Wyatt",
    "fr": "Yves Alphonse Edmond Elliot Otto Gabriel Geoffroy Gilles Robert Gilbert Norbert Henri Maxime Hector Salomon Antoine "
          "Jonas Georges Nicolas Bertrand Alain Basile Vincent Fabien Philippe Samson Julien Matthieu Maurice Erwan Thibault Hercule",
    "de": "Achim Andreas Anton Armin Arnold Axel Benjamin Bernhard Clemens Dominik Egon Emil Erhard Erwin Felix Frieder "
          "Franz Georg Gustav Hartwig Helmut Konrad Lothar Ludwig Matthias Otto Philipp Silas Tobias Ulrich Walther Wolfgang",
    "it": "Marco Matteo Amadeus Alfonso Enrico Oliver Gabriele Gunther Gilberto Roberto Claudio Michele Rupert Alfredo Salomon Giacomo "
          "Davide Livio Diego Domingo Octavion Arnold Vincent Fabian Fabio Cornelio Ioannes Dante Benigno Riccardo Umberto Antonius",
    "es": "Carlos Eduardo Amadeo Alonso Pablo Daniel Otto Gabriel Gunter Gilberto Gerardo Claudio Gregorio Conrado Jaime Bosco "
          "Octavio Diego Domingo Natalio Rodolfo Norberto Haroldo Vicente Felipe Demetrio Fernando Mateo Melchor Rogelio Ladislao Ramiro",
}
LADIES = {
    "en": "Iris Anna Adele Alicia Isabella Valerie Ada Emma Erica Odette Olivia Camilla Gisele Clarissa Chloe Coraline "
          "Colette Jasmine Xenobia Thelma Zoe Daphne Dorothea Natalia Melissa Harriet Beatrice Helga Madeline Meredith Lavinia Rosalind",
    "fr": "Iris Anna Alice Hortense Isabelle Iseult Irma Clara Emma Odette Olivia Clarisse Garance Sarah Sibylle Jasmine "
          "Julie Perrine Thelma Sylvie Nathalie Laura Sophie Adeline Margaux Marielle Marie Lison Muriel Louise Cynthia Virginie",
    "de": "Agnes Alice Angelika Anna Antje Astrid Bettina Caroline Dorothea Elise Emilie Erika Frieda Gerda Gerlinde Gisela "
          "Gretchen Hannah Helene Hedwig Hilde Ingrid Johanna Katrin Lilli Magda Mathilde Miriam Paula Roswitha Sophie Ulrike",
    "it": "Iris Anna Adele Alicia Isabella Irma Valeria Clelia Emma Emiliana Erica Odette Camilla Giselle Edvige Perla "
          "Sabrina Clarissa Gloria Jasmine Diana Daphne Natalia Flora Melissa Velia Beatrice Melania Madalena Mariella Poppea Viviana",
    "es": "Iris Adela Alicia Isabel Aurora Valeria Paloma Emma Emilia Olivia Casandra Camila Astrid Cristina Catalina Carmen "
          "Adriana Dalila Jasmine Esther Severa Irene Teresa Dorotea Natalia Mercedes Herminia Melania Felicia Matilde Rafaela Candela",
}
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


def _names(rom):
    """Five languages, 32 names for men and 32 for women each, every one from the game's own list. Neighbours start differently."""
    lists, out = dict(archive(rom.getFileByName(NAME_FILE))[1]), b""
    for language in MEN:                    # In the order of the game's language numbers, 1 to 5
        suggested = nat(bytes(lists[f"str_cm_{language}.nat"]))
        for first, text in ((20000, MEN[language]), (21000, LADIES[language])):
            names = text.split()
            own = {suggested[number] for number in range(first, first + 101)}
            assert len(set(names)) == len(names) == 32 and set(names) <= own, (language, set(names) - own)
            assert all(name.isascii() and name.isalpha() and len(name) < LENGTH for name in names)
            out += b"".join(names[i * 11 % 32].encode("ascii").ljust(LENGTH, b"\0") for i in range(32))
    return out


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
    (folder / "guests.ld").write_text(f"""names = {NAMES:#x};
capitals = {CAPITAL:#x};
SECTIONS {{
  . = {CODE:#x}; .text : {{ KEEP(*(.start)) *(.text .text.*) *(.rodata .rodata.*) . = ALIGN(4); }}
  /DISCARD/ : {{ *(.ARM.*) *(.comment) *(.note*) *(.eh_frame*) }}
}}
""", encoding="utf-8")
    run("ld.lld", "-T", folder / "guests.ld", folder / "guests.o", "-o", folder / "guests.elf")
    run("objcopy", "-O", "binary", "--only-section=.text", folder / "guests.elf", folder / "guests.bin")
    code = (folder / "guests.bin").read_bytes()
    return code, [address - 1 for address in struct.unpack_from("<3I", code)]   # Thumb


def apply(source, zig, work, mod):
    asm, rom = mod.asm, mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    arm9, ovs = bytearray(rom.arm9), rom.loadArm9Overlays()
    data, inn = bytearray(rom.getFileByName(FILE)), bytearray(ovs[8].data)
    _capitals(rom)
    code, (guests, pick, word) = _build(zig, work, mod.NATIVE / "inn_guests.c")

    def step(text):
        nonlocal code
        place = CODE + len(code)
        code += asm(text, place)
        return place

    def patch(buffer, base, at, old, new, what):
        mod._patch_buf142(buffer, base, at, asm(old, at), asm(new, at), what)

    here = step(f"push {{r0-r3,r12,lr}}; blx {guests}; pop {{r0-r3,r12,lr}}; mov r6,#0; b {ADDED + 4}")
    patch(data, BASE, ADDED, "mov r6,#0", f"b {here}", "the inn's guests")
    # r0 is the guest's place in memory, which is still empty, and r11 is 1 for a woman. [sp,#0x38] has their count.
    here = step(f"push {{r0,lr}}; mov r0,r11; mov r2,#0; blx {pick}; mov r1,r0; pop {{r0,pc}}")
    patch(data, BASE, NAMED + 4, "add r2,r3,r3,lsl #3; add r1,r1,r2", f"ldr r1,[sp,#0x38]; bl {here}", "a guest's name")
    patch(data, BASE, MARKED, "orr r1,r1,#0x1e000000", "orr r1,r1,#0x0e000000", "a new guest's mark")
    assert data[NAMED - BASE:NAMED + 4 - BASE] == asm("ldr r1,[pc,#0x60c]", NAMED)
    assert struct.unpack_from("<I", data, 0x0278604C - BASE)[0] == NAMES and data.count(struct.pack("<I", NAMES)) == 1
    names, at = _names(rom), NAMES - BASE
    assert data[at:at + 9] == b"Alia\0\0\0\0\0" and len(names) <= 360 * LENGTH
    data[at:at + 360 * LENGTH] = names.ljust(360 * LENGTH, b"\0")
    rom.setFileByName(FILE, bytes(data))

    here = step(f"push {{r3,lr}}; ldr r1,[r10,#0xe20]; lsl r1,r1,#2; lsr r1,r1,#21; ldr r2,[r10,#0xe1c]; "
                f"lsl r2,r2,#7; lsr r2,r2,#28; blx {word}; pop {{r3,lr}}; str r0,[sp,#0x10]; bx lr")
    patch(inn, ovs[8].ramAddress, TALK, "str r0,[sp,#0x10]", f"bl {here}", "a guest's title")
    here = step(f"push {{r0,lr}}; mov r0,r7; mov r1,r9; mov r2,#16; blx {word}; mov r2,r0; pop {{r0,pc}}")
    patch(inn, ovs[8].ramAddress, HEADING, "mov r2,r7", f"bl {here}", "a guest's title above the records")
    ovs[8].data = bytes(inn)
    rom.files[ovs[8].fileID] = ovs[8].save(compress=ovs[8].compressed)
    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(ovs)
    assert len(code) <= CAPITAL - CODE, len(code)
    expand(arm9, CODE, code, END - CODE - len(code))
    rom.arm9 = bytes(arm9)
    rom.saveToFile(str(source))
    return len(code), END - CODE
