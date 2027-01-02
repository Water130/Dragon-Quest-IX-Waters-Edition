"""Build 162: the twelve vocation abilities of Reimagined, one each. Every ability is an action of its own at the end of the
game's list, with a name, a description and a script for its animation, all under the same number. native/abilities.c says who
has it, in its own part of the extra memory."""
import os
import re
import struct
import subprocess
import unicodedata

import ndspy.narc

import ability_looks as looks
import battle_icons
import vocation_rules
from boss_brain import HEAP
from descriptions import last_line, width
from difficulties import TREES
from euro152 import repack
from formats import archive, u32
from modifiers import LOADER, _section
from rebalance import expand
from spell_icons import COUNT, NAMES, START, checksum
from two_weapons import BLOCKS, SOME

CODE, END = 0x026F4C00, 0x026F8B80
TURNS, TURNS_END = END, 0x026F8C00           # How many turns are left and what was used, see abilities.c
FILES = ("data/prm/actdt_b.gp2", "water/b/actdt_b.gp2")
FIELD = "data/prm/actdt_a.gp2"                # The moves that also work outside battle
SCRIPTS, SPELLS, OTHERS = "data/skill/actskl.nsarc", "data/skill/actspl.nsarc", "data/bin/actdef.nsarc"
TEXTS, LANGUAGES = "data/prm/actexp.gp2", ("en", "de", "fr", "it", "es")
# The lists' little pictures, by name. 0 to 11 are the vocations'. The names start a bit earlier than in Build 160, because a game
# in another language has them in three: English, French and its own. Nothing else is in those 80 bytes.
PICTURES, PICTURES_START, PICTURES_END = "water/qmark.bin", 0x027911B0, 0x02791800
POOL, POOLS = 0x30000, (0x021D66D0, 0x021D6718, 0x021D6790)
API = """add row gain hit ripple heal number round fallen over casts reading bright frame after stance breath trap count tokens judge
         early page caption colour""".split()    # From Build 163 on "joined" comes after these

# The parts of a record: word, lowest bit and how many. There are three chances in percent with seven bits each: an enemy's,
# a member's and the highest.
PARTS = {"number": (1, 0, 12), "least": (1, 12, 10), "most": (1, 22, 10), "mp": (2, 0, 8), "side": (2, 8, 2), "usable": (2, 10, 2), "amount": (2, 14, 8), "element": (2, 22, 5),
         "tactics": (2, 27, 1), "flags": (4, 0, 32), "chance": (5, 0, 21), "reach": (5, 28, 4), "effect": (6, 0, 5),
         "kind": (6, 5, 7), "type": (6, 12, 4), "form": (6, 18, 9), "resistance": (6, 27, 5), "cap": (7, 0, 14),
         "hits": (7, 14, 5), "roll": (6, 16, 2), "log": (8, 0, 10), "says": (8, 10, 10), "done": (8, 20, 10), "first": (11, 0, 32), "extra": (12, 0, 32)}
GAINED = 128                                  # From here on the level-up page's spells are places in the list below
LIST = 103                                    # Pixels for a name in the battle list
USES = 11                                     # "<ACTOR> uses <ACTION>."
SELF, ONE, ALL, SKILL, CHANCE = 1, 2, 3, 1, 1 # Values of reach, type and roll
ALLIES, FIRST = 2, 0x28000                    # Values of side, and of first: before everybody else, like Whipping Boy


class Ability:
    """A changed copy of the action `base`. Without a name it has that one's, in every language. The animation is a changed
    copy of the script of `like`, or of `base`."""
    def __init__(self, number, vocation, level, name, text, numbers, base, like=None, look=None, **changes):
        self.number, self.vocation, self.level, self.name, self.text, self.numbers = number, vocation, level, name, text, numbers
        self.base, self.like, self.look, self.changes = base, like or base, look, changes
        assert number == 955 + vocation


# How much Soothing Song heals: a record of its own with its number, how far it can be off, and the HP for the least and the most
# Magical Mending. The flag 0x8000 makes a move go by that, `least` and `most` are from where to where, all like H-Pathy.
SONG = 143, 10, 45, 150

# The numbers of the vocations: Warrior 1, Priest, Mage, Martial Artist, Thief, Minstrel, Gladiator, Armamentalist, Paladin,
# Sage, Luminary, Ranger 12
ABILITIES = [
    Ability(956, 1, 10, "Cop Out", "Has a chance to reflect physical attacks onto an enemy.", "60<%> chance<,> 1 turn", 189, 138, looks.cop_out,
            mp=3, side=ALLIES, reach=SELF, first=FIRST, log=USES, says=USES, done=584),
    Ability(957, 2, 11, "Reheal", "Restores some of a single ally<1>s HP every turn.", "10-49 HP (Lv)<,> 5 turns", 188, 30, looks.reheal,
            mp=5, reach=ONE, log=USES, says=USES),
    Ability(958, 3, 17, None, "Drains a single enemy<1>s MP. Works 3 times per enemy.", "5-12 MP (Lv)", 469, look=looks.drain_magic,
            type=SKILL, tactics=1, log=USES, says=USES),
    Ability(959, 4, 19, "Ripple of Disruption", "Cancels everything that raises a single enemy<1>s attributes.", None, 189,
            look=looks.ripple, mp=4, reach=ONE, log=USES, says=USES, done=0),
    Ability(960, 5, 13, "Rubblerouser", "Lays an earth trap that hurts a single enemy every time it acts.", "18-104 dmg (Lv)<,> 3 turns",
            189, 119, looks.rubblerouser, mp=5, reach=ONE, log=USES, says=USES, done=0),
    Ability(961, 6, 15, "Soothing Song", "A gentle song that heals the whole party.", "Heals 45-150 HP (M. Mend)", 108,
            mp=8, amount=SONG[0], flags=0x0100A002, least=80, most=500, log=USES, says=USES, done=442),    # 442: "<TARGET> is healed by the soothing song.", from the base game
    Ability(962, 7, 16, "Multislice", "Strikes all enemies<,> the first one the hardest.", "Atk <x>1.0-0.5", 121,
            look=looks.multislice, mp=5, flags=0x01003A78),     # The flags without a boomerang's
    Ability(963, 8, 20, "Fource Break", "Lowers an enemy<1>s resistance to every element by up to 20<%>.", "Atk <x>1.0<,> 3 turns", 101,
            look=looks.fource_break, mp=10, effect=0),
    Ability(964, 9, 18, None, "Tears the air away from around all enemies.", "32-150 dmg (Lv)", 300, 121, looks.thin_air,
            mp=8, tactics=1, log=292),
    Ability(965, 10, 14, "Absorb Magic", "Absorbs MP from enemy spells that hit the user.", "50<%> of MP cost<,> 3 turns", 189, 156,
            mp=6, side=ALLIES, reach=SELF, log=USES, says=USES, done=206),
    Ability(966, 11, 42, "Song of Salvation", "Gives every fallen ally a chance to rise. Once per battle.", "50<%> chance<,> 50<%> HP",
            39, 108, looks.salvation, mp=36, type=SKILL, usable=2, reach=ALL, roll=CHANCE, chance=50 * 0x4081, log=USES, says=USES),
    Ability(967, 12, 15, "Backdraft", "Sends the next breath attack on a single ally straight back.", "1 breath<,> 3 turns", 189, 104,
            looks.backdraft, mp=8, side=ALLIES, reach=ONE, log=USES, says=USES, done=19),
]
# Drafts in the other languages: name, description and blue line, in the words of the game's own descriptions. Two names are
# the game's, eight are from other Dragon Quest games, and those of 963 and 966 are drafts too.
TRANSLATED = {
    956: dict(
        fr=("Patate chaude", "Renvoie parfois les attaques physiques sur un ennemi.", "Réussite 60%, 1 tour"),
        de=("Drückeberger", "Schickt physische Angriffe manchmal auf einen Feind zurück.", "60% Chance, 1 Runde"),
        it=("Cessione cortese", "A volte rimanda gli attacchi fisici contro un nemico.", "60% prob., 1 turno"),
        es=("Reflejo azaroso", "A veces devuelve los ataques físicos a un enemigo.", "60% prob., 1 turno")),
    957: dict(
        fr=("Soins réguliers", "Restaure une partie des PV d'un seul allié à chaque tour.", "10-49 PV (Niv), 5 tours"),
        de=("Wiederholungsheilen", "Stellt bei einem Verbündeten jede Runde einige LP wieder her.", "+10-49 LP (St.), 5 Runden"),
        it=("Cura perpetua", "Fa recuperare un po' di PV a un solo alleato a ogni turno.", "+10-49 PV (Liv.), 5 turni"),
        es=("Resanación", "Restablece parte de los PV de un solo aliado en cada turno.", "+10-49 PV (Nv.), 5 turnos")),
    958: dict(
        fr=(None, "Vole quelques PM à un seul ennemi. Fonctionne 3 fois par ennemi.", "5-12 PM (Niv)"),
        de=(None, "Raubt einem Feind ein paar MP. Wirkt dreimal pro Feind.", "5-12 MP (St.)"),
        it=(None, "Sottrae un po' di PM a un nemico. Funziona 3 volte per nemico.", "5-12 PM (Liv.)"),
        es=(None, "Roba PM a un solo enemigo. Funciona 3 veces por enemigo.", "5-12 PM (Nv.)")),
    959: dict(
        fr=("Vague déstabilisatrice", "Neutralise ce qui augmente les caractéristiques d'un seul ennemi.", None),
        de=("Störwoge", "Entfernt alles, was die Attribute eines Feindes erhöht.", None),
        it=("Increspatura", "Rimuove tutto ciò che potenzia le caratteristiche di un nemico.", None),
        es=("Onda disruptiva", "Elimina todo lo que aumenta los atributos de un solo enemigo.", None)),
    960: dict(
        fr=("Cascaillasse", "Pose un piège de terre qui blesse un seul ennemi chaque fois qu'il agit.", "18-104 dég. (Niv), 3 tours"),
        de=("Steiniger Springbrunnen", "Eine Falle aus Erde schadet einem Feind jedes Mal, wenn er handelt.",
            "18-104 Sch. (St.), 3 Runden"),
        it=("Nasciroccia", "Una trappola di terra che infligge danni a un nemico ogni volta che agisce.", "18-104 danni (Liv.), 3 turni"),
        es=("Brotapiedras", "Una trampa de tierra que daña a un solo enemigo cada vez que actúa.", "18-104 daño (Nv.), 3 turnos")),
    961: dict(
        fr=("Guéritournelle", "Chanson apaisante qui soigne toute l'équipe.", "Redonne 45-150 PV (Soins)"),
        de=("Heilende Hymne", "Ein linderndes Lied, das die ganze Gruppe heilt.", "+45-150 LP (Heil.)"),
        it=("Canzoncina salutare", "Una soave melodia che cura tutto il gruppo.", "+45-150 PV (Cura)"),
        es=("Soniquete sanador", "Un canto apaciguador que cura a todo el grupo.", "+45-150 PV (Cura)")),
    962: dict(
        fr=("Multicoupe", "Frappe tous les ennemis, le premier plus fort que les autres.", "Atq ×1.0-0.5"),
        de=("Multischlitzer", "Trifft alle Feinde, den ersten am stärksten.", "Ang. ×1.0-0.5"),
        it=("Multifendente", "Colpisce tutti i nemici, il primo con più forza.", "Att. ×1.0-0.5"),
        es=("Multicorte", "Golpea a todos los enemigos, al primero con más fuerza.", "Atq. ×1.0-0.5")),
    963: dict(
        fr=("Brise-force", "Réduit de 20% au plus la résistance d'un ennemi à tous les éléments.", "Atq ×1.0, 3 tours"),
        de=("Kraftbruch", "Senkt die Resistenz eines Feindes gegen alle Elemente um bis zu 20%.", "Ang. ×1.0, 3 Runden"),
        it=("Rompiforza", "Riduce di un massimo del 20% la resistenza di un nemico a ogni elemento.", "Att. ×1.0, 3 turni"),
        es=("Rompefuerza", "Reduce hasta un 20% la resistencia de un enemigo a todos los elementos.", "Atq. ×1.0, 3 turnos")),
    964: dict(
        fr=(None, "Arrache l'air autour de tous les ennemis.", "32-150 dég. (Niv)"),
        de=(None, "Entzieht allen Feinden die Luft zum Atmen.", "32-150 Sch. (St.)"),
        it=(None, "Strappa via l'aria intorno a tutti i nemici.", "32-150 danni (Liv.)"),
        es=(None, "Arranca el aire que rodea a todos los enemigos.", "32-150 daño (Nv.)")),
    965: dict(
        fr=("Absormagie", "Absorbe des PM quand un sort ennemi touche l'utilisateur.", "50% du coût, 3 tours"),
        de=("Magieabsorption", "Absorbiert MP aus feindlichen Zaubern, die den Nutzer treffen.", "50% der Kosten, 3 Runden"),
        it=("Assorbimagia", "Assorbe PM dagli incantesimi nemici che colpiscono chi la usa.", "50% del costo, 3 turni"),
        es=("Absorber magia", "Absorbe PM de los conjuros enemigos que alcanzan al usuario.", "50% del coste, 3 turnos")),
    966: dict(
        fr=("Chant du salut", "Peut ressusciter chaque allié mort. Une fois par combat.", "Réussite 50%, 50% des PV"),
        de=("Lied der Erlösung", "Kann alle toten Kameraden wiederbeleben. Einmal pro Kampf.", "50% Chance, 50% LP"),
        it=("Canzone della salvezza", "Può riportare in vita ogni compagno caduto. Una volta per battaglia.", "50% prob., 50% PV"),
        es=("Canto de salvación", "Puede resucitar a cada aliado caído. Una vez por combate.", "50% prob., 50% PV")),
    967: dict(
        fr=("Riposte", "Renvoie à l'expéditeur la prochaine attaque de souffle sur un seul allié.", "1 souffle, 3 tours"),
        de=("Rückstoß", "Schickt den nächsten Odem-Angriff auf einen Verbündeten zurück.", "1 Odem-Angriff, 3 Runden"),
        it=("Riflusso", "Rimanda al mittente la prossima fiatata contro un solo alleato.", "1 fiatata, 3 turni"),
        es=("Reflujo", "Envía de vuelta a su origen el próximo ataque de aliento contra un aliado.", "1 aliento, 3 turnos")),
}
# The French game says "utilise la Patate chaude !", so each name's record there has the word in front of it: le, la or l'. The
# game has no "les" for a name (data/prm/article.gp2), so Reheal's goes without one.
LE, LA, L, NONE = 0x3002, 0x1002001, 0x1002, 0
ARTICLES = {956: LA, 957: NONE, 959: LA, 960: LA, 961: LA, 962: LA, 963: LE, 965: L, 966: LE, 967: LA}
# HP Regen's healing after a round, for one and for several, when it comes from Reheal: only the animation is different
AGAIN = {968: 930, 969: 931}
# Poison's after a round, for Rubblerouser's trap
TRAP = {970: 934}
# Nothing in the game shows texts 524 and 521, so these are in their places. But the file stores equal texts only once, so 287
# and 240 change with them, and battle_texts.py gives those two their own text back. 521 is for the end of Reheal's HP Regen,
# the game's own is about Right as Rain. It's like the others that end (456, 457 and 585).
MESSAGES = "data/prm/actmsg.gp2"
LOWERED = dict(en="<Cap><DEF_ART_TARGET><1>s resistance to the elements decreases.",
               fr="<Cap><DEF_ART_TARGET> voit sa r<'e>sistance aux <'e>l<'e>ments diminuer.",
               de="Bei <DEF_ART_SGL_DAT_TARGET> nimmt die Resistenz gegen die Elemente ab.",
               it="Ora <DEF_ART_TARGET> <`e> meno resistente agli elementi!",
               es="La resistencia de<IF_TARGET_PR> <TARGET><ELSE_TARGET_NOT_PR><IF_TARGET_M>l <TARGET><IF_TARGET_F> <DEF_ART_TARGET>"
                  "<IF_TARGET_N>l <TARGET><ENDIF_TARGET_MFN><ENDIF_TARGET_PR> ante los elementos disminuye.")
OVER = dict(en="<Cap><DEF_ART_TARGET><1>s Reheal wears off.",
            fr="Les Soins r<'e>guliers qui affectaient <DEF_ART_TARGET> se dissipent.",
            de="<Cap><DEF_ART_TARGET> steht nicht l<:a>nger unter dem Einfluss von Wiederholungsheilen.",
            it="<Cap><DEF_ART_TARGET> non <`e> pi<`u> sotto l<1>effetto di <66>Cura perpetua<99>...",
            es="La Resanaci<'o>n que afectaba a <DEF_ART_TARGET> se agota.")
ACCENTS = {"\u0300": "`", "\u0301": "'", "\u0302": "^", "\u0303": "~", "\u0308": ":", "\u0327": ","}
SIGNS = {",": "<,>", "'": "<1>", "%": "<%>", "×": "<x>", "ß": "<ss>"}
EFFECTS = "w"                                 # A folder in data/effect: the game only loads from folders it knows


def _record(words, ability, name):
    words = list(words)
    if name is not None:
        words[0] = name
    for part, value in dict(ability.changes, number=ability.number).items():
        word, bit, size = PARTS[part]
        assert 0 <= value < 1 << size, part
        words[word] = words[word] & ~((1 << size) - 1 << bit) | value << bit
    return words


def _rows(table):
    rows = (struct.unpack_from("<15I", table, at) for at in range(4, 4 + 60 * (u32(table) & 4095), 60))
    return {words[1] & 4095: words for words in rows}


def _moves(table, field, language):
    """One language of actdt_b with these actions behind the others. The names are at the end of the file."""
    count, size = u32(table) & 4095, u32(table) >> 12
    start = 4 + 60 * count
    old = _rows(table)
    assert len(table) == start + size and max(old) < ABILITIES[0].number
    names = bytearray(table[start:])
    new = b""
    for ability in ABILITIES:
        assert ability.name or ability.base in old
        row = old.get(ability.base) or field[ability.base]
        words = _record(row, ability, len(names) if ability.name else None)
        if language == "fr":
            words[14] = ARTICLES.get(ability.number, words[14])
        new += struct.pack("<15I", *words)
        if ability.name:
            names += _name(ability, language).encode("ascii") + b"\0"
    for number, base in AGAIN.items():
        new += struct.pack("<15I", *old[base][:1], old[base][1] & ~4095 | number, *old[base][2:])
    for number, base in TRAP.items():         # Without "is envenomated"
        words = list(old[base])
        assert words[8] == 2 << 20 | 269 << 10 | 269
        words[1], words[8] = words[1] & ~4095 | number, 2 << 20
        new += struct.pack("<15I", *words)
    names += bytes(-len(names) % 4)
    return struct.pack("<I", count + len(new) // 60 | len(names) << 12) + table[4:start] + new + bytes(names)


def _amounts(table):
    """The numbers for damage and healing with one more behind them: low, low for members, high"""
    count, (number, spread, low, high) = u32(table) & 4095, SONG
    assert len(table) == 4 + 8 * count and table[4 + 8 * (count - 1)] < number
    return struct.pack("<I", u32(table) + 1) + table[4:] + struct.pack("<2I", number | spread << 8, low | low << 10 | high << 20)


def _names(table):
    """What each of these is called in one language, without a German name's grammar ("D<:u>nne[adjf] Luft")"""
    start = 4 + 60 * (u32(table) & 4095)
    first = start - 60 * (len(ABILITIES) + len(AGAIN) + len(TRAP))
    places = (start + u32(table, first + 60 * i) for i in range(len(ABILITIES)))
    return [re.sub(r"\[\w+\]", "", table[at:table.index(0, at)].decode("ascii")) for at in places]


def _pictures(data, names):
    """Their names in the lists' table of names and pictures, with the vocation's picture"""
    at, to, code = NAMES - START, PICTURES_START - START, bytearray(data)
    old = dict(zip(struct.unpack_from(f"<{COUNT}I", data, at), data[at + 4 * COUNT:]))
    new = {checksum(name): ability.vocation - 1 for table in names for name, ability in zip(table, ABILITIES)}
    assert len(old) == COUNT and not set(old) & set(new) and not any(data[to:at] + data[at + 5 * COUNT:PICTURES_END - START])
    rows = sorted((old | new).items())
    count = len(rows)
    table = struct.pack(f"<{count}I", *(name for name, _ in rows)) + bytes(number for _, number in rows)
    assert PICTURES_START + len(table) <= PICTURES_END
    code[to:PICTURES_END - START] = table.ljust(PICTURES_END - PICTURES_START, b"\0")
    for place, was, now in ((0x02790410, 0xE5D3044C, 0xE5D30000 | 4 * count), (0x0279042C, COUNT, count),
                            (0x02790428, NAMES, PICTURES_START)):
        assert u32(data, place - START) == was
        struct.pack_into("<I", code, place - START, now)
    return bytes(code)


def _descriptions(table, language):
    count, size = u32(table) & 4095, u32(table) >> 12
    start = 4 + 8 * count
    assert len(table) == start + size and max(struct.unpack_from(f"<{2 * count}I", table, 4)[::2]) < ABILITIES[0].number
    texts, new = bytearray(table[start:]), b""
    for ability in ABILITIES:
        _, text, numbers = _words(ability, language)
        text += f"\n\n<PLTT=7>{numbers}<PLTT=15>" if numbers else ""
        new += struct.pack("<2I", ability.number, len(texts))
        # The abilities' list shows the see-through full stops that line up the last line, a space does nearly the same
        text = re.sub(r"<PLTT=0>\.+", " ", last_line(ability.number, text, "fr" if language == "fr" else "en"))
        texts += text.encode("ascii") + b"\0"
    texts += bytes(-len(texts) % 4)
    return struct.pack("<I", count + len(ABILITIES) | len(texts) << 12) + table[4:start] + new + bytes(texts)


def _messages(table, language):
    """One language's texts in battle, with these in the places of the unused ones"""
    count, table = u32(table) & 4095, bytearray(table)
    for number, text in ((524, LOWERED[language]), (521, OVER[language])):
        at, = (u32(table, 8 + 8 * i) & 0xFFFFFF for i in range(count) if u32(table, 4 + 8 * i) & 0xFFFF == number)
        at += 4 + 8 * count
        end, text = table.index(0, at), text.encode("ascii")
        assert table[at - 1] == 0 and len(text) <= end - at, (number, language)
        table[at:end] = text.ljust(end - at, b"\0")
    return bytes(table)


# The battle cards' pictures for what lasts on a member, in the three places that were left, and the SELECT page's for an enemy
ICONS = {956: "..krrrk. .krkkkrk krkwwkrk kkkwwrrr kwwwwwrk kkwwwkk. .kwkwk.. .kwkwk..",     # Cop Out
         967: "..wwww.. .wkkkkw. wkkwwkkw kkwkkwkw .kwkwwkw kwkkkkwk wwwwwwk. kwkkkk..",     # Backdraft
         965: "..pppp.. .pkkkkp. pkkmmkkp pkmkkmkp pkmbkmk. pkkkkmk. .pkkmkk. ..ppk...",     # Absorb Magic
         960: "....k... k..kok.. nkkonnkk kkkonnkn .koonnkk .koknnnk konnknnk kkkkkkkk",     # Rubblerouser
         963: "sssk.... srrkksss srrrkkys srrkkyys scckkyys .scckkps ..skkps. ...kks.."}     # Fource Break
FREE = 20
# and their short names on the SELECT page, for lines that are too long. The other names are those in the lists.
SHORT = {956: dict(en="Cop Out", fr="Patate", de="Dr<:u>ck.", it="Cess. c.", es="Refl. az."),
         967: dict(en="Backdr.", fr="Rip.", de="R<:u>ckst.", it="Riflus.", es="Refl."),
         965: dict(en="Abs. M.", fr="Absorm.", de="Magieab.", it="Assorb.", es="Abs. m."),
         960: dict(en="Rubble.", fr="Casc.", de="Steinig.", it="Nascir.", es="Brotap."),
         963: dict(en="F. Break", fr="Brise-f.", de="Kraftbr.", it="Rompif.", es="Rompef.")}


def _cards(rom, zig, work, mod):
    """The three on the battle cards"""
    first, last = battle_icons.FIRST_PART[0] + len(battle_icons.pictures()[0]), battle_icons.FIRST_PART[1]
    assert (first, last) == (FREE, FREE + 3)
    tiles = b"".join(battle_icons._picture(rows) for rows in list(ICONS.values())[:3])
    old, new = mod._icons149(zig, work, 150), mod._icons149(zig, work, 162)
    for language in ("fr", "en"):
        for members in range(1, 7):
            name = f"water/btl{members}_{language}.bin"
            data = bytearray(battle_icons.replace(rom.getFileByName(name), old, new, mod.asm))
            at = battle_icons.TILES + 32 * FREE
            data[at:at + len(tiles)] = tiles
            rom.setFileByName(name, bytes(data))


def _thumb(address, to):
    """blx from Thumb code to ARM code"""
    distance = to - (address + 4 & ~3)
    assert not to & 3 and -1 << 22 <= distance < 1 << 22
    return 0xF000 | distance >> 12 & 0x7FF | (0xE800 | distance >> 1 & 0x7FE) << 16


def _tags(text):
    """The game's way to write letters with accents and some signs"""
    apart = (unicodedata.normalize("NFD", letter) for letter in text)
    return "".join(f"<{ACCENTS[letter[1]]}{letter[0]}>" if letter[1:] else SIGNS.get(letter, letter) for letter in apart)


def _words(ability, language):
    """The name, the description and the blue line in one language"""
    if language == "en":
        return ability.name, ability.text, ability.numbers
    return tuple(text and _tags(text) for text in TRANSLATED[ability.number][language])


def _name(ability, language):
    name = _words(ability, language)[0]
    assert not name or width(name) <= LIST, name
    return name


def _labels(language):
    """Two languages for the page: French, and the one in the English one's place"""
    names = {ability.number: ability for ability in ABILITIES}
    language = "en" if language == "fr" else language       # The same game
    return "".join("{{" + ",".join(f'{{"{_name(names[number], one)}","{SHORT[number][one]}"}}'
                                   for one in (language, "fr")) + "}},\n" for number in ICONS)


def _build(zig, work, source, asks, language, names):
    folder = work / "b162-abilities"
    folder.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env.setdefault("ZIG_GLOBAL_CACHE_DIR", str(work / "zig-global"))
    env.setdefault("ZIG_LOCAL_CACHE_DIR", str(work / "zig-local"))

    def run(*args):
        subprocess.run([str(zig), *map(str, args)], check=True, env=env)

    (folder / "abilities.inc").write_text("".join(f"{{{a.number},{a.vocation},{a.level}}}," for a in ABILITIES), encoding="utf-8")
    (folder / "ability_labels.inc").write_text(_labels(language), encoding="ascii")
    # For Attributes, where the game doesn't have the battle's table. Two languages like the labels.
    (folder / "ability_names.inc").write_text("".join(f'{{"{a}","{b}"}},\n' for a, b in zip(*names)), encoding="ascii")
    run("cc", "-target", "thumb-freestanding-eabi", "-mcpu=arm946e_s", "-mthumb", "-Oz", "-fno-builtin",
        "-ffreestanding", "-fno-stack-protector", "-fno-unwind-tables", "-fno-asynchronous-unwind-tables",
        "-fno-jump-tables", "-Wall", "-Wextra", "-Werror", "-I", folder,
        *["-DBUILD163"] * ("everyone" in asks), "-c", source, "-o", folder / "abilities.o")
    (folder / "abilities.ld").write_text(f"""is_reimagined = {asks['is_reimagined']:#x};
equipped = {asks['equipped']:#x};
counts = {asks['counts']:#x};
turns = {TURNS:#x};
trees = {TREES:#x};
SECTIONS {{
  . = {CODE:#x}; .text : {{ KEEP(*(.start)) *(.text .text.*) *(.rodata .rodata.*) *(.data .data.*) *(.bss .bss.*) . = ALIGN(4); }}
  /DISCARD/ : {{ *(.ARM.*) *(.comment) *(.note*) *(.eh_frame*) }}
}}
""", encoding="utf-8")
    run("ld.lld", "-T", folder / "abilities.ld", folder / "abilities.o", "-o", folder / "abilities.elf")
    run("objcopy", "-O", "binary", "--only-section=.text", folder / "abilities.elf", folder / "abilities.bin")
    code = (folder / "abilities.bin").read_bytes()
    # In the short form of instructions (Thumb)
    names = API + ["joined"] * ("everyone" in asks)
    places = struct.unpack_from(f"<{len(names) + 1}I", code)
    return code, dict({name: address - 1 for name, address in zip(names, places)}, list=places[-1])


def _branch(word, at, start=CODE - 0x1000, end=CODE):
    """Where a call goes that boss_brain.py or another one put in"""
    to = at + 8 + ((word & 0xFFFFFF ^ 0x800000) - 0x800000) * 4
    assert word >> 24 == 0xEB and start <= to < end, hex(word)
    return to


def _effects(rom, folder):
    """Heal's ring in green for Reheal, and the rocks for laying Rubblerouser's trap and for the trap"""
    place, files = rom.filenames["data"]["effect"], []
    for name, like, changes in (("reheal.chr", "em1500", dict(nsbmd=looks.green)),
                                ("laid.chr", "et0940", dict(nsbmd=looks.no_middle, nsbma=looks.no_spray)),
                                ("rocks.chr", "et0940", dict(bcfg=looks.at_once))):
        effect = ndspy.narc.NARC(rom.getFileByName(f"data/effect/{like}.chr"))
        for part, change in changes.items():
            effect.setFileByName(f"{like}.{part}", change(effect.getFileByName(f"{like}.{part}")))
        files.append((name, effect.save()))
    assert not any(name == EFFECTS for name, _ in place.folders)
    place.folders.append((EFFECTS, folder(files=[name for name, _ in files], firstID=len(rom.files))))
    rom.files += [data for _, data in files]


def apply(source, zig, work, mod, asks, language):
    asm, rom = mod.asm, mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    arm9, ovs = bytearray(rom.arm9), rom.loadArm9Overlays()
    field = _rows(bytes(dict(archive(rom.getFileByName(FIELD))[1])["actdt_a_en.nat"]))    # The numbers are the same in every language
    moves = {name[8:10]: _moves(bytes(table), field, name[8:10])
             for name, table in archive(rom.getFileByName(FILES[0]))[1] if name.startswith("actdt_b_")}
    names = [_names(moves[one]) for one in ("en" if language == "fr" else language, "fr")]
    code, to = _build(zig, work, mod.NATIVE / "abilities.c", asks, language, names)
    code += bytes(-len(code) % 4)
    pictures = CODE + len(code)
    code += b"".join(battle_icons._picture(rows) for rows in ICONS.values())
    changed = {}

    def patch(overlay, at, old, new):
        data = changed.setdefault(overlay, bytearray(ovs[overlay].data))
        mod._patch_buf142(data, ovs[overlay].ramAddress, at, asm(old, at), asm(new, at), f"ov{overlay} abilities")

    # Small steps between the game's registers and the code
    steps = {}
    for name, text in {
        "add": f"""push {{r0-r3,r12,lr}}; mov r0,r5; add r1,sp,#0x300; add r1,r1,#0xDA; mov r2,r8; blx {to['add']}; mov r8,r0
            pop {{r0-r3,r12,lr}}; b 0x020797EC""",
        "row": f"""push {{r0-r3,r12,lr}}; mov r0,r1; blx {to['row']}; cmp r0,#0; strne r0,[sp]; pop {{r0-r3,r12,lr}}
            bxne lr; b 0x0209A624""",
        # The person, the list, the old level: how many spells there are now
        "gain": f"""push {{r1-r4,r12,lr}}; bl 0x0209AA64; ldr r1,[sp]; ldr r2,[sp,#4]; ldr r3,[sp,#8]; blx {to['gain']}
            pop {{r1-r4,r12,pc}}""",
        "gained": f"cmp r1,#{GAINED}; blo 0x0209A9EC; sub r1,r1,#{GAINED}; ldr r0,[pc,#4]; add r0,r0,r1,lsl #2; bx lr; .word {to['list'] - 2}",
        # Text 32 of the level-up page is "<SGL_M_NAME> learns <str_2>.", 12 is "<TARGET> learns a new spell: <str_2>!"
        # Disruptive Wave takes everything away from its target
        "ripple": f"""ldr r2,[sp,#0x14]; ldr r2,[r2,#4]; lsl r2,r2,#20; lsr r2,r2,#20; sub r2,r2,#956; cmp r2,#12; movhs r2,#1; bhs 0x021EA85C
            cmp r2,#3; bxne lr; push {{r12,lr}}; blx {to['ripple']}; pop {{r12,pc}}""",
        # A stance of the target's and whether it has Reverse Cycle, where the game asks for them
        "stance": f"""push {{r1-r3,r12,lr}}; ldrb r1,[r0,#0x21]; ldrsh r0,[r8]; ldr r2,[r10,#0x10]; mov r3,r6; blx {to['stance']}
            pop {{r1-r3,r12,pc}}""",
        "breath": f"""tst r0,#0x4000000; bxne lr; push {{r0-r3,r12,lr}}; ldrsh r0,[r8]; blx {to['breath']}; cmp r0,#0
            pop {{r0-r3,r12,pc}}""",
        "count": f"push {{r0-r3,r12,lr}}; blx {to['count']}; pop {{r0-r3,r12,lr}}; b 0x0215A23C",
        # The SELECT page: what's added to its list of effects, and the pictures for that
        "tokens": f"""push {{r1,r3,r4,r12,lr}}; ldr r0,[sp,#0x28]; mov r1,r2; blx {to['tokens']}; mov r2,r0
            pop {{r1,r3,r4,r12,lr}}; ldr r0,[sp,#0x1C]; cmp r0,r2; bx lr""",
        "picture": f"""cmp r2,#64; ldrblo r1,[r1,r2]; lsllo r1,r1,#5; bxlo lr; sub r1,r2,#64; lsl r1,r1,#5; ldr r0,[pc]; bx lr
            .word {pictures}""",
        # Damage by level: Water's adds up to 380 for a member's Charm, which is meant for Autograph. Not for Thin Air, that starts
        # the way the game's does and has 0 where the extra damage would be.
        "level": """ldr r12,[sp]; ldr r12,[r12,#4]; lsl r12,r12,#20; lsr r12,r12,#20; cmp r12,#964; bne 0x023D4B80
            mov r3,#0; push {r3-r5,lr}; b 0x021D9520""",
        # Allies on tactics: a move's kind, or that the new ones have been looked at. And the start of a round.
        "judge": f"""ldr r0,[r8,#4]; lsl r0,r0,#20; lsr r0,r0,#20; sub r0,r0,#956; cmp r0,#12; ldrhs r0,[r8,#0x18]; bxhs lr
            push {{r1,lr}}; mov r0,r10; blx {to['judge']}; pop {{r1,lr}}; cmp r0,#0; ldreq r0,[r8,#0x18]; bxeq lr; b 0x021F9850""",
        "early": f"""push {{r1-r3,lr}}; bl 0x021F9030; ldr r0,[sp]; ldr r1,[sp,#4]; ldr r2,[sp,#8]; blx {to['early']}; pop {{r1-r3,pc}}""",
        # After a fighter's turn. The byte says that one side is beaten, then nobody else has a turn.
        "trap": f"""push {{r0-r3,r12,lr}}; ldr r1,[r7,#0x10]; ldrh r1,[r1,#0x20]; blx {to['trap']}; pop {{r0-r3,r12,lr}}
            add r1,r0,#0x8E00; ldrsb r1,[r1,#0x14]; cmp r1,#0; beq 0x0215C4CC; b 0x0215E68C""",
        # and has its own sentence for that, whatever the action's record says
        "wave": """cmp r1,#49; bxne lr; push {r0}; ldr r0,[r8,#4]; lsl r0,r0,#20; lsr r0,r0,#20; sub r0,r0,#956; cmp r0,#12; cmphs r0,r0
            pop {r0}; bx lr""",
        # Half HP, like for the Kazing of the action table
        "half": "cmp r0,#39; bxeq lr; sub r12,r0,#900; cmp r12,#66; bx lr",
        # Reviving everyone: Kerplunk's kind, and the one of Zing and Kazing, which nothing else in the game has for more than one
        "all": "cmp r0,#33; cmpne r0,#18; bx lr",
        "fallen": f"push {{r1,lr}}; bl 0x0215E9FC; mov r1,r0; ldr r0,[sp]; mov r2,r4; blx {to['fallen']}; pop {{r1,pc}}",
        # HP Regen after a round: who has it from Reheal goes first, with the other animation
        "heal": f"""push {{r12,lr}}; sub sp,sp,#16; ldr r12,[sp,#24]; str r12,[sp]; ldr r12,[sp,#28]; str r12,[sp,#4]
            ldr r12,[sp,#32]; str r12,[sp,#8]; blx {to['heal']}; add sp,sp,#16; pop {{r12,pc}}""",
        "over": f"push {{r1,lr}}; mov r0,r7; blx {to['over']}; pop {{r1,pc}}",
        # The looks: r4 and r9 are what's shown, r0 the type of the action
        "casts": f"cmp r0,#2; bxeq lr; push {{r1,lr}}; ldrh r0,[r4]; blx {to['casts']}; cmp r0,#1; pop {{r1,pc}}",
        "signs": f"cmp r0,#2; bxeq lr; push {{r1,lr}}; ldrh r0,[r9]; blx {to['casts']}; cmp r0,#1; pop {{r1,pc}}",
        "reading": f"ldr r0,[sp,#0x48]; push {{r1-r3,lr}}; blx {to['reading']}; pop {{r1-r3,pc}}",
        "bright": f"push {{r3,lr}}; blx {to['bright']}; pop {{r3,pc}}",
        "frame": f"push {{r3,lr}}; blx {to['frame']}; pop {{r3,pc}}",
        "number": f"push {{r0-r3,r12,lr}}; mov r0,r5; blx {to['number']}; pop {{r0-r3,r12,lr}}; b 0x020797EC",
        "text": "ldr r1,[r9,#4]; lsl r1,r1,#20; lsr r1,r1,#20; cmp r1,#956; movlo r1,#12; movhs r1,#32; bx lr",
        "names": "str r1,[r6,#0x10]; str r1,[r6,#0x20]; bx lr",
        # Attributes, Abilities: behind what's from skill points, a row's text, and the colours like in vocation_rules.py
        "page": f"push {{r0-r3,r12,lr}}; blx {to['page']}; pop {{r0-r3,r12,lr}}; ldr r0,[sp,#0x18]; bx lr",
        "caption": f"""push {{r0-r2,lr}}; sub r3,r2,#956; cmp r3,#12; movlo r2,#0x11C; addlo r2,r2,#2; bl 0x0215E49C; ldr r0,[sp]; ldr r1,[sp,#4]; bl 0x0215E47C; ldr r1,[sp,#8]; blx {to['caption']}
            pop {{r0-r2,pc}}""",
        "tree": f"push {{r0-r3,r12,lr}}; ldr r0,[sp,#28]; mov r1,#7; mov r2,#15; blx {to['colour']}; mov r7,r0; pop {{r0-r3,r12,pc}}",
        "colour": f"""push {{r0,r2-r4,r12,lr}}; ldr r0,[sp,#28]; mov r1,r8; mov r2,r7; blx {to['colour']}; mov r1,r0
            pop {{r0,r2-r4,r12,pc}}""",
    }.items():
        steps[name] = CODE + len(code)
        code += asm(text, steps[name])

    # Every round, and the start of a battle: after what boss_brain.py does there
    fight = changed.setdefault(0, bytearray(ovs[0].data))
    before = _branch(struct.unpack_from("<I", fight, 0x0215D5F4 - ovs[0].ramAddress)[0], 0x0215D5F4)
    steps["round"] = CODE + len(code)
    code += asm(f"push {{r0-r3,r12,lr}}; mov r0,r4; blx {to['round']}; pop {{r0-r3,r12,lr}}; b {before}", steps["round"])
    struct.pack_into("<4s", fight, 0x0215D5F4 - ovs[0].ramAddress, asm(f"bl {steps['round']}", 0x0215D5F4))

    # What the last step put in for the damage: this goes first and then on to it
    at = 0x027C8264 - LOADER + _section(arm9, LOADER)
    before = _branch(struct.unpack_from("<I", arm9, at)[0], 0x027C8264)
    steps["hit"] = CODE + len(code)
    code += asm(f"push {{r0-r3,r12,lr}}; blx {to['hit']}; pop {{r0-r3,r12,lr}}; b {before}", steps["hit"])
    arm9[at:at + 4] = asm(f"bl {steps['hit']}", 0x027C8264)
    # and Water's look at a hit that has worked
    steps["after"] = CODE + len(code)
    code += asm(f"push {{r0-r3,r12,lr}}; mov r0,r1; mov r1,r2; mov r2,r10; blx {to['after']}; pop {{r0-r3,r12,lr}}; b 0x027B1900", steps["after"])
    at = 0x027C8294 - LOADER + _section(arm9, LOADER)
    assert arm9[at:at + 4] == asm("bl 0x027B1900", 0x027C8294)
    arm9[at:at + 4] = asm(f"bl {steps['after']}", 0x027C8294)
    assert len(code) <= END - CODE, len(code)

    patch(26, 0x021DCB58, "bl 0x020797EC", f"bl {steps['add']}")    # The list of a character in battle, after the spells
    patch(23, 0x021F0CF8, "bl 0x0209AA64", f"bl {steps['gain']}")   # The spells that come with a new level
    patch(23, 0x021F23CC, "bl 0x0209A9EC", f"bl {steps['gained']}")  # and the action of one of them
    patch(23, 0x021F2410, "mov r1,#12", f"bl {steps['text']}")
    patch(23, 0x021F2450, "str r1,[r6,#0x10]", f"bl {steps['names']}")
    patch(24, 0x021E02F8, "bl 0x021EA85C", f"bl {steps['ripple']}")
    patch(24, 0x021E8560, "cmp r1,#49", f"bl {steps['wave']}")
    patch(24, 0x021DD308, "cmp r0,#39", f"bl {steps['half']}")
    patch(24, 0x021D951C, "b 0x023D4B80", f"b {steps['level']}")
    assert u32(arm9, 0x027CE398 - LOADER + _section(arm9, LOADER)) == 0x027D4D50     # SENT in abilities.c
    patch(24, 0x021EA1DC, "ldrb r0,[r0,#0x21]", f"bl {steps['stance']}")
    patch(24, 0x021EA12C, "tst r0,#0x4000000", f"bl {steps['breath']}")
    patch(0, 0x0215E2B0, "bl 0x0215C4CC", f"bl {steps['trap']}")
    patch(24, 0x021F97F8, "ldr r0,[r8,#0x18]", f"bl {steps['judge']}")
    patch(0, 0x0215DB64, "bl 0x021F9030", f"bl {steps['early']}")
    patch(0, 0x0215E7DC, "bl 0x0215A23C", f"bl {steps['count']}")
    # The end of collect() and the picture in draw_icon(), both in effects146.c
    for address, old, step in ((0x027D6A34, 0x42900000 | 0x9807, "tokens"), (0x027D6860, 0x01490000 | 0x5C89, "picture")):
        at = address - LOADER + _section(arm9, LOADER)
        assert u32(arm9, at) == old, hex(address)
        struct.pack_into("<I", arm9, at, _thumb(address, steps[step]))
    patch(0, 0x0215431C, "cmp r0,#33", f"bl {steps['all']}")
    patch(0, 0x02154340, "bl 0x0215E9FC", f"bl {steps['fallen']}")
    patch(0, 0x0215A404, "bl 0x0215C758", f"bl {steps['heal']}")
    patch(0, 0x02158040, "mov r0,#0x24C", f"bl {steps['over']}")
    patch(4, 0x0215EE68, "ldr r0,[sp,#0x18]", f"bl {steps['page']}")
    for at in (0x02161CCC, 0x02161EA8, 0x02161FAC):                 # Without a text, a row with one, and a page without any
        patch(4, at, "bl 0x0215E49C", f"bl {steps['caption']}")
    for at, step in ((0x02161E40, "tree"), (0x02161ED4, "colour")):
        rules = _branch(u32(ovs[4].data, at - ovs[4].ramAddress), at, vocation_rules.CODE, vocation_rules.END)
        patch(4, at, f"bl {rules}", f"bl {steps[step]}")
    patch(25, 0x021E8E64, "cmp r0,#2", f"bl {steps['casts']}")
    patch(25, 0x021E9914, "cmp r0,#2", f"bl {steps['signs']}")
    patch(25, 0x021EE38C, "ldr r0,[sp,#0x48]", f"bl {steps['reading']}")
    patch(25, 0x021EC7B8, "bl 0x0203B120", f"bl {steps['bright']}")
    patch(25, 0x021ECA38, "bl 0x0203B120", f"bl {steps['bright']}")
    patch(25, 0x021EBBAC, "bl 0x0218B5B0", f"bl {steps['frame']}")
    patch(0, 0x0215C80C, "bl 0x020797EC", f"bl {steps['number']}")
    patch(0, 0x0217C3F0, "bl 0x0209A624", f"bl {steps['row']}")     # Which of them can be used

    # The battle's pool with the records of all actions had 544 bytes left, and these need 900. Its size is in three lists.
    pools = changed.setdefault(17, bytearray(ovs[17].data))
    for at in POOLS:
        at -= ovs[17].ramAddress
        assert struct.unpack_from("<2I", pools, at) == (7, POOL)
        struct.pack_into("<I", pools, at + 4, POOL + 0x400)

    for file in FILES:
        data = rom.getFileByName(file)
        tables = {name: _moves(bytes(table), field, name[8:10]) for name, table in archive(data)[1] if name.startswith("actdt_b_")}
        assert len(tables) == len(LANGUAGES)
        amounts = {name: _amounts(bytes(table)) for name, table in archive(data)[1] if name == "actdamage_b.nat"}
        assert len(amounts) == 1
        rom.setFileByName(file, repack(data, tables | amounts))
    # There's only room for the languages of this build
    spoken = [_names(tables[f"actdt_b_{one}.nat"]) for one in sorted({"en", "fr", language})]
    rom.setFileByName(PICTURES, _pictures(rom.getFileByName(PICTURES), spoken))
    data = rom.getFileByName(TEXTS)
    rom.setFileByName(TEXTS, repack(data, {name: _descriptions(bytes(table), name[7:9]) for name, table in archive(data)[1]}))
    data = rom.getFileByName(MESSAGES)
    rom.setFileByName(MESSAGES, repack(data, {name: _messages(bytes(table), name[7:9]) for name, table in archive(data)[1]}))
    scripts = ndspy.narc.NARC(rom.getFileByName(SCRIPTS))
    spells = ndspy.narc.NARC(rom.getFileByName(SPELLS))
    for ability in ABILITIES:
        name = f"sp{ability.like:03d}.bact"
        script = (scripts if name in scripts.filenames.files else spells).getFileByName(name)
        assert not scripts.filenames.folders and len(scripts.filenames.files) == len(scripts.files)
        scripts.filenames.files.append(f"sp{ability.number:03d}.bact")
        scripts.files.append(ability.look(script) if ability.look else script)
    rom.setFileByName(SCRIPTS, scripts.save())
    others = ndspy.narc.NARC(rom.getFileByName(OTHERS))
    others.setFileByName("default.bact", looks.trap(looks.again(others.getFileByName("default.bact"), AGAIN), TRAP))
    rom.setFileByName(OTHERS, others.save())
    _effects(rom, mod.ndspy.fnt.Folder)
    _cards(rom, zig, work, mod)

    # two_weapons.py ends the game's own part of the extra memory below this
    size, = struct.unpack_from("<I", arm9, _section(arm9, 0x023D6000) + 0x023DFDFC - 0x023D6000)
    assert size == BLOCKS - HEAP and BLOCKS <= CODE < END == TURNS < TURNS_END <= SOME, hex(size)
    for overlay, data in changed.items():
        ovs[overlay].data = bytes(data)
        rom.files[ovs[overlay].fileID] = ovs[overlay].save(compress=ovs[overlay].compressed)
    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(ovs)
    expand(arm9, CODE, code, 0)
    expand(arm9, TURNS, b"", TURNS_END - TURNS)
    rom.arm9 = bytes(arm9)
    rom.saveToFile(str(source))
    return len(code), END - CODE


def apply164(source, mod):
    """Thin Air's wind comes before its damage"""
    rom = mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    scripts = ndspy.narc.NARC(rom.getFileByName(SCRIPTS))
    scripts.setFileByName("sp964.bact", looks.wind_first(scripts.getFileByName("sp964.bact")))
    rom.setFileByName(SCRIPTS, scripts.save())
    rom.saveToFile(str(source))
