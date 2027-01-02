"""Build 171: the guests on the inn's upper floors, those the reputation brings (history/reputation58.c) and the base game's own.

Cards: vocations have capitals for women too. In the base game only the men's have them in English, Italian and Spanish, where the
women's words are a list of their own. In French women shared the men's words, now they have their own. Only the card uses them."""
import struct

from euro152 import repack
from formats import archive, tagged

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


def apply(source, mod):
    rom = mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    _capitals(rom)
    rom.saveToFile(str(source))
