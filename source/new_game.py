"""Build 156: a new game asks for the speeds and the difficulty after the character's name, on four more
pages of the character creator. See native/new_game156.c for how they work. Build 161 puts a version with four
difficulties in its place, native/new_game161.c.

The pages are put together here, from the creator's own pictures and the game's fonts in the player's
copy of the game: the paper, the windows, the numbers, the pointing finger and the letters. hero_moves.py makes
the movements that show the speeds."""
import os
import struct
import subprocess
import zlib

import difficulties
import hero_moves
import looks
from euro152 import enc
from modifiers import LOADER, STATE, _section
from rebalance import expand

# The page's name in the list, its heading, and every choice with what it does. The names are the Modifiers menu's.
SPEEDS = ("1x", "1.5x", "2x", "2.5x", "3x")
TEXT = {
    "en": ("Choose your settings.",
           "You can change these settings any time under Modifiers in the Misc. menu.", (
        ("Battle Speed", "Battle Speed", SPEEDS,
         ["Battles play at normal speed."] + [f"Battles play at {speed} speed." for speed in SPEEDS[1:]]),
        ("Walking Speed", "Walking Speed", SPEEDS,
         ["You walk at normal speed."] + [f"You walk at {speed} speed." for speed in SPEEDS[1:]]),
        ("Message Speed", "Message Speed", ("Normal", "Fast", "Instant"),
         ["This is how fast text appears when people talk to you."] * 3),
        ("Difficulty", "Difficulty", ("Auto", "Original", "Hard"),
         ["Enemies get stronger with a party of four or more.",
          "Enemies keep their original stats.",
          "Enemies are always as strong as for a party of six."]))),
    "fr": ("Choisir les r<'e>glages",
           "Vous pouvez changer ces r<'e>glages <`a> tout moment dans Modificateurs, au menu Divers.", (
        ("Combat", "Vitesse des combats", SPEEDS,
         ["Les combats se jouent <`a> la vitesse normale."]
         + [f"Les combats se jouent {speed} plus vite." for speed in SPEEDS[1:]]),
        ("Marche", "Vitesse de marche", SPEEDS,
         ["Vous marchez <`a> la vitesse normale."] + [f"Vous marchez {speed} plus vite." for speed in SPEEDS[1:]]),
        ("Messages", "Vitesse des messages", ("Normal", "Rapide", "Direct"),
         ["Le texte s<1>affiche <`a> cette vitesse quand on vous parle."] * 3),
        ("Difficult<'e>", "Difficult<'e>", ("Auto", "Origine", "Difficile"),
         ["Les ennemis sont plus forts d<`e>s quatre h<'e>ros.",
          "Les ennemis gardent leurs stats d<1>origine.",
          "Les ennemis sont toujours aussi forts que pour six h<'e>ros."]))),
    "de": ("Einstellungen wählen",
           "Du kannst sie unter Optionen im Menü Versch. jederzeit ändern.", (
        ("Kampftempo", "Kampftempo", SPEEDS,
         ["Kämpfe laufen mit normalem Tempo."] + [f"Kämpfe laufen mit {speed} Tempo." for speed in SPEEDS[1:]]),
        ("Lauftempo", "Lauftempo", SPEEDS,
         ["Du läufst mit normalem Tempo."] + [f"Du läufst mit {speed} Tempo." for speed in SPEEDS[1:]]),
        ("Texttempo", "Texttempo", ("Normal", "Schnell", "Sofort"),
         ["So schnell erscheint Text, wenn jemand mit dir spricht."] * 3),
        ("Schwere", "Schwere", ("Auto", "Original", "Schwer"),
         ["Gegner ab vier Helden stärker.",
          "Originalwerte der Gegner.",
          "Gegner wie bei sechs Helden."]))),
    "it": ("Scegli le opzioni",
           "Puoi cambiare queste opzioni quando vuoi nella voce Opzioni del menu Varie.", (
        ("Battaglia", "Velocità battaglia", SPEEDS,
         ["Le battaglie vanno a velocità normale."] + [f"Le battaglie vanno a velocità {speed}." for speed in SPEEDS[1:]]),
        ("Cammino", "Cammino", SPEEDS,
         ["Cammini a velocità normale."] + [f"Cammini a velocità {speed}." for speed in SPEEDS[1:]]),
        ("Testo", "Testo", ("Normale", "Veloce", "Subito"),
         ["Il testo appare a questa velocità quando qualcuno ti parla."] * 3),
        ("Difficoltà", "Difficoltà", ("Auto", "Base", "Alta"),
         ["Nemici più forti da 4 eroi.",
          "Statistiche originali dei nemici.",
          "Nemici come con 6 eroi."]))),
    "es": ("Elige los ajustes",
           "Puedes cambiarlos cuando quieras en Ajustes, en el menú Misc.", (
        ("Combate", "Ritmo de combate", SPEEDS,
         ["Los combates van a velocidad normal."] + [f"Los combates van a velocidad {speed}." for speed in SPEEDS[1:]]),
        ("Caminar", "Caminar", SPEEDS,
         ["Caminas a velocidad normal."] + [f"Caminas a velocidad {speed}." for speed in SPEEDS[1:]]),
        ("Texto", "Texto", ("Normal", "Rápido", "Ya"),
         ["El texto aparece a esta velocidad cuando alguien te habla."] * 3),
        ("Dificultad", "Dificultad", ("Auto", "Original", "Alta"),
         ["Rivales más fuertes desde 4 héroes.",
          "Atributos originales de los rivales.",
          "Rivales como para 6 héroes."]))),
}
# Build 161 has more settings in that menu than these pages.
NOTES = {
    "en": "You can change these and other settings any time under Modifiers in the Misc. menu.",
    "fr": "Vous pouvez changer ces r<'e>glages, et d<1>autres, <`a> tout moment dans Modificateurs, au menu Divers.",
    "de": "Du kannst diese und andere Einstellungen unter Optionen im Menü Versch. jederzeit ändern.",
    "it": "Puoi cambiare queste e altre opzioni quando vuoi nella voce Opzioni del menu Varie.",
    "es": "Puedes cambiar estos y otros ajustes cuando quieras en Ajustes, en el menú Misc.",
}
# Build 161 has four difficulties, see difficulties.py for their full names.
DIFFICULTIES = {
    "en": ("Difficulty", "Difficulty", ("Original", "Rebal.", "Rebal.+", "Reimag."),
           ["The original game<1>s levels, skills, spells and enemies, with any party size.",
            "The DQ9 Balance Update Patch by Einlanzer0 (2.2), with a few of its errors corrected, like Paladins "
            "learning Buff at level 50. It only fixes "
            "balance issues in the original game, for up to four members with one vocation each.",
            "The Balance Update Patch and Water<1>s changes together, for up to six members. Everyone can have a second "
            "vocation, with the passives, spells and weapons of both. Each vocation has a passive of its own, three "
            "weapons, and changed stats, skills and spells. There are ten new spells. Most weapons can be dual wielded, "
            "and Paladins can hold two shields. Bosses have improved stats, extra turns and improved AI.",
            "Dragon Quest IX<1>s bosses, reimagined. They have new move sets and abilities, and some battles have several "
            "phases, so you have to plan for each boss. Each vocation also learns a new ability. Everything else is the "
            "same as in Rebalanced+. For players who<1>ve played the original game and want something new."]),
    "fr": ("Difficult<'e>", "Difficult<'e>", ("Origine", "<'E>quil.", "<'E>quil.+", "Reimag."),
           ["Les niveaux, comp<'e>tences, sorts et ennemis du jeu original, quelle que soit la taille du groupe.",
            "Le DQ9 Balance Update Patch d<1>Einlanzer0 (2.2), sans quelques erreurs, comme Protection au niveau 50 "
            "pour les paladins. Il corrige l<1><'e>quilibre du jeu original, pour quatre h<'e>ros au plus avec une "
            "seule vocation.",
            "Le Balance Update Patch et les changements de Water r<'e>unis, pour six h<'e>ros au plus. Chacun peut avoir "
            "une seconde vocation, avec les passifs, les sorts et les armes des deux. Chaque vocation a son propre "
            "passif, trois armes, et des stats, comp<'e>tences et sorts modifi<'e>s. Il y a dix nouveaux sorts. La "
            "plupart des armes se manient aussi par deux, et les paladins peuvent porter deux boucliers. Les boss ont "
            "de meilleures stats, des tours en plus et une IA am<'e>lior<'e>e.",
            "Les boss de Dragon Quest IX, r<'e>invent<'e>s. Ils ont de nouvelles techniques et aptitudes, et certains "
            "combats ont plusieurs phases, il faut donc se pr<'e>parer <`a> chaque boss. Chaque vocation apprend aussi une "
            "nouvelle aptitude. Le reste est comme dans "
            "<'E>quilibr<'e>+. Pour ceux qui ont d<'e>j<`a> jou<'e> au jeu original et veulent du nouveau."]),
    "de": ("Schwere", "Schwere", ("Original", "Rebal.", "Rebal.+", "Reimag."),
           ["Stufen, Fähigkeiten, Zauber und Gegner des Originals, mit jeder Gruppengröße.",
            "Der DQ9 Balance Update Patch von Einlanzer0 (2.2), ohne einige Fehler, etwa Stärkung erst auf Stufe 50 "
            "für Paladine. Er verbessert nur die Balance, für höchstens vier Helden mit einer Berufung.",
            "Der Balance Update Patch und Waters Änderungen zusammen, für bis zu sechs Helden. Jeder kann eine zweite "
            "Berufung haben, mit den Passiven, Zaubern und Waffen von beiden. Jede Berufung hat eine eigene Passive, "
            "drei Waffen und geänderte Werte, Fähigkeiten und Zauber. Es gibt zehn neue Zauber. Die meisten Waffen kann "
            "man auch paarweise führen, und Paladine können zwei Schilde tragen. Bosse haben bessere Werte, "
            "zusätzliche Züge und eine bessere KI.",
            "Die Bosse von Dragon Quest IX, neu erdacht. Sie haben neue Aktionen und Fähigkeiten, und manche Kämpfe haben "
            "mehrere Phasen, also muss man sich auf jeden Boss vorbereiten. Jede Berufung lernt auch eine neue Fähigkeit. "
            "Alles andere ist wie in Rebalanciert+. Für alle, die das Original schon gespielt haben und etwas Neues wollen."]),
    "it": ("Difficoltà", "Difficoltà", ("Base", "Equil.", "Equil.+", "Reimag."),
           ["Livelli, abilità, incantesimi e nemici originali, con qualsiasi gruppo.",
            "Il DQ9 Balance Update Patch di Einlanzer0 (2.2), senza alcuni errori della patch, come i paladini che "
            "imparano Mono superdifesa al livello 50. Corregge solo "
            "l<1>equilibrio del gioco originale, per un massimo di quattro eroi con una sola vocazione.",
            "Il Balance Update Patch e le modifiche di Water insieme, per un massimo di sei eroi. Tutti possono avere una "
            "seconda vocazione, con le passive, gli incantesimi e le armi di entrambe. Ogni vocazione ha una sua passiva, "
            "tre armi e statistiche, abilità e incantesimi modificati. Ci sono dieci nuovi incantesimi. La maggior parte "
            "delle armi si può usare in coppia, e i paladini possono portare due scudi. I boss hanno statistiche "
            "migliori, turni extra e un<1>IA migliore.",
            "I boss di Dragon Quest IX, reinventati. Hanno nuove mosse e abilità, e alcune battaglie hanno più fasi, quindi "
            "bisogna prepararsi per ogni boss. Ogni vocazione impara anche una nuova abilità. Tutto il resto è come in "
            "Equilibrata+. Per chi ha già giocato all<1>originale e vuole qualcosa di nuovo."]),
    "es": ("Dificultad", "Dificultad", ("Original", "Equil.", "Equil.+", "Reimag."),
           ["Los niveles, habilidades, conjuros y rivales originales, con cualquier grupo.",
            "El DQ9 Balance Update Patch de Einlanzer0 (2.2), sin algunos errores, como Fortalecimiento en el nivel 50 "
            "para los paladines. Solo corrige el equilibrio, para un máximo de cuatro héroes con una vocación.",
            "El Balance Update Patch y los cambios de Water juntos, para un máximo de seis héroes. Todos pueden tener una "
            "segunda vocación, con las pasivas, los conjuros y las armas de ambas. Cada vocación tiene una pasiva propia, "
            "tres armas y atributos, habilidades y conjuros modificados. Hay diez conjuros nuevos. La mayoría de las armas "
            "se pueden llevar de dos en dos, y los paladines pueden llevar dos escudos. Los jefes tienen mejores "
            "atributos, turnos extra y una IA mejorada.",
            "Los jefes de Dragon Quest IX, reinventados. Tienen acciones y habilidades nuevas, y algunos combates tienen "
            "varias fases, así que hay que prepararse para cada jefe. Cada vocación aprende también una habilidad nueva. "
            "Todo lo demás es como en Equilibrada+. Para quienes ya han jugado al original y quieren algo nuevo."]),
}
LINE = 13
# The descriptions have their own layer: tiles from the left edge, how far down the first line is, and how far
# apart the lines are. Three lines show at a time, the code moves the rest up slowly.
ABOUT_WIDE, ABOUT_Y, ABOUT_LINE, ABOUT_ROWS = 28, 4, 14, 11
# Build 161 draws only the lines that show, so its tiles are for this many rows and come again and again in the map. The
# descriptions are kept line by line, each with as many rows of pixels as the letters have.
RING, LETTERS = 8, 10


class Font:
    """One of the game's fonts: an index with each letter's place and width, and one bit for each pixel."""

    def __init__(self, index, data):
        assert index[:4] == b"1.1\0" and data[:4] == b"1.0\0"
        count, pairs, kerning, entries = struct.unpack_from("<4I", index, 4)
        self.wide, self.high = struct.unpack_from("<2H", data, 4)
        self.pixels, self.letters = data[struct.unpack_from("<I", data, 12)[0]:], {}
        for n in range(count):
            name, size, _, place = struct.unpack_from("<IBBH", index, entries + 8 * n)
            self.letters[index[name:index.index(b"\0", name)].decode("latin1")] = n, (size ^ 128) - 128, place
        self.kerning = {(index[at], index[at + 1]): (index[at + 2] ^ 128) - 128
                        for at in range(kerning, kerning + 4 * pairs, 4)}

    def lay(self, text):
        """The width of a line, and the pixels of its letters."""
        x, before, pixels = 0, 255, []
        while text:
            if text[0] == " ":
                name, n, size, place = " ", 255, 2, 0
            else:
                name = next(text[:size] for size in range(9, 0, -1) if text[:size] in self.letters)
                n, size, place = self.letters[name]
                for y in range(self.high):
                    for at in range(size):
                        if self.pixels[self.wide // 8 * y + (place + at >> 3)] >> 7 - (place + at & 7) & 1:
                            pixels.append((x + at, y))
            x += self.kerning.get((before & 255, n & 255), 0) + size + 1
            text, before = text[len(name):], n
        return x - 1, pixels

    def lines(self, text, width):
        """Broken into as few lines as possible, and those about as long as each other."""
        def broken(width):
            done = []
            for word in text.split():
                if done and self.lay(done[-1] + " " + word)[0] <= width:
                    done[-1] += " " + word
                else:
                    done.append(word)
            return done

        best = broken(width)
        while len(broken(width - 1)) == len(best) and width > 40:
            width -= 1
        return broken(width)


ANI = "data/ani/bg_cm_{}.gp2"
BODY, KEY, FAINT, DONE, WHITE, YELLOW = 0x0C63, 0x1CE7, 0x3DEF, 0x739C, 0x7FFF, 0x03FF
SHAPES = {(0, 0): (8, 8), (0, 1): (16, 16), (1, 0): (16, 8), (1, 1): (32, 8), (1, 2): (32, 16), (2, 0): (8, 16)}


def _part(data, name, kind):
    """One part of a picture file: its name comes first, then the part itself."""
    return data[data.index(kind, data.index(name.encode() + b".")):]


def _picture(data, chars, screen, palette):
    """A screen as rows of colours, None where it's see-through."""
    chars, screen, palette = (_part(data, name, kind) for name, kind in
                              ((chars, b"CHAR"), (screen, b"SCRN"), (palette, b"PALT")))
    colours, (wide, high) = struct.unpack_from("<256H", palette, 12), struct.unpack_from("<2H", screen, 4)
    rows = [[None] * (8 * wide) for _ in range(8 * high)]
    for n, cell in enumerate(struct.unpack_from(f"<{wide * high}H", screen, 16)):
        tile = chars[16 + (cell & 1023) * 32:][:32]
        for at in range(64):
            pixel = tile[at >> 1] >> (at & 1) * 4 & 15
            if pixel:
                x, y = at & 7 ^ (7 if cell & 0x400 else 0), at >> 3 ^ (7 if cell & 0x800 else 0)
                rows[n // wide * 8 + y][n % wide * 8 + x] = colours[(cell >> 12) * 16 + pixel]
    return rows


def _palettes(data, name):
    """The palettes of a picture file, without the see-through colour."""
    part = _part(data, name, b"PALT")
    return [frozenset(struct.unpack_from("<15H", part, 14 + 32 * n)) for n in range(16)]


def _sprites(data, name, language):
    """The creator's small pictures, as {(x, y): colour}."""
    at = data.index(b"RAHC", data.index(f"{name}_chara{language}.NCGR".encode()))
    tiles = data[at + 32:at + 32 + struct.unpack_from("<I", data, at + 24)[0]]
    colours = data.index(b"TTLP", data.index(f"{name}_pltt.NCLR".encode())) + 24
    cells = data.index(b"KBEC", at)
    count, start = struct.unpack_from("<H2xI", data, cells + 8)
    pictures, start = [], cells + 8 + start
    for n in range(count):
        parts, place = struct.unpack_from("<H2xI", data, start + 8 * n)
        picture = {}
        for part in reversed(range(parts)):
            a, b, c = struct.unpack_from("<3H", data, start + 8 * count + place + 6 * part)
            wide, high = SHAPES.get((a >> 14, b >> 14), (0, 0))
            for y in range(high):
                for x in range(wide):
                    tile = (c & 1023) + (y >> 3) * (wide >> 3) + (x >> 3)
                    pixel = tiles[tile * 32 + (y & 7) * 4 + ((x & 7) >> 1)] >> (x & 1) * 4 & 15
                    if pixel:
                        u, v = (wide - 1 - x if b & 0x1000 else x), (high - 1 - y if b & 0x2000 else y)
                        picture[u + (b & 511 ^ 256) - 256, v + (a & 255 ^ 128) - 128] = struct.unpack_from(
                            "<H", data, colours + (c >> 12) * 32 + pixel * 2)[0]
        pictures.append(picture)
    return pictures


class _Canvas:
    def __init__(self, rows):
        self.rows = [list(row) for row in rows]

    def copy(self):
        return _Canvas(self.rows)

    def fill(self, x, y, wide, high, colour):
        for row in self.rows[y:y + high]:
            row[x:x + wide] = [colour] * wide

    def paste(self, rows, x, y, box=None):
        """Another picture, or the box (x, y, width, height) of it."""
        left, top, wide, high = box or (0, 0, len(rows[0]), len(rows))
        for v in range(high):
            for u in range(wide):
                if rows[top + v][left + u] is not None:
                    self.rows[y + v][x + u] = rows[top + v][left + u]

    def put(self, sprite, x, y):
        for (u, v), colour in sprite.items():
            self.rows[y + v][x + u] = colour

    def write(self, font, text, x, y, colour, align=0):
        """align: 0 from the left, 1 around the middle, 2 up to the right."""
        wide, pixels = font.lay(text)
        for u, v in pixels:
            self.rows[y + v][x - align * wide // 2 + u] = colour


ROWS, ROW_Y, ROW_X = 4, 48, 13              # The list on the top screen, and where its cells start
OWN = 5                                     # Palettes for what the game's own don't cover


class Pages:
    """Both screens in one language."""

    def __init__(self, read, archive, language, build=156):
        def member(name, end=""):
            return bytes(dict(archive(read(ANI.format(name)))[1])[f"bg_cm_{name}{end}.pac"])

        def page(name, end=""):
            raw = read(ANI.format(name))
            names = [name for name, _ in archive(raw)[1]]
            return looks._Page(raw, archive, names.index(f"bg_cm_{name}{end}.pac"))

        coded = lambda text: enc(text) if isinstance(text, str) else type(text)(coded(part) for part in text)
        title, note, choices = TEXT[language]
        if build > 156:
            note, choices = NOTES[language], (*choices[:-1], DIFFICULTIES[language])
        self.title, self.note, self.pages = coded((title, note, choices))
        self.about_wide = 208 if build == 156 else 216
        self.names = coded(difficulties.NAMES[language]) if build > 156 else ()
        self.colon = " :" if language == "fr" else ":"
        self.sans, self.serif = (Font(read(f"data/pack_lv5/fi_{font}.bin"), read(f"data/pack_lv5/fd_{font}.bin"))
                                 for font in ("s7", "me"))
        sprites = bytes(dict(archive(read("data/ani/cell_cm.gp2"))[1])[f"cell_cm_{language}.pac"])
        self.finger = _sprites(sprites, "cm_cellobj_mainscr", "")[0]
        small = _sprites(sprites, "cm_cellobj_subscr", f"_{language}")
        self.confirm, self.back, self.tabs, self.corners = small[9], small[10], small[11:15], small[21:25]
        self._make_top(member("ms", f"_{language}"), member("msbg"))
        self.known = [palette for name, end, part in (("fig_m", "", "cm_figure_man_pltt"), ("sx", f"_{language}", "cm_sex_pltt"))
                      for palette in _palettes(member(name, end), part)]
        # The number in front of a page's name is on four of the creator's pages. The figure page's window has
        # the right width, and the first page shows the paper without one.
        numbers = page("sx", f"_{language}"), page("fig_m"), page("ht_m"), page("hc")
        rows = lambda picture: [[red | green << 5 | blue << 10 for *_, red, green, blue in row] for row in picture]
        self.numbers = [rows(one.picture()) for one in numbers]
        self.paper = _Canvas(rows(looks._taller(numbers[1], numbers[0])))
        self.paper.fill(15, 36, 226, 120, BODY)
        self.paper.fill(18, 33, 220, 126, BODY)
        first = self.numbers[0]             # Numbers 1 to 4 move to where 5 to 8 are
        self.paper.paste(first, 184, 8, (120, 8, 64, 24))
        self.paper.paste(first[::-1], 120, 8, (80, 8, 64, 24))      # The paper's lower edge is as light
        for row in self.paper.rows[8:27]:   # A little more room for the name
            row[88:109] = [row[87]] * 10 + row[88:99]

    def _make_top(self, main, back):
        """The list with four rows instead of eight, without its letters. Those make way for what's next to them."""
        rows = _picture(main, "cm_mainscr_chara", "cm_mainscr", "cm_mainscr_pltt")
        top = self.top = _Canvas(rows)
        letter = lambda colour: min(colour >> by & 31 for by in (0, 5, 10)) > 8
        for x, y, wide, high in ((8, 4, 240, 16), (116, 40, 132, 136)):
            for v in range(y, y + high):
                row = rows[v]
                top.rows[v][x:x + wide] = [row[min((other for other in range(x, x + wide) if not letter(row[other])),
                                                   key=lambda other: abs(other - u))] if letter(row[u]) else row[u]
                                           for u in range(x, x + wide)]
        plain = _picture(back, "cm_mainscr_back_chara", "cm_mainscr_back", "cm_mainscr_back_pltt")
        top.paste(plain, 104, 120, (104, 120, 152, 72))
        top.paste(rows, 112, 115, (112, 179, 144, 5))
        self.known_top = _palettes(main, "cm_mainscr_pltt") + _palettes(back, "cm_mainscr_back_pltt")

    def heading(self):
        """The letters have their own layer on the top screen, and this is the first line."""
        screen = _Canvas([[None] * 256 for _ in range(192)])
        screen.write(self.serif, self.title, 128, 7, WHITE, 1)
        return screen

    def row(self, row, value, current):
        """A row of the list."""
        screen, y, colour = _Canvas([[None] * 256 for _ in range(192)]), ROW_Y + 16 * row, YELLOW if current else WHITE
        name, _, choices, _ = self.pages[row]
        screen.write(self.serif, str(row + 1), 124, y, colour)
        screen.write(self.serif, name + self.colon, 136, y, colour)
        screen.write(self.sans, choices[value], 247, y, colour, 2)
        if current:
            screen.put(self.finger, 108, y - 4)
        return screen

    def page(self, number, value):
        """A page on the bottom screen."""
        name, heading, choices, _ = self.pages[number]
        screen = self.paper.copy()
        screen.paste(self.numbers[number], 15, 9, (15, 9, 12, 13))
        screen.fill(29, 10, 74, 12, BODY)
        screen.write(self.sans, name, 66, 10, WHITE, 1)
        for row in screen.rows[10:22]:      # The pages before this one
            row[184:184 + 16 * number] = [DONE if colour == FAINT else colour for colour in row[184:184 + 16 * number]]
        screen.put(self.tabs[number], 184 + 16 * number, 8)
        screen.write(self.serif, heading, 128, 40, WHITE, 1)
        wide = {3: 64, 4: 48, 5: 36}[len(choices)]
        x, y = 128 - (wide * len(choices) + 6 * (len(choices) - 1)) // 2, 60
        for n, choice in enumerate(choices):
            screen.fill(x, y, wide, 16, KEY)
            screen.write(self.serif, choice, x + wide // 2, y + 2, YELLOW if n == value else WHITE, 1)
            if n == value:
                for corner, (u, v) in zip(self.corners, ((-5, -5), (wide - 3, -5), (-5, 12), (wide - 3, 12))):
                    screen.put(corner, x + u, y + v)
            x += wide + 6
        screen.fill(24, 128, 208, 1, 0x318C)
        lines = self.sans.lines(self.note, 222)
        assert len(lines) == 2, lines
        for n, line in enumerate(lines):
            screen.write(self.sans, line, 128, 133 + LINE * n, DONE, 1)
        screen.put(self.confirm, 142, 169)
        if number:
            screen.put(self.back, 200, 169)
        return screen

    def about(self, number, value):
        """A description: how many lines it has, and one bit for each pixel, tile by tile."""
        lines = self.sans.lines(self.pages[number][3][value], self.about_wide)
        if self.names:
            return self.listed([self.names[value], *lines] if number == ROWS - 1 else lines, number == ROWS - 1)
        dots = {(ABOUT_WIDE * 4 - self.sans.lay(line)[0] // 2 + x, ABOUT_Y + ABOUT_LINE * n + y)
                for n, line in enumerate(lines) for x, y in self.sans.lay(line)[1]}
        rows = max(y for _, y in dots) // 8 + 1
        assert rows <= ABOUT_ROWS, lines
        return len(lines), bytes(sum(((8 * u + x, 8 * v + y) in dots) << x for x in range(8))
                                 for v in range(rows) for u in range(ABOUT_WIDE) for y in range(8))

    def listed(self, lines, named):
        """The same line by line. A difficulty's full name is the first one, and only those can have more than three."""
        assert len(lines) <= (15 if named else 3), lines
        bits = b""
        for line in lines:
            wide, dots = self.sans.lay(line)
            left = ABOUT_WIDE * 4 - wide // 2
            assert wide <= self.about_wide and all(y < LETTERS for _, y in dots), line
            bits += bytes(sum(((8 * u + x - left, y) in dots) << x for x in range(8))
                          for y in range(LETTERS) for u in range(ABOUT_WIDE))
        return len(lines), bits + bytes(-len(bits) % 16)


def _apart(a, b):
    """How different two colours are."""
    return sum(((a >> by & 31) - (b >> by & 31)) ** 2 for by in (0, 5, 10))


class _Tiles:
    """Turns canvases into tiles, and into 16 palettes of 15 colours. The palettes of the game's own pictures
    come first, as those pictures are cut the same way."""

    def __init__(self, canvases, known):
        self.numbers, self.data, self.changed, self.cells_known = {}, [], 0, {}
        left = {frozenset(self._cut(canvas, x, y)) - {None}
                for canvas in canvases for y in range(0, 192, 8) for x in range(0, 256, 8)}
        palettes = []
        while len(palettes) < 16 - OWN:
            best = max(known, key=lambda palette: (sum(colours <= palette for colours in left), sorted(palette)))
            covered = {colours for colours in left if colours <= best}
            if not covered:
                break
            palettes.append(set().union(*covered))
            left -= covered
        # What would lose the most goes first
        while left:
            loss = {colours: min(sum(min(_apart(a, b) for b in palette) for a in colours - palette) for palette in palettes)
                    for colours in left}
            colours = max(left, key=lambda colours: (loss[colours], sorted(colours)))
            left.remove(colours)
            fits = [palette for palette in palettes if len(palette | colours) <= 15]
            if fits:
                min(fits, key=lambda palette: len(palette | colours) - len(palette)).update(colours)
            elif len(palettes) < 16 and len(colours) <= 15:
                palettes.append(set(colours))
        self.palettes = [sorted(palette) for palette in palettes]

    @staticmethod
    def _cut(canvas, x, y):
        return tuple(colour for row in canvas.rows[y:y + 8] for colour in row[x:x + 8])

    def cell(self, canvas, x, y):
        """The number for one place on the screen. Flipped versions of a tile share it, and the few tiles that
        fit in none of the palettes take the closest one."""
        tile = self._cut(canvas, x, y)
        if tile in self.cells_known:
            return self.cells_known[tile]
        best = None
        for n, palette in enumerate(self.palettes):
            near = {colour: min(palette, key=lambda other: _apart(colour, other)) for colour in set(tile) - {None}}
            off = sum(_apart(colour, near[colour]) for colour in tile if colour is not None)
            if best is None or off < best[0]:
                best = off, n, near
        off, n, near = best
        self.changed = max(self.changed, off)
        pixels = tuple(0 if colour is None else self.palettes[n].index(near[colour]) + 1 for colour in tile)
        for flip in range(4):
            turned = tuple(pixels[at ^ (7 if flip & 1 else 0) ^ (56 if flip & 2 else 0)] for at in range(64))
            if turned in self.numbers:
                break
        else:
            flip, turned = 0, pixels
            self.numbers[pixels] = len(self.data)
            self.data.append(bytes(pixels[at] | pixels[at + 1] << 4 for at in range(0, 64, 2)))
        self.cells_known[tile] = self.numbers[turned] | flip << 10 | n << 12
        return self.cells_known[tile]

    def cells(self, canvas, x=0, y=0, wide=32, high=24):
        return [self.cell(canvas, 8 * u, 8 * v) for v in range(y, y + high) for u in range(x, x + wide)]


FILE = "water/new_game/{}.gp2"
TOP_GAP, LAST_START = 64, 160       # Tiles that aren't free
ABOUT_TILE = 672                    # The first tile of a description


def _file(pages):
    """Everything for one language."""
    states = [(number, value) for number, page in enumerate(pages.pages) for value in range(len(page[2]))]
    heading = pages.heading()
    rows = [pages.row(number, value, current) for number, value in states for current in (False, True)]
    top = _Tiles([pages.top, heading, *rows], pages.known_top)
    move = lambda cells: struct.pack(f"<{len(cells)}H", *(cell + (TOP_GAP if cell & 1023 >= 512 else 0) for cell in cells))
    back, head = move(top.cells(pages.top)), move(top.cells(heading))
    assert all(y >= ROW_Y for number in range(ROWS) for y, line in enumerate(pages.row(number, 0, True).rows)
               for colour in line if colour is not None)
    strips = b"".join(move(top.cells(row, ROW_X, ROW_Y // 8 + 2 * number, 18, 2))
                      for (number, _), pair in zip(states, zip(rows[::2], rows[1::2])) for row in pair)

    # The first three pages share a set of tiles, the last one has its own.
    screens = [pages.page(*state) for state in states]
    bottom, maps, sets = _Tiles(screens, pages.known), b"", []
    for last in (False, True):
        bottom.numbers, bottom.data, bottom.cells_known = {}, [], {}
        for (number, _), screen in zip(states, screens):
            if (number == ROWS - 1) == last:
                maps += struct.pack("<768H", *(cell + LAST_START * last for cell in bottom.cells(screen)))
        sets.append(b"".join(bottom.data))
    top_tiles = b"".join(top.data)
    # The first colour is behind everything. On the lower screen it's the window's, for the text that isn't there yet.
    colours, colours2 = (b"".join(struct.pack("<16H", behind, *palette, *[0] * (15 - len(palette))) for palette in one.palettes)
                         for one, behind in ((top, 0), (bottom, BODY)))
    # The descriptions go into two gaps, and what's left over behind the last page's tiles. For each choice there's where its
    # description is, and in the lowest three bits (four in Build 161) how many lines it has. The layer's tiles are in order,
    # and the code draws them from the bits.
    blank = 0x06210000 + 32 * (ABOUT_TILE - 1)
    gaps = [[0x0600A400, 0x0600C000, b""], [0x0620D800, 0x0620E800, b""], [0x06211400 + len(sets[1]), blank, b""]]
    places = {}
    texts = {state: pages.about(*state) for state in states}
    for count, bits in sorted(set(texts.values()), key=lambda text: (-len(text[1]), text)):
        gap = next(gap for gap in gaps if gap[0] + len(gap[2]) + len(bits) <= gap[1])
        places[count, bits] = gap[0] + len(gap[2]) | count
        gap[2] += bits
    white = next(n for n, palette in enumerate(bottom.palettes) if WHITE in palette)
    layer = [ABOUT_TILE - 1] * 0x3D0
    for at in range(ABOUT_WIDE * (2 * RING if pages.names else ABOUT_ROWS)):
        layer[at // ABOUT_WIDE * 32 + at % ABOUT_WIDE] = ABOUT_TILE + (at % (ABOUT_WIDE * RING) if pages.names else at) | white << 12
    layer = struct.pack(f"<976H{len(states) + 1}I", *layer, *(places[texts[state]] for state in states),
                        bottom.palettes[white].index(WHITE) + 1)
    # Where each part goes, and how much fits there. All of this is free while the creator is open.
    parts = ((0x06004000, 0x4000, top_tiles[:512 * 32]), (0x06008800, 0x1C00, top_tiles[512 * 32:]),
             (0x0600D000, 0x600, back), (0x0600D800, 0x600, head), (0x0600E000, 0x600, head),
             (0x06208000, 0x5000, sets[0]), (0x06211400, blank - 0x06211400, sets[1]), (blank, 32, bytes(32)),
             (0x0620D000, 0x800, layer), *((at, end - at, data) for at, end, data in gaps[:2] + [gap for gap in gaps[2:] if gap[2]]),
             (0x06218C00, 0x7400, maps + strips), (0x05000000, 512, colours), (0x05000400, 512, colours2))
    for _, room, data in parts:
        assert len(data) <= room and not len(data) % 4, (len(data), room)
    return b"".join(struct.pack("<2I", at, len(data)) + data for at, _, data in parts) + bytes(4)


def _archive(name, data):
    """An archive with one file, the way the game's own ones are."""
    packed = struct.pack("<I", len(data) << 3 | 1) + looks._lz(data)
    packed += bytes(-len(packed) % 4)
    text = name.encode() + b"\0"
    text += bytes(-len(text) % 4)
    names, start = 24 + 12, 24 + 12 + 4 + len(text)
    return (struct.pack("<4s6H2I", b"GPC2", 1, 5, names // 4, start // 4, 3, len(text) // 4, len(packed) // 4, 12 << 3)
            + struct.pack("<3I", zlib.crc32(name.encode()), 0, len(packed)) + struct.pack("<I", len(text) << 3) + text + packed)


CODE, CODE_END = 0x027B04E4, 0x027B0B78     # Build 79's code for a second vocation, which later builds replaced
MORE, MORE_END, MORE_OLD = 0x027B1AF4, 0x027B1EE4, 0xB2152020     # An old damage function, which Build 141 replaced
MORE161, MORE161_END = 0x026FFA00, 0x02700000   # The end of the extra memory, behind what two_weapons.py puts there


def _build(zig, work, source, choice, place):
    """The code, in the short form of instructions (Thumb), its second part, and where its three functions are."""
    folder = work / source.stem
    folder.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env.setdefault("ZIG_GLOBAL_CACHE_DIR", str(work / "zig-global"))
    env.setdefault("ZIG_LOCAL_CACHE_DIR", str(work / "zig-local"))

    def run(*args):
        subprocess.run([str(zig), *map(str, args)], check=True, env=env)

    run("cc", "-target", "thumb-freestanding-eabi", "-mcpu=arm946e_s", "-mthumb", "-Oz", "-fno-builtin",
        "-ffreestanding", "-fno-stack-protector", "-fno-unwind-tables", "-fno-asynchronous-unwind-tables",
        "-fno-jump-tables", "-Wall", "-Wextra", "-Werror", "-c", source, "-o", folder / "new_game.o")
    (folder / "new_game.ld").write_text(f"""choice = {choice:#x};
SECTIONS {{
  . = {CODE:#x}; .text : {{ KEEP(*(.start)) *(.text .text.*) *(.rodata .rodata.*) *(.data .data.*) *(.bss .bss.*) . = ALIGN(4); }}
  . = {place:#x}; .more : {{ *(.more) *(.more.data) . = ALIGN(4); }}
  /DISCARD/ : {{ *(.ARM.*) *(.comment) *(.note*) *(.eh_frame*) }}
}}
""", encoding="utf-8")
    run("ld.lld", "-T", folder / "new_game.ld", folder / "new_game.o", "-o", folder / "new_game.elf")
    for name in ("text", "more"):
        run("objcopy", "-O", "binary", f"--only-section=.{name}", folder / "new_game.elf", folder / f"new_game_{name}.bin")
    code, more = ((folder / f"new_game_{name}.bin").read_bytes() for name in ("text", "more"))
    entries = struct.unpack_from("<3I", code)
    assert all(entry & 1 for entry in entries)
    return code, more, [entry - 1 for entry in entries]


def apply(source, zig, work, mod, language, build=156, earlier=None):
    """Returns the code it wrote and its places, which Build 161 finds and replaces."""
    asm, rom = mod.asm, mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    arm9, ovs = bytearray(rom.arm9), rom.loadArm9Overlays()
    resident, creator = LOADER - _section(arm9, LOADER), bytearray(ovs[9].data)

    files = {}
    # The game reads the French file in French and the English one in any other language.
    for slot, own in (("en", language if language != "fr" else "en"), ("fr", "fr")):
        files[slot] = _file(Pages(rom.getFileByName, mod.archive, own, build))
        packed = _archive("pages.pac", files[slot])
        # The game reads the file into one buffer and unpacks it right behind. It can be this small.
        assert len(packed) + len(files[slot]) <= 0x28000, (len(packed), len(files[slot]))
        assert mod.archive(packed) == (0, [("pages.pac", files[slot])])
        files[slot] = packed
    water = next(folder for name, folder in rom.filenames.folders if name == "water")
    people = "female male" if build == 156 else "female male female2 male2"
    for slot, moves in zip(people.split(), hero_moves.files(rom.getFileByName, mod.archive, mod.ndspy, build), strict=True):
        files[slot] = _archive("hero.pac", moves)
    folder, name = FILE.split("/")[1:]
    names = [name.format(slot) for slot in files]
    if earlier:
        place = next(place for title, place in water.folders if title == folder)
        assert place.files == names[:len(place.files)] and place.firstID + len(place.files) == len(rom.files)
        place.files, rom.files[place.firstID:] = names, files.values()
    else:
        water.folders.append((folder, mod.ndspy.fnt.Folder(files=names, firstID=len(rom.files))))
        rom.files += files.values()

    code, more, (start, step, closed) = _build(zig, work, mod.NATIVE / f"new_game{build}.c", STATE + 4,
                                              MORE161 if earlier else MORE)
    at = CODE + len(code)
    code += asm(f"cmp r0,#0x10; bne 0x02187b00; mov r0,sl; blx {step}; b 0x02187b00", at)
    before = CODE + len(code)
    code += asm(f"push {{r0,r1,r2,r3,ip,lr}}; blx {closed}; pop {{r0,r1,r2,r3,ip,lr}}; b 0x0202fed8", before)
    assert len(code) <= CODE_END - CODE, len(code)
    # The function before ends with this address, and Build 79's next one that's still in use starts at the end.
    assert arm9[CODE - 4 - resident:][:4] == struct.pack("<I", 0x02083CB0)
    if earlier:
        code = code.ljust(len(earlier["code"]), b"\0")
        for place, old in ((CODE, earlier["code"]), (MORE, earlier["more"])):
            assert arm9[place - resident:place - resident + len(old)] == old
        # The second part has a new place, rebalance.py uses the old one
        arm9[MORE - resident:MORE_END - resident] = bytes(MORE_END - MORE)
        assert len(more) <= MORE161_END - MORE161, len(more)
        expand(arm9, MORE161, more, 0)
    else:
        assert len(more) <= MORE_END - MORE, len(more)
        assert arm9[MORE - 8 - resident:][:4] == asm("b 0x027B4000", MORE - 8) and zlib.crc32(arm9[MORE - resident:MORE_END - resident]) == MORE_OLD
        arm9[MORE - resident:MORE - resident + len(more)] = more
    arm9[CODE - resident:CODE - resident + len(code)] = code

    # After Yes, every frame from then on, and right before the empty background
    calls = {0x0218769C: f"blx {start}", 0x02187A3C: f"bne {at}", 0x02184F60: f"bl {before}"}
    before = earlier["calls"] if earlier else {0x0218769C: "bl 0x021855dc", 0x02187A3C: "bne 0x02187b00", 0x02184F60: "bl 0x0202fed8"}
    for place, new in calls.items():
        mod._patch_buf142(creator, ovs[9].ramAddress, place, asm(before[place], place), asm(new, place), "new game questions")
    ovs[9].data = bytes(creator)
    rom.files[ovs[9].fileID] = ovs[9].save(compress=ovs[9].compressed)
    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(ovs)
    rom.arm9 = bytes(arm9)
    rom.saveToFile(str(source))
    return {"code": bytes(code), "more": more, "calls": calls}
