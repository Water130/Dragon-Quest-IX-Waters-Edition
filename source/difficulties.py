"""Build 162: the tables of the four difficulties: levels, moves, skill trees, spell lists and enemies. Rebal.+ has the
game's own files. Original and Rebalanced get their own folder with a copy of every table, Reimagined one with what its
bosses are and do, and native/difficulty156.c opens the one that belongs to the difficulty.

  water/o  Original: the tables of the clean game
  water/r  Rebalanced: the same with the numbers in balance_patch.py
  water/w  Rebal.+ and Reimagined: only what goes back into memory after one of the others
  water/b  Reimagined: its enemies and what they do in battle

Rebalanced+'s tables are Rebalanced's with what PLUS adds, Water's skill points, trees, EXP and drops, and the ten new spells."""
import os
import re
import struct
import subprocess

import balance_patch as patch
import boss_story
import quest_markers
from euro152 import col, repack
from formats import archive, tagged
from modifiers import LOADER, _section
from rebalance import expand

TABLES = ["actdt_a.gp2", "actdt_b.gp2", "mon_btldata.nat", "mon_moddata.nat", "skilltable.bin", "spelltable.bin",
          "mons_info2.nat", *(f"level{n}.bin" for n in range(1, 13))]
# The names of what skill points give, on their page and in the list of someone's skills, and the messages about them
TEXTS = ["sklname.gp2", "sta_skl.gp2", "str_gskl.gp2"]
FOLDERS = "or"
DIGITS = "0123456789abcdefghijklmnopqrstuvwxyz"

# Mistakes in the patch, and what Rebalanced has instead. None is the value of the clean game.
LEFT_OUT = {
    "growth": {(9, "deftness", 44): 40, (10, "might", 86): 330, (10, "might", 87): 334},
    "moves": {90: {"limit": 1499}},     # Twin Dragon Lash, 9691 in the patch. The others in its group have 1499
    "spells": {9: {38: 2}},             # Paladins learned Buff at 50, long after Kabuff
    "monsters": {
        0: {"fire": None},                                             # Slime
        1: None, 3: None, 8: None,                                     # She-slime, Dracky, Funghoul
        97: {"defence": None},                                         # Mummy boy
        133: {"attack": None, "defence": None},                        # Boppin' badger
        199: {"attack": None},                                         # Equinox, 1 in the patch
        **{row: {"dark": 125} for row in (332, 351, 352, 353, 354)},   # Baramos, 255 in the patch
        # Metal monsters: the same as on the map, where this table isn't used
        **{row: {"hp": hp, "death": None, "confusion": None, "fizzle": None, "stun": None, "charm": None}
           for row, hp in ((2, 3), (26, 5), (65, 4), (167, None), (277, 5), (278, None), (280, 3))},
    },
    "map": {166: None},    # King cureslime, surely meant for the Metal king slime below it
}

# Water's ten new spells. Seven of them go in the list in native/rebalance156.c, a vocation has room for 20 here.
NEW_SPELLS = {2: {61: 8, 62: 30}, 11: {67: 64}}
OTHER_SPELLS = [(2, 65, 55), (3, 71, 10), (3, 25, 34), (3, 68, 66), (10, 66, 46), (10, 69, 72), (2, 70, 68)]

# What Rebal.+ and Reimagined change on top
PLUS = {
    "moves": {
        49: {"mp": 10},                   # Oomph
        190: {"mp": 24},                  # Caster Sugar, for the whole party like in the patch
        77: {"mp": 6, "limit": 1499, "once": True},     # Victimiser
        # These hit only once, also with two weapons or a Falcon knife earring: Assassin's Stab, Persecutter,
        # Whopper Chop and Gigathrow. From Build 182 on, thief.py lets Victimiser and Persecutter hit more often again.
        **{move: {"once": True} for move in (78, 80, 114, 127)},
        108: {"mp": 8},                   # Hustle Dance
        215: {"mp": 0},                   # Jack's Knack, or nobody without MP could change vocation
    },
    "spells": {
        5: {32: 4, 63: 12},     # Thief: Squelch, Evac
        6: {38: 6, 46: 40},     # Minstrel: Buff, Oomph
        8: {46: 34, 41: 22},    # Armamentalist: Oomph, Kasap
        11: {30: 38},           # Luminary: Multiheal
    },
    # Greygnarl and Malroth can't be confused, like in the original: a confused enemy can knock itself out at once.
    "monsters": {row: {"confusion": 0} for row in (320, 417, 418, 331, 347, 348, 349, 350)},
}

# The Thief's own skills in Rebal.+ and Reimagined: Treasure Eye Land instead of Nose for Treasure at 42 points, and at 100
# Dually Deadly from Dragon Quest XI. The second weapon then does full damage while Thief is one of the two vocations, see
# native/two_weapons156.c. The Spanish name is the one of Dragon Quest XI, the French, German and Italian are drafts.
AT_42, AT_100, TREASURE_EYE_LAND = 159, 163, 213
LEARNS = 23     # A new message, the game has them up to 22
DUALLY_DEADLY = {"en": ("Dually Deadly", "<Cap><ACTOR> learns Dually Deadly!"),
                 "fr": ("Ambidextrie", "<Cap><ACTOR> apprend Ambidextrie<!>"),
                 "de": ("Beidh<:a>ndigkeit", "<Cap><ACTOR> erlernt das Talent Beidh<:a>ndigkeit!"),
                 "it": ("Ambidestria", "<Cap><ACTOR> impara Ambidestria!"),
                 "es": ("Doble mortal", "<Cap><ACTOR> aprende Doble mortal.")}


# Strength of the Minstrel and Luminary at level 99, for Water's 360 and 320. The patch has 236 and 178.
STRENGTH, SHARE = (6, 11), (295, 360)


def growth(jumps):
    """All natural stats of the patch, 99 values each. `jumps` are the steps that aren't in the short form."""
    result = {}
    for vocation, stats in patch.GROWTH.items():
        for name, (value, steps) in stats.items():
            values = [value]
            for level, step in enumerate(steps, 2):
                key = vocation, name, level
                values.append(jumps[key] if key in jumps else values[-1] + DIGITS.index(step))
            result[vocation, name] = values
    return result


def _records(data, tag):
    """Where the numbers of every record with this tag start"""
    for record in tagged(data)["records"]:
        if record["tag"] == tag:
            yield record["offset"] + 4 + (len(record["types"]) // 2 - 1 + 3) // 4 * 4, record["values"]


def _level(data, vocation, stats):
    data = bytearray(data)
    for row, (at, values) in enumerate(_records(bytes(data), 102)):
        assert list(struct.unpack_from(f"<{len(values)}I", data, at)) == values
        for (who, name), new in stats.items():
            if who == vocation:
                struct.pack_into("<I", data, at + 4 * patch.STATS.index(name), new[row])
    return bytes(data)


def _moves(data, clean, changes, priority):
    """An archive with one table of moves per language. Water's new moves and texts stay, the numbers are the clean
    game's with `changes` on top. With `priority` three skills still go first in a round, like in Water's."""
    head = bytearray(data)
    files, old = archive(data)[1], archive(clean)[1]
    for (name, new), (same, before) in zip(files, old):
        assert name == same
        at = head.index(new)
        if "actdt" not in name:         # The formulas: Water's has two stronger ones, and ten for its own moves
            if not priority:
                head[at + 4:at + len(before)] = before[4:]
            continue
        first = {}
        for i in range(struct.unpack_from("<I", before)[0] & 4095):
            words = struct.unpack_from("<15I", before, 4 + 60 * i)
            first[words[1] & 4095] = words
        for i in range(struct.unpack_from("<I", new)[0] & 4095):
            place = at + 4 + 60 * i
            words = list(struct.unpack_from("<15I", head, place))
            number = words[1] & 4095
            if number in first:
                words[2] = words[2] & ~255 | first[number][2] & 255
                assert words[5] == first[number][5] and words[7] == first[number][7], number
                if not priority:
                    words[11] = first[number][11]
            change = changes.get(number, {})
            words[2] = words[2] & ~255 | change.get("mp", words[2] & 255)
            words[7] = words[7] & ~0x3FFF | change.get("limit", words[7] & 0x3FFF)
            if change.get("once"):
                words[4] &= ~(1 << 20)
            words[5] = words[5] & ~(15 << 28) | change.get("targets", words[5] >> 28) << 28
            struct.pack_into("<15I", head, place, *words)
    return bytes(head)


def _skills(data, changes):
    data = bytearray(data)
    for at, values in _records(bytes(data), 102):
        if values[0] in changes:
            struct.pack_into("<2I", data, at + 16, *changes[values[0]])
    return bytes(data)


def _spells(data, lists):
    """The table again with other lists, {vocation: [(level, spell)]}. Its records are 16 bytes long: what it is,
    then vocation, spell and level."""
    lines = [(who, spell, level) for who in sorted(lists) for level, spell in lists[who]]
    records = [record for record in tagged(data)["records"] if record["tag"] == 103]
    start, end = records[0]["offset"], struct.unpack_from("<4I", data)[1]
    assert end - start == 16 * len(records) + 4 and data[end - 4:end] == b"\xff" * 4
    kind = data[start:start + 4]
    rows = b"".join(kind + struct.pack("<3I", *line) for line in lines)
    count, _, columns, texts = struct.unpack_from("<4I", data)
    head = struct.pack("<4I", count - len(records) + len(lines), start + len(rows) + 4, columns, texts)
    return head + data[16:start] + rows + data[end - 4:]


def _thief(data):
    data = bytearray(data)
    for at, values in _records(bytes(data), 102):
        if values[0] == AT_42:
            values[3] = values[6] = TREASURE_EYE_LAND
        elif values[0] == AT_100:
            values[3:7], values[8] = [0] * 4, LEARNS
        struct.pack_into(f"<{len(values)}I", data, at, *values)
    return bytes(data)


def _traits(name, data, old, new):
    """One language of sklname.gp2 or sta_skl.gp2 with the patch's numbers in the names. `old` and `new` are what each skill
    gives in the game and in the patch: its message, which also tells natural stats from others, the stat and the number.
    With another stat, the name is the game's own one of a skill that gives that stat."""
    count, start, size, strings = struct.unpack_from("<4I", data)
    rows = {values[0]: (at, values[1]) for at, values in _records(data, 102 if name == "sklname.gp2" else 103)}
    records, words, added = bytearray(data[:start]), data[start:start + size], {}
    for skill, (message, stat, number) in new.items():
        if old[skill] == new[skill]:
            continue
        same = skill if old[skill][:2] == (message, stat) else next(n for n in old if old[n][:2] == (message, stat))
        text = words[rows[same][1]:words.index(b"\0", rows[same][1]) + 1]
        numbers = re.findall(rb"\d+", text)
        if not numbers:         # Like "Critical Hit Rate" with an arrow
            assert same == skill
            continue
        assert numbers == [b"%d" % old[same][2]], (skill, text)
        text = text.replace(numbers[0], b"%d" % number)
        if text not in added:
            added[text] = len(words)
            words += text
        struct.pack_into("<I", records, rows[skill][0] + 4, added[text])
    struct.pack_into("<4I", records, 0, count, start, len(words), strings + len(added))
    result = bytes(records) + words
    return result + b"\xff" * (-len(result) % 16)


def traits(name, data, tables):
    """The names of what skill points give, for the numbers of the patch. The messages take them from the table."""
    if name == "str_gskl.gp2":
        return data
    old, new = ({values[0]: (values[8], *values[4:6]) for _, values in _records(table, 102)} for table in tables)
    parts = {part: _traits(name, table, old, new) for part, table in archive(data)[1] if part[-6:-4] in DUALLY_DEADLY}
    assert len(parts) == 5
    return repack(data, parts)


def _names(name, data, language):
    """One language of a file in TEXTS with the Thief's new skills"""
    count, start, size, strings = struct.unpack_from("<4I", data)
    text, message = (part.encode("ascii") + b"\0" for part in DUALLY_DEADLY[language])
    records, new = bytearray(data[:start]), message if name == "str_gskl.gp2" else text
    if name == "str_gskl.gp2":
        (at, total), = ((at, values[0]) for at, values in _records(data, 102))
        struct.pack_into("<I", records, at, total + 1)
        while records[-4:] == b"\xff" * 4:
            del records[-4:]
        records += records[-12:-8] + struct.pack("<2I", LEARNS, size) + b"\xff" * 4
        records += b"\xff" * (-len(records) % 16)
        count += 1
    else:
        rows = {values[0]: (at, values) for at, values in _records(data, 102 if name == "sklname.gp2" else 103)}
        struct.pack_into("<I", records, rows[AT_42][0] + 4, rows[AT_100][1][1])
        struct.pack_into("<I", records, rows[AT_100][0] + 4, size)
        if name == "sklname.gp2":       # An ability or something else
            struct.pack_into("<I", records, rows[AT_100][0] + 8, 0)
    struct.pack_into("<4I", records, 0, count, len(records), size + len(new), strings + 1)
    result = bytes(records) + data[start:start + size] + new
    return result + b"\xff" * (-len(result) % 16)


def texts(name, data):
    parts = {part: _names(name, table, part[-6:-4]) for part, table in archive(data)[1] if part[-6:-4] in DUALLY_DEADLY}
    assert len(parts) == 5
    for table in parts.values():
        tagged(table)       # Checks the records
    return repack(data, parts)


FIELDS = dict(hp=0x5C, mp=0x5E, attack=0x60, defence=0x62, agility=0x64)
RESISTANCES = ("fire ice wind blast earth dark light weapon dazzle sleep death mp_drain confusion fizzle stun poison "
               "paralysis blunt sap decelerate magic charm").split()


def _monsters(data, changes):
    data = bytearray(data)
    for row, change in changes.items():
        for name, value in change.items():
            if name in FIELDS:
                struct.pack_into("<H", data, 4 + 132 * row + FIELDS[name], value)
            else:
                data[4 + 132 * row + 0x6C + RESISTANCES.index(name)] = value
    return bytes(data)


def _smarter(data):
    """Bosses on the game's highest AI level: they know if they have the MP, and don't use Disruptive Wave when there's
    nothing to wipe. Those with a fixed order of moves get the one below, the game has no such boss on the highest.
    The 18 strongest grotto monsters that are on the lowest level get the one above it, for boss_brain156.c."""
    data = bytearray(data)
    for at in range(4, len(data) - 131, 132):
        if data[at + 0x27] & 16:
            data[at + 0x10] = data[at + 0x10] & ~0x18 | (8 if data[at + 0x10] >> 5 == 3 else 16)
            continue
        grotto = (struct.unpack_from("<H", data, at)[0] & 1023) - 226    # The same ones as in rates()
        if 0 <= grotto < 26 and 0x3F4FC3D >> grotto & 1 and not data[at + 0x10] & 0x18:
            data[at + 0x10] |= 8
    return bytes(data)


def _on_map(data, changes):
    data = bytearray(data)
    for row, hp in changes.items():
        struct.pack_into("<H", data, 4 + 64 * row + 2, hp)
    return bytes(data)


def _without(changes, left_out):
    """What's left of the patch: another value for some numbers, and the clean game's for the ones with None"""
    result = {row: dict(change) for row, change in changes.items()}
    for row, new in left_out.items():
        if new is None:
            result.pop(row)
            continue
        for name, value in new.items():
            if value is None:
                result[row].pop(name, None)
            else:
                result[row][name] = value
    return result


def _with(lists, changes):
    """Spell lists with some spells at another level"""
    result = {who: dict((spell, level) for level, spell in lines) for who, lines in lists.items()}
    for who, new in changes.items():
        result.setdefault(who, {}).update(new)
    return {who: sorted((level, spell) for spell, level in lines.items()) for who, lines in result.items()}


def lists(data):
    result = {}
    for _, (who, spell, level) in _records(data, 103):
        result.setdefault(who, []).append((level, spell))
    return result


def patched(clean):
    """The tables of Rebalanced: the patch without its mistakes"""
    stats = growth({**patch.JUMPS, **LEFT_OUT["growth"]})
    result = {f"level{n}.bin": _level(clean[f"level{n}.bin"], n, stats) for n in range(1, 13)}
    moves = _without(patch.MOVES, LEFT_OUT["moves"])
    for name in ("actdt_a.gp2", "actdt_b.gp2"):
        result[name] = moves
    result["skilltable.bin"] = _skills(clean["skilltable.bin"], patch.SKILLS)
    result["spelltable.bin"] = _spells(clean["spelltable.bin"], _with(patch.SPELLS, LEFT_OUT["spells"]))
    result["mon_btldata.nat"] = _monsters(clean["mon_btldata.nat"], _without(patch.MONSTERS, LEFT_OUT["monsters"]))
    result["mons_info2.nat"] = clean["mons_info2.nat"]
    result["mon_moddata.nat"] = _on_map(clean["mon_moddata.nat"], {row: hp for row, hp in patch.ON_THE_MAP.items() if row not in LEFT_OUT["map"]})
    return result


def _strength(water, rebalanced):
    """Water's steps at a share of their height, never less than the patch"""
    values = [0]
    for ours, least in zip(water, rebalanced):
        values.append(max(values[-1], least, (ours * SHARE[0] * 2 + SHARE[1]) // (2 * SHARE[1])))
    return values[1:]


def _column(data, name):
    return [values[patch.STATS.index(name)] for _, values in _records(data, 102)]


def tables(clean, water):
    """All tables, {letter: {name: data}}. "w" are the ones for Rebal.+, and "b" has what's different in Reimagined."""
    original = {name: clean[name] for name in TABLES}
    rebalanced = patched(clean)
    plus = dict(rebalanced)
    new = _with(patch.SPELLS, LEFT_OUT["spells"])
    for changes in (PLUS["spells"], NEW_SPELLS):
        new = _with(new, changes)
    assert all(len(lines) <= 20 for lines in new.values())
    plus["spelltable.bin"] = _spells(water["spelltable.bin"], new)
    plus["skilltable.bin"] = _thief(rebalanced["skilltable.bin"])
    # Drops and EXP of the enemies are Water's
    enemies = _monsters(water["mon_btldata.nat"], _without(patch.MONSTERS, LEFT_OUT["monsters"]))
    plus["mon_btldata.nat"] = boss_story.stats(_smarter(_monsters(enemies, PLUS["monsters"])))
    plus["mon_moddata.nat"] = _on_map(rebalanced["mon_moddata.nat"], boss_story.hp())
    plus["mons_info2.nat"] = water["mons_info2.nat"]
    for n in range(1, 13):
        name = f"level{n}.bin"
        stats = {(n, "points"): _column(water[name], "points")}
        if n in STRENGTH:
            stats[n, "strength"] = _strength(_column(water[name], "strength"), _column(rebalanced[name], "strength"))
        plus[name] = _level(rebalanced[name], n, stats)
    for name in ("actdt_a.gp2", "actdt_b.gp2"):
        changes = rebalanced[name]
        more = {move: {**changes.get(move, {}), **change} for move, change in PLUS["moves"].items()}
        original[name] = _moves(water[name], clean[name], {}, False)
        rebalanced[name] = _moves(water[name], clean[name], changes, False)
        plus[name] = _moves(water[name], clean[name], {**changes, **more}, True)
    plus["actdt_b.gp2"] = boss_story.moves(plus["actdt_b.gp2"])
    bosses = {"mon_btldata.nat": boss_story.reimagined(plus["mon_btldata.nat"]), "mon_moddata.nat": plus["mon_moddata.nat"],
              "actdt_b.gp2": boss_story.moves(plus["actdt_b.gp2"], boss_story.MOVES)}
    return dict(zip(FOLDERS + "wb", (original, rebalanced, plus, bosses)))


# Build 152 translated the Modifiers menu of Build 151. Its text goes into this build's too, with these for the
# difficulties: three choices and what they do, then four.
CHOICES = {
    "en": ("Auto|Original|Hard", "Original|Rebal.|Rebal.+|Reimag."),
    "de": ("Auto|Original|Schwer", "Original|Rebal.|Rebal.+|Reimag."),
    "it": ("Auto|Base|Alta", "Base|Equil.|Equil.+|Reimag."),
    "es": ("Auto|Original|Alta", "Original|Equil.|Equil.+|Reimag."),
}
# Their full names, for the first line of what they do, here and on the pages of a new game
NAMES = {
    "en": ("Original", "Rebalanced", "Rebalanced+", "Reimagined"),
    "fr": ("Origine", "<'E>quilibr<'e>", "<'E>quilibr<'e>+", "Reimagined"),
    "de": ("Original", "Rebalanciert", "Rebalanciert+", "Reimagined"),
    "it": ("Base", "Equilibrata", "Equilibrata+", "Reimagined"),
    "es": ("Original", "Equilibrada", "Equilibrada+", "Reimagined"),
}
ABOUT = {
    "en": ("Enemies get stronger with a party of four or more.|Enemies keep their original stats.|"
           "Enemies are always as strong as for a party of six.",
           "The original game<1>s stats, spells and enemies.|Balance fixes by Einlanzer0 (patch 2.2). Four members, "
           "one vocation each.|Six members, two vocations and two weapons. Enemies get stronger from four on.|"
           "Rebalanced+, with new move sets for bosses."),
    "de": ("Gegner ab vier Helden stärker.|Originalwerte der Gegner.|Gegner wie bei sechs Helden.",
           "Werte, Zauber und Gegner des Originals.|Balance-Patch 2.2 von Einlanzer0. Vier Helden, eine Berufung.|"
           "Sechs Helden, zwei Berufungen und zwei Waffen. Gegner ab vier Helden stärker.|"
           "Rebalanciert+, mit neuen Aktionen für Bosse."),
    "it": ("Nemici più forti da 4 eroi.|Statistiche originali dei nemici.|Nemici come con 6 eroi.",
           "Statistiche, incantesimi e nemici originali.|Correzioni di Einlanzer0 (patch 2.2). 4 eroi, una vocazione.|"
           "6 eroi, due vocazioni e due armi. Nemici più forti da 4 eroi.|"
           "Equilibrata+, con nuove mosse per i boss."),
    "es": ("Rivales más fuertes desde 4 héroes.|Atributos originales de los rivales.|Rivales como para 6 héroes.",
           "Atributos, conjuros y rivales originales.|Correcciones de Einlanzer0 (parche 2.2). 4 héroes, una vocación.|"
           "6 héroes, dos vocaciones y dos armas. Rivales más fuertes desde 4 héroes.|"
           "Equilibrada+, con acciones nuevas para los jefes."),
}


def translation(written, language):
    """What puts Build 155's text into the new menu, with these choices in it. `written` is what Build 155 wrote."""
    pairs = [(old, new) for old, new in written["texts"]]
    for texts in (CHOICES, ABOUT) if pairs else ():
        (english, ours), (before, after) = ([col(line.split("|")) for line in texts[key]] for key in ("en", language))
        found = [n for n, (old, _) in enumerate(pairs) if english in old]
        assert len(found) == 1
        old, new = pairs[found[0]]
        assert old.count(english) == new.count(before) == 1
        pairs[found[0]] = old.replace(english, ours), new.replace(before, after)
    return quest_markers.translator(pairs, language)


# In the Modifiers menu, when someone would have to leave: that there's room for them, and that there isn't
LEAVE = {
    "en": ("Members 5 and 6 go to Patty in Stornway with their gear. The rest goes in the bag.",
           "Only for a party of four, and Patty has no room for the others. This won<1>t change."),
    "fr": ("H<'e>ros 5 et 6 : chez Tulipe <`a> Ablithia, avec leur <'e>quipement. Le reste dans le sac.",
           "Pour quatre h<'e>ros, mais Tulipe n<1>a plus de place. Rien ne changera."),
    "de": ("Helden 5 und 6 gehen mit Ausrüstung zu Hilda in Stinsbruck, der Rest in den Beutel.",
           "Nur für vier Helden, und Hilda hat keinen Platz mehr. Es ändert sich nichts."),
    "it": ("Gli eroi 5 e 6 vanno equipaggiati da Patty a Stornland. Il resto va nella borsa.",
           "Solo per quattro eroi, ma Patty non ha più posto. Non cambierà nulla."),
    "es": ("Los héroes 5 y 6 irán equipados a Pedranía, con Petricia. El resto, a la bolsa.",
           "Solo para cuatro héroes, pero Petricia no tiene sitio. No cambiará nada."),
}
# From Build 163 on, for every row that's the same for everyone while friends are connected: what a visitor reads, and what the
# host reads
LOCKED = {
    "en": ("Set by the host while you visit another world.",
           "Locked while your world is open to friends."),
    "fr": ("Choisi par l<1>h<^o>te pendant votre visite.",
           "Bloqu<'e> tant que votre monde est ouvert <`a> vos amis."),
    "de": ("In einer anderen Welt bestimmt das der Gastgeber.",
           "Gesperrt, solange die eigene Welt für Freunde offen ist."),
    "it": ("Lo decide l<1>host mentre si visita un altro mondo.",
           "Bloccato finché il proprio mondo è aperto agli amici."),
    "es": ("Lo decide el anfitrión mientras se visita otro mundo.",
           "Bloqueado mientras el mundo propio está abierto a los amigos."),
}

# native/difficulty156.c and the gates go into a part of the extra memory that nothing uses, and what it reads into
# another one. New blocks of the ARM9 file take them there.
CODE, DATA, ROOM = 0x02700000, 0x0277F000, 0x1000
API = "open person changed save load vocation early tip stay loaded seen dress".split()
TREES, TREES_SIZE = 0x020EE758, 65              # Each vocation's five trees
CLEAN_WEAPONS, WEAPONS = 0x020DD1AC, 0x020DD1E8  # Which weapons they can use: a function in the clean game, then a list
WATERS_SPELLS = 0x027C1000

# What Water's changed in the code: where it starts, what happens instead, and the instruction that was there first.
# Only for Original and Rebalanced.
GATES = {
    # The passives
    0x027B0B78: ("mov r0,#0; bx lr", "cmp r0,#0"),                                 # Half-Inch
    0x027B0C20: ("mov r0,r2; bx lr", "push {r4-r11,lr}"),                          # Enemies choosing a target
    0x027B0E7C: ("mvn r0,#0; bx lr", "push {r4-r9,r11,lr}"),                       # Ailments
    0x027B0FA0: ("b 0x02156B38", "push {r4-r6,lr}"),                               # A Sage's spells going berserk
    0x027B1280: ("b 0x02156270", "push {r4-r6,lr}"),                               # Evasion
    0x027B135C: ("bx lr", "push {r4-r11,lr}"),                                     # Counter
    0x027B1518: ("b 0x02156F98", "push {r4-r10,lr}"),                              # Dodging
    0x027B16B0: ("mov r0,#0; bx lr", "push {r4-r11,lr}"),                          # Healing for a second ally
    # Weapons and spells of a vocation are stronger
    0x023D4800: ("push {r4-r10,lr}; b 0x021E7BC4", "push {r0-r11,lr}"),
    0x023D4A30: ("ldr r1,[r5,#0x1c]; bx lr", "push {r1-r3,r6,r7,r12,lr}"),
    0x023D4AE0: ("b 0x020744D0", "push {r4,lr}"),
    0x023D4B28: ("push {r3-r5,lr}; b 0x021D90CC", "push {r3-r5,lr}"),
    0x023D4B80: ("push {r3-r5,lr}; b 0x021D9520", "push {r3-r5,lr}"),
    0x023D4BD8: ("mov r1,r4; bx lr", "ldr r1,[sp]"),
    0x023D4C00: ("ldr r0,[r4]; bx lr", "push {r0-r3,r12,lr}"),
    0x023D4C28: ("mov r0,#0x3E800000; bx lr", "ldr r0,[pc]"),
}
# Water's had enemies pay what a move cost before its own costs. Those are gone, so they pay the same as everyone.
ENEMY_COST = 0x023D4C38
# The second vocation: saving, loading, another main vocation, and choosing one at Alltrades
SECOND = {0x027B0000: ("save", "cmp r0,#0; beq 0x027B0040"), 0x027B0058: ("load", "mov r2,#0; cmp r0,#0"),
          0x027B0478: ("vocation", "push {r11,lr}; cmp r0,#0")}
ALLTRADES = 0x027B6BE0
READ = 0x027C6AA8, 0x023DA6C0
DRESS = 0x021B35E0      # Where the game clears someone's gear before it reads it
# The game's four places that read which spells someone knows: a function that lists them all, one for a single spell,
# one for whether there's any, and Water's list in another order
KNOWN = {0x020839EC: "push {r4-r6,lr}", 0x02083BD0: "asr r2,r1,#2", 0x02083BF8: "mov r2,#0", 0x0209ABA4: "mov r5,r0"}
EXP = 0x1718            # In water/btl*.bin: battles give twice the EXP


# The difficulty in r1: the player's own choice in Modifiers, or the host's while visiting. Changes r2 and the flags.
MODE = ("mov r1,#0x27C0000; orr r1,r1,#0xFF00; ldrb r2,[r1,#0xDC]; cmp r2,#0; ldrbeq r1,[r1,#0xC7]; "
        "ldrbne r1,[r1,#0xE4]")


# Goes back to where it was called, or in Original and Rebalanced to the instruction after that. Leaves the flags alone.
CHECK = f"mrs r12,cpsr; {MODE}; sub r1,r1,#4; cmp r1,#2; addlo lr,lr,#4; msr cpsr_f,r12; bx lr"


def _gate(check, neutral, stay):
    """Goes on with `neutral` in Original and Rebalanced and changes no register, also not the flags."""
    if not check:   # Build 162
        return (f"push {{r1,r12}}; mrs r12,cpsr; mov r1,#0x27C0000; orr r1,r1,#0xFF00; ldrb r1,[r1,#0xC7]; sub r1,r1,#4; "
                f"cmp r1,#2; blo other; msr cpsr_f,r12; pop {{r1,r12}}; {stay}; other: msr cpsr_f,r12; pop {{r1,r12}}; {neutral}")
    return (f"push {{r1,r2,r12,lr}}; bl {check}; b stay; pop {{r1,r2,r12,lr}}; {neutral}; "
            f"stay: pop {{r1,r2,r12,lr}}; {stay}")


def _build(zig, work, source, opened, texts, asks):
    folder = work / "b156"
    folder.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env.setdefault("ZIG_GLOBAL_CACHE_DIR", str(work / "zig-global"))
    env.setdefault("ZIG_LOCAL_CACHE_DIR", str(work / "zig-local"))

    def run(*args):
        subprocess.run([str(zig), *map(str, args)], check=True, env=env)

    run("cc", "-target", "thumb-freestanding-eabi", "-mcpu=arm946e_s", "-mthumb", "-Oz", "-fno-builtin",
        "-ffreestanding", "-fno-stack-protector", "-fno-unwind-tables", "-fno-asynchronous-unwind-tables",
        "-fno-jump-tables", "-Wall", "-Wextra", "-Werror",
        *["-DBUILD163"] * ("visit" in asks), "-c", source, "-o", folder / "difficulty.o")
    (folder / "difficulty.ld").write_text(f"""opened = {opened:#x};
is_reimagined = {asks['is_reimagined']:#x};
equipped = {asks['equipped']:#x};
visit = {asks.get('visit', 0):#x};
texts = {texts:#x};
memory = {DATA + 16:#x};
SECTIONS {{
  . = {CODE:#x}; .text : {{ KEEP(*(.start)) *(.text .text.*) *(.rodata .rodata.*) *(.data .data.*) . = ALIGN(4); }}
  . = {DATA:#x}; .bss (NOLOAD) : {{ *(.bss .bss.*) . = ALIGN(4); }}
  ASSERT(. <= {DATA + 16:#x}, "data")
  /DISCARD/ : {{ *(.ARM.*) *(.comment) *(.note*) *(.eh_frame*) }}
}}
""", encoding="utf-8")
    run("ld.lld", "-T", folder / "difficulty.ld", folder / "difficulty.o", "-o", folder / "difficulty.elf")
    run("objcopy", "-O", "binary", "--only-section=.text", folder / "difficulty.elf", folder / "difficulty.bin")
    code = (folder / "difficulty.bin").read_bytes()
    return code, dict(zip(API, struct.unpack_from(f"<{len(API)}I", code)))


def _memory(trees, weapons, spells, taught, moves):
    """memory.bin, see the struct in native/difficulty156.c"""
    rows = b"".join(bytes(row) for row in spells)
    assert len(rows) < 384 and len(trees) == TREES_SIZE and len(weapons) == 24 and len(taught) == 9
    return (trees.ljust(68, b"\0") + weapons + taught.ljust(12, b"\0") + rows.ljust(384, b"\0")
            + b"".join(struct.pack("<2HI", *move) for move in moves) + bytes(8))


def _growth(tables):
    """What someone's second vocation gives: EXP and skill points up to a level, and a quarter of its stats"""
    data = b""
    for vocation in range(1, 13):
        for _, values in _records(tables[f"level{vocation}.bin"], 102):
            data += struct.pack("<IH9Bx", values[0], values[10], *(values[n] // 4 for n in (1, 3, 2, 4, 5, 7, 6, 8, 9)))
    assert len(data) == 12 * 99 * 16
    return data


def _numbers(data):
    """The numbers of an archive's moves that the difficulties change, {(move, word): value}"""
    found = [{(words[1] & 4095, n): words[n] for words in struct.iter_unpack("<15I", part[4:4 + 60 * (struct.unpack_from("<I", part)[0] & 4095)])
              for n in (2, 4, 5, 7, 11)} for name, part in archive(data)[1] if "actdt" in name]
    assert all(one == found[0] for one in found)    # The same in every language
    return found[0]


def apply(source, clean, zig, work, mod, language, asks):
    """`clean` is the player's own copy of the game."""
    asm, open_rom = mod.asm, mod.ndspy.rom.NintendoDSRom.fromFile
    rom, before = open_rom(str(source)), open_rom(str(clean))
    arm9, old9 = bytearray(rom.arm9), bytes(before.loadArm9().sections[0].data)
    resident, growth, extension = (base - _section(arm9, base) for base in (LOADER, 0x023D3000, 0x023D6000))
    both = [{name: bytes(one.getFileByName(f"data/prm/{name}")) for name in TABLES} for one in (before, rom)]
    files = tables(*both)
    # Water's releases have the clean game's two here, or this would lose something
    assert both[0]["skilltable.bin"] == both[1]["skilltable.bin"] and both[0]["mon_moddata.nat"] == both[1]["mon_moddata.nat"]
    for name in TABLES:
        rom.setFileByName(f"data/prm/{name}", files["w"][name])
    for name in TEXTS:
        path = ("data/bin/menu/" if name == "sta_skl.gp2" else "data/prm/") + name
        own, gives = bytes(before.getFileByName(path)), [files[letter]["skilltable.bin"] for letter in FOLDERS]
        files["o"][name], files["r"][name] = own, traits(name, own, gives)
        rom.setFileByName(path, texts(name, traits(name, bytes(rom.getFileByName(path)), gives)))

    # What goes into memory
    at = TREES - 0x02000000
    trees = {letter: bytes(old9[at:at + TREES_SIZE]) for letter in FOLDERS}
    trees["w"] = bytes(arm9[at:at + TREES_SIZE])
    assert old9[CLEAN_WEAPONS - 0x02000000:][:4] == asm("push {r4-r8,lr}", CLEAN_WEAPONS)
    weapons = {letter: b"".join(struct.pack("<H", sum(1 << tree for tree in trees[letter][5 * n:5 * n + 4])) for n in range(1, 13))
               for letter in FOLDERS}
    weapons["w"] = bytes(arm9[WEAPONS - 0x02000000:][:24])
    spells = {letter: [(who, spell, level) for who, lines in sorted(lists(files[letter]["spelltable.bin"]).items())
                       for level, spell in lines] for letter in FOLDERS + "w"}
    spells["w"] += OTHER_SPELLS
    # The list of Water's releases. Its code gets an empty one, because person() teaches everything now.
    at = WATERS_SPELLS - resident
    rows, arm9[at:at + 360] = bytes(arm9[at:at + 360]), bytes(360)
    taught = bytearray(9)
    for _, spell, _ in {row for part in spells.values() for row in part} | {tuple(rows[n:n + 3]) for n in range(0, 360, 3) if rows[n]}:
        taught[spell >> 3] |= 1 << (spell & 7)
    numbers = {letter: _numbers(files[letter]["actdt_a.gp2"]) for letter in FOLDERS + "w"}
    changed = sorted(key for key in numbers["w"] if len({part[key] for part in numbers.values()}) > 1)
    friends = "visit" in asks   # From Build 163 on
    notices = col([text for own in ("en" if language == "fr" else language, "fr")    # Behind the tables
                   for text in (*NAMES[own], *LEAVE[own], *LOCKED[own] * friends)])
    notices += bytes(-len(notices) % 4)
    words = DATA + ROOM - len(notices)

    def add(letter, folder):
        rom.filenames["water"].folders.append((letter, mod.ndspy.fnt.Folder(files=sorted(folder), firstID=len(rom.files))))
        rom.files += [folder[name] for name in sorted(folder)]

    for letter in FOLDERS + "w":
        folder = dict(files[letter]) if letter != "w" else {}
        folder["memory.bin"] = _memory(trees[letter], weapons[letter], spells[letter], bytes(taught),
                                       [(*key, numbers[letter][key]) for key in changed])
        assert len(folder["memory.bin"]) + 16 <= words - DATA, len(folder["memory.bin"])
        folder["growth.bin"] = _growth(files[letter])
        if letter == "w":       # Both are there from the start
            at = 0x027BC000 - resident
            assert _growth(both[1]) == arm9[at:at + len(folder["growth.bin"])]
            arm9[at:at + len(folder["growth.bin"])] = folder["growth.bin"]
            start = (bytes(16) + folder["memory.bin"]).ljust(words - DATA, b"\0")
        add(letter, folder)
    add("b", files["b"])

    # The code, and one gate for each place. The game's own way to open a file starts with two instructions of the old one.
    old = "push {r4-r6,lr}; mov r6,r2"
    size = len(_build(zig, work, mod.NATIVE / "difficulty156.c", CODE, words, asks)[0])
    code, to = _build(zig, work, mod.NATIVE / "difficulty156.c", CODE + size, words, asks)
    assert len(code) == size
    code += asm(f"{old}; b 0x020D8BAC", CODE + size)

    def step(text):
        nonlocal code
        place = CODE + len(code)
        code += asm(text, place)
        return place

    where = {"main": 0x02000000, "resident": resident, "growth": growth, "extension": extension}

    def patch_in(part, place, old, new):
        old, new = (text if isinstance(text, bytes) else asm(text, place) for text in (old, new))
        assert len(old) == len(new), hex(place)
        mod._patch_buf142(arm9, where[part], place, old, new, f"{part} difficulty")

    check = friends and step(CHECK)
    for place, (neutral, first) in GATES.items():
        part = "resident" if place >= LOADER else "growth"
        stay = f"{first}; b {place + 4}" if first != "ldr r0,[pc]" else "mov r0,#0x3E000000; orr r0,r0,#0xB00000; bx lr"
        patch_in(part, place, first, f"b {step(_gate(check, neutral, stay))}")
    patch_in("growth", ENEMY_COST, "push {r4-r6,lr}; ldr r4,[r1,#8]", "ldr r0,[r1,#8]; bx lr")
    for place, (name, first) in SECOND.items():
        patch_in("resident", place, first, asm("ldr pc,[pc,#-4]", 0) + struct.pack("<I", to[name]))
    # A choice there goes into the player's own save, so it's always their own difficulty that counts
    here = step("push {r1,lr}; mov r1,#0x27C0000; orr r1,r1,#0xFF00; ldrb r1,[r1,#0xC7]; cmp r1,#5; pop {r1,lr}; "
                f"moveq r0,#10; bxeq lr; push {{r4-r7,r11,lr}}; b {ALLTRADES + 4}")
    patch_in("resident", ALLTRADES, "push {r4-r7,r11,lr}", f"b {here}")
    ask = step(f"push {{r1-r3,r12,lr}}; ldr r12,[pc,#4]; blx r12; pop {{r1-r3,r12,pc}}; .word {to['seen']}")
    for place, first in KNOWN.items():
        patch_in("main", place, first, f"b {step(f'push {{lr}}; bl {ask}; pop {{lr}}; {first}; b {place + 4}')}")
    patch_in("main", 0x020D8BA4, old, asm("ldr pc,[pc,#-4]", 0) + struct.pack("<I", to["open"]))

    # The six cards on the field open and close with the four of the original game. With 233 or 234 in one of the
    # first four places there can be fewer of those, and the cards stayed shut. Now they follow the last one there is.
    ovs = rom.loadArm9Overlays([2, 3, 17])
    for number, place in ((2, 0x0216E450), (3, 0x02180D90), ("water/walk6.bin", 0x150), ("water/qmark.bin", 0x29490)):
        data, base = (ovs[number].data, ovs[number].ramAddress) if type(number) is int else (rom.getFileByName(number), 0)
        data = bytearray(data)
        mod._patch_buf142(data, base, place, asm(CARD, place), asm(NEW_CARD, place), "cards")
        if type(number) is int:
            ovs[number].data = bytes(data)
            rom.files[ovs[number].fileID] = ovs[number].save(compress=ovs[number].compressed)
        else:
            rom.setFileByName(number, bytes(data))

    # Just before someone's gear is read: what they can't use goes in the bag
    here = step("push {r4,lr}; add r1,sp,#20; ldr r2,[sp,#16]; ldr r3,[sp,#12]; ldr r12,[pc,#4]; blx r12; pop {r4,pc}; "
                f".word {to['dress']}")
    data = bytearray(ovs[17].data)
    mod._patch_buf142(data, ovs[17].ramAddress, DRESS, asm("bl 0x02083518", DRESS), asm(f"bl {here}", DRESS), "gear")
    ovs[17].data = bytes(data)
    rom.files[ovs[17].fileID] = ovs[17].save(compress=ovs[17].compressed)
    table = rom.loadArm9Overlays()
    for number in ovs:
        table[number].compressedSize = ovs[number].compressedSize
    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(table)

    # Joining at Patty's place: full with six members, or with four. The game's number here only has the members in the
    # first four places when there are four or fewer, so for that the order's own number counts.
    code_at, = (n for n in range(0x023DFBA0, 0x023DFC00, 4) if arm9[n - extension:][:8] == asm("cmp r0,#6; bx lr", n))
    here = step("push {r1}; mov r1,#0x27C0000; orr r1,r1,#0xFF00; ldrb r1,[r1,#0xC7]; cmp r1,#5; bne other; "
                "ldrb r1,[r12,#7]; cmp r1,#1; ldrbeq r0,[r12,#6]; cmp r0,#4; pop {r1}; bx lr; other: cmp r0,#6; pop {r1}; bx lr")
    patch_in("extension", code_at, "cmp r0,#6", f"b {here}")

    # Reading a save
    here = step(f"push {{r0-r3,r12,lr}}; ldr r12,[pc,#4]; blx r12; b next; .word {to['early']}; next: "
                f"pop {{r0-r3,r12,lr}}; b {READ[1]}")
    patch_in("resident", READ[0], f"bl {READ[1]}", f"bl {here}")

    # Twice the EXP, only in Rebal.+ and Reimagined
    exp = step(_gate(check, "bx lr", "adds r0,r0,r0; mvnvs r0,#0x80000000; bx lr"))
    for name in rom.filenames["water"].files:
        if name.startswith("btl"):
            number = rom.filenames.idOf(f"water/{name}")
            rom.files[number] = _exp(bytes(rom.files[number]), exp, asm)

    assert len(code) <= ROOM, len(code)
    expand(arm9, CODE, code, 0)
    expand(arm9, DATA, start + notices, 0)
    rom.arm9 = bytes(arm9)
    rom.saveToFile(str(source))
    return to


CARD = """mov r0,#0; mov r1,#0; again: ldrb r2,[r6,r1]; cmp r2,#4; movlo r0,r1; add r1,r1,#1; cmp r1,#4; blo again;
          cmp r5,#4; ldrblo r2,[r6,r5]; cmplo r2,#4; movlo r0,r5"""
NEW_CARD = """mov r0,#3; again: ldrb r2,[r6,r0]; cmp r2,#4; subhs r0,r0,#1; bhs again;
          cmp r5,#4; ldrblo r2,[r6,r5]; cmplo r2,#4; movlo r0,r5; ldrb r1,[r4,#0x75c]; cmp r0,r1; subhs r0,r1,#1"""


def _exp(data, gate, asm):
    base = 0x023B0000
    data = bytearray(data)
    list_at, count = struct.unpack_from("<2I", data, 40)
    entries, end = struct.unpack_from(f"<{count}I", data, list_at), data[list_at + 4 * count:]
    assert data[EXP:EXP + 8] == asm("adds r0,r0,r0; mvnvs r0,#0x80000000", base + EXP) and end == b"P6-BUNDLE-END!!\0"
    data[EXP:EXP + 8] = asm(f"bl {gate}; mov r0,r0", base + EXP)
    entries = sorted([*entries, 1 << 30 | EXP], key=lambda entry: entry & 0x3FFFFFFF)     # It moves, so its branches have a list
    data[list_at:] = struct.pack(f"<{len(entries)}I", *entries) + end
    struct.pack_into("<II", data, 44, len(entries), len(data))
    assert len(data) <= 0xB000
    return bytes(data)
