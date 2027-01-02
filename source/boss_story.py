"""The story bosses in Rebal.+ and Reimagined: their numbers, and for Reimagined their moves and a second half for the
important ones.

A boss goes on to another list of moves with a move of kind 34 and that list's number, like the last bosses of the
original do. These only take it at half of their HP or less, and don't come back. A list is a whole record in
mon_btldata.nat, so the second ones are copies of the boss with other moves. The game reads them when the battle
starts, from the difficulty's folder. The moves that go on to them are ones the game has and nobody uses."""
import struct

from formats import archive

STATS = dict(hp=0x5C, attack=0x60, defence=0x62)
CHANCES = dict(sap=0x7E, fire=0x6C, ice=0x6D, wind=0x6E, blast=0x6F)    # How much gets through, in percent of the usual
RAGE = 0x24                        # When an enemy flies into a rage: two pairs of a reason and a chance
BITS = dict(ai=(3, 2), pattern=(5, 3), turns=(8, 3))
FIXED = dict(pattern=3, ai=1)      # The six moves one after the other
HALF = 0x00060006                  # A move's condition on the two higher AI levels: at half of the HP or less


def _go_on(record):
    # Words 0 and 13 of a move point to its text in each language, they stay
    return {2: 0xA00, 3: HALF, 4: 0, 5: 0x10000064, 6: 0x11440, 8: 0, 9: 0, 12: record, 14: 0}


def _ailment(percent):
    return {5: 0x30000000 | percent << 14 | percent << 7 | percent}


# {move: {word: value}}, for both, and only in Reimagined
SHARED = {251: _ailment(15)}                                       # Morag's evil eyes, 25 before. Nobody else has them
MOVES = {
    589: _go_on(901), 590: _go_on(902),                            # Garth Goyle and Dreadmaster
    591: _go_on(903), 592: _go_on(904), 594: _go_on(905),          # Goreham-Hogg, King Godwyn and Barbarus
    607: {3: HALF}, 608: {3: HALF},     # Corvus: Magic Burst and the list before it only at half of his HP
}
# Both difficulties: a boss has the patch's moves, and other numbers. HP for four to six members are in
# native/rebalance156.c, also those that the first five have for each party size.
BOSSES = {
    282: dict(hp=230, attack=50),                                   # Hexagoon
    283: dict(hp=400, defence=84, sap=200),                         # Wight Knight
    284: dict(hp=440, defence=90, sap=200),                         # Morag
    285: dict(hp=540, defence=124, sap=200),                        # Ragin' Contagion
    286: dict(hp=560, attack=68, defence=130, sap=200),             # Master of Nu'un
    287: dict(hp=800),                                              # Lleviathan
    288: dict(hp=840),                                              # Garth Goyle
    293: dict(hp=1500),                                             # Gadrongo
    297: dict(hp=1800),                                             # Goresby-Purrvis
    298: dict(hp=2300),                                             # King Godwyn, the first battle
    299: dict(hp=1800), 407: dict(hp=1800), 408: dict(hp=1800),     # and the second
    300: dict(hp=2200), 409: dict(hp=2200),                         # Barbarus
    **{row: dict(hp=2400) for row in (302, 411, 412, 413, 414)},    # Corvus, the second battle
}
# Only in Reimagined: other lists of moves
LISTS = {
    288: dict(moves=(589, 1, 316, 42, 57, 290)),                    # Garth Goyle
    292: dict(moves=(590, 1, 539, 14, 596, 16)),                    # Dreadmaster
    406: dict(moves=(16, 161, 539, 161, 590, 595)),
    295: dict(moves=(1, 550, 161, 244, 1, 591)),                    # Goreham-Hogg
    299: dict(moves=(592, 1, 11, 598, 599, 189)),                   # King Godwyn, the second battle
    300: dict(moves=(594, 1, 309, 15, 601, 160)),                   # Barbarus
    409: dict(moves=(594, 309, 560, 1, 534, 600)),
    413: dict(moves=(161, 542, 1, 540, 608, 1)),                    # Corvus: Magic Burst comes back a bit later
    414: dict(moves=(558, 1, 540, 583, 1, 607)),
}
# {number of a new record: (row to copy, what's different)}. They begin with Psyche Up, so everyone sees that something
# changed. Only moves the boss has an animation for: a move without one shows nothing, not even its text.
SECOND = {
    901: (288, dict(moves=(161, 290, 1, 161, 316, 1), **FIXED)),
    902: (292, dict(moves=(161, 539, 1, 14, 16, 1), **FIXED)),
    903: (295, dict(moves=(161, 550, 1, 161, 244, 1), turns=4, **FIXED)),
    904: (299, dict(moves=(161, 264, 245, 189, 11, 134), **FIXED)),
    905: (300, dict(moves=(161, 534, 309, 160, 1, 15), **FIXED)),
}


def _changed(record, changes):
    record = bytearray(record)
    flags = struct.unpack_from("<I", record, 0x10)[0]
    for name, value in changes.items():
        if name == "moves":
            struct.pack_into("<6H", record, 0x18, *value)
        elif name in STATS:
            struct.pack_into("<H", record, STATS[name], value)
        elif name == "rage":
            struct.pack_into("<I", record, RAGE, value)
        elif name in CHANCES:
            record[CHANCES[name]] = value
        else:
            at, size = BITS[name]
            flags = flags & ~((1 << size) - 1 << at) | value << at
    struct.pack_into("<I", record, 0x10, flags)
    return bytes(record)


def hp():
    """{row: HP}, for mon_moddata.nat, which has the same rows"""
    return {row: changes["hp"] for row, changes in BOSSES.items() if "hp" in changes}


def stats(data, changes=BOSSES):
    """mon_btldata.nat with these changes, {row: what's different}"""
    data = bytearray(data)
    for row, change in changes.items():
        data[4 + 132 * row:136 + 132 * row] = _changed(data[4 + 132 * row:136 + 132 * row], change)
    return bytes(data)


def reimagined(data):
    """The same with Reimagined's lists of moves, after stats()"""
    data = stats(data, LISTS)
    head, = struct.unpack_from("<I", data)
    count = head & 4095
    records = [data[4 + 132 * row:136 + 132 * row] for row in range(count)]
    for number, (row, changes) in sorted(SECOND.items()):
        assert number > struct.unpack_from("<H", records[-1])[0] & 1023     # The game searches, they're in order
        record = _changed(records[row], changes)
        records.append(struct.pack("<H", struct.unpack_from("<H", record)[0] & ~1023 | number) + record[2:])
    return struct.pack("<I", head & ~4095 | len(records)) + b"".join(records) + data[4 + 132 * count:]


def moves(data, changes=SHARED):
    """actdt_b.gp2 with these changes, one table for each language"""
    head = bytearray(data)
    for name, part in archive(data)[1]:
        if "actdt" not in name:
            continue
        at, found = data.index(part), set()
        for i in range(struct.unpack_from("<I", part)[0] & 4095):
            place = at + 4 + 60 * i
            number = struct.unpack_from("<I", part, 8 + 60 * i)[0] & 4095
            for word, value in changes.get(number, {}).items():
                struct.pack_into("<I", head, place + 4 * word, value)
                found.add(number)
        assert found == set(changes)
    return bytes(head)
