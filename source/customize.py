"""Example edit points on the completed Build 130 image. Enable with --custom."""
import struct

from formats import LANGS, Reader, fetch, parts, rows, tagged, u32
from mod import GROW127, LEARN, EXTRA97, VOCATION_TABLE, enum_bytes

# None keeps the original build. Example: SKILL_POINTS = 400.
SKILL_POINTS = None
# Action ID -> MP. Example: MP_COSTS = {156: 3}.
MP_COSTS = {}
# Monster ID -> base EXP. Example: MONSTER_XP = {3: 7000}.
MONSTER_XP = {}
# (vocation ID, spell ID) -> level. Example: SPELL_LEVELS = {(3, 71): 12}.
SPELL_LEVELS = {}


def level_points(file, reader):
    if SKILL_POINTS is None:
        return
    assert type(SKILL_POINTS) is int and 0 <= SKILL_POINTS <= 500
    growth = reader.locate(GROW127, 12 * 99 * 16)
    for job in range(1, 13):
        name = f"data/prm/level{job}.bin"
        start = reader.spans[reader.fs.idOf(name)][0]
        records = tagged(reader.getFileByName(name))["records"]
        levels = [r for r in records if r["tag"] == 102]
        assert len(levels) == 99
        for index, row in enumerate(levels):
            total = (SKILL_POINTS * index + 49) // 98
            previous = (450 * index + 49) // 98
            # One entry in the main level table and its resident secondary copy.
            primary = start + ((row["offset"] + 9) & ~3) + 40
            secondary = growth + ((job - 1) * 99 + index) * 16 + 4
            for offset, length in ((primary, 4), (secondary, 2)):
                assert int.from_bytes(fetch(file, offset, length), "little") == previous
                if total != previous:
                    yield offset, length, total.to_bytes(length, "little")


def spells(file, reader):
    if not SPELL_LEVELS:
        return
    name = "data/prm/spelltable.bin"
    start = reader.spans[reader.fs.idOf(name)][0]
    native = [r for r in tagged(reader.getFileByName(name))["records"]
              if r["tag"] == 103 and 1 <= r["values"][0] <= 12]
    extra = reader.locate(VOCATION_TABLE, 28)
    assert fetch(file, extra, 28) == enum_bytes(EXTRA97)
    learn = reader.locate(LEARN, (len(native) + len(EXTRA97)) * 3)
    seen = set()
    for i, entry in enumerate([tuple(r["values"]) for r in native] + EXTRA97):
        job, spell, level = entry
        pair = job, spell
        second = learn + 3 * i
        assert fetch(file, second, 3) == bytes(entry)
        if pair not in SPELL_LEVELS:
            continue
        target = SPELL_LEVELS[pair]
        assert pair not in seen and type(target) is int and 1 <= target <= 99
        seen.add(pair)
        # Locate the last field in the tagged record or the four-byte overflow row.
        if i < len(native):
            pos = start + ((native[i]["offset"] + 6) & ~3) + 8
            length = 4
        else:
            pos = extra + 4 * (i - len(native)) + 2
            length = 1
        assert int.from_bytes(fetch(file, pos, length), "little") == level
        yield pos, length, target.to_bytes(length, "little")
        yield second + 2, 1, bytes([target])
    if seen != set(SPELL_LEVELS):
        raise ValueError(f"Unknown spell/job pairs: {set(SPELL_LEVELS) - seen}")


def enemies(reader):
    if not MONSTER_XP:
        return
    name = "data/prm/mon_btldata.nat"
    start = reader.spans[reader.fs.idOf(name)][0]
    data = reader.getFileByName(name)
    seen = set()
    for pos in range(4, len(data) - 131, 132):
        monster = u32(data, pos) & 0x7fff
        if monster in MONSTER_XP:
            xp = MONSTER_XP[monster]
            assert monster not in seen and type(xp) is int and 0 <= xp <= 999999
            seen.add(monster)
            yield start + pos + 8, 4, struct.pack("<I", xp)
    if seen != set(MONSTER_XP):
        raise ValueError(f"Unknown monster IDs: {set(MONSTER_XP) - seen}")


def edits(image):
    if MP_COSTS:
        seen = set()
        for lang, action, pos, _ in rows(parts(image)[3]):
            if action in MP_COSTS:
                cost = MP_COSTS[action]
                assert (lang, action) not in seen and type(cost) is int and 0 <= cost <= 99
                seen.add((lang, action))
                yield pos + 8, 1, bytes([cost])
        if len(seen) != len(LANGS) * len(MP_COSTS):
            raise ValueError("Check the MP cost IDs. One or more entries are missing.")
    with image.open("rb") as file:
        reader = Reader(file)
        yield from level_points(file, reader)
        yield from spells(file, reader)
        yield from enemies(reader)
