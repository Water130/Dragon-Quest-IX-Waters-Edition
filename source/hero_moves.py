"""Build 156: how the character shows the speeds in a new game.

The character creator's figure can only stand. The slice and the run are the ones with a sword from battles and from
walking around, taken from the player's own copy of the game. That character has fewer joints, but they have the same names
and directions, so their turns fit. All movements go into one file, one after the other: standing, slice, run."""
import struct

FIGURE, PARTY = "data/pack_lv5/chara_pd.gp2", "data/pack_lv5/chara_mp.gp2"
# For each joint of the figure the one it follows. The hands, the feet and the skirt have none.
JOINTS = {0: 0, 1: 1, 2: 2, 3: 3, 4: 4, 5: 5, 8: 6, 9: 7, 12: 8, 13: 9, 14: 10, 15: 11, 17: 12, 18: 13}
HIP = 2
LEGS = (14, 15, 16), (17, 18, 19)
SOLE = (0, -1.5, 1.5), (0, -1.5, -1)        # The front and the back of a shoe, from its joint
TALLER, STEP = 10.822 / 8.992, 0.3          # The figure's hip is higher, and the slice doesn't leave its place as much
STRAIGHT = [1, 0, 0, 0, 1, 0, 0, 0, 1]
# A number for each of the nine places of a turn that the game keeps short: one is 1 or -1, and these are the others
SHORT = (4, 5, 7, 8), (3, 5, 6, 8), (3, 4, 6, 7), (1, 2, 7, 8), (0, 2, 6, 8), (0, 1, 6, 7), (1, 2, 4, 5), (0, 2, 3, 5), (0, 1, 3, 4)


def _signed(value, bits):
    return value - (1 << bits) if value >> bits - 1 & 1 else value


def _turn(data, short, long, index):
    """One turn as its nine numbers"""
    if index & 0x8000:
        info, a, b = struct.unpack_from("<H2h", data, short + 6 * (index & 0x7FFF))
        turn = [0.0] * 9
        turn[info & 15] = -1.0 if info & 16 else 1.0
        for place, value in zip(SHORT[info & 15], (a, b, -b if info & 32 else b, -a if info & 64 else a)):
            turn[place] = value / 4096
        return turn
    words = struct.unpack_from("<5h", data, long + 10 * index)
    last = words[4] & 7
    for word in words[:4]:
        last = last << 3 | word & 7
    x, y = [word >> 3 for word in words[:3]], [words[3] >> 3, words[4] >> 3, _signed(last & 0x1FFF, 13)]
    x, y = [value / 4096 for value in x], [value / 4096 for value in y]
    return x + y + [x[1] * y[2] - x[2] * y[1], x[2] * y[0] - x[0] * y[2], x[0] * y[1] - x[1] * y[0]]


def _pack(turn):
    a, b, c, d, e, last = (max(-4096, min(4095, round(value * 4096))) for value in turn[:6])
    last &= 0x1FFF
    return struct.pack("<5h", *(value << 3 | low & 7 for value, low in zip((a, b, c, d, e), (last >> 9, last >> 6, last >> 3, last, last >> 12))))


def _keys(info, frames):
    """Some values are only there for every second or fourth picture. This gives the two around each picture."""
    step, last = 1 << (info >> 30), info >> 16 & 0x1FFF
    for frame in range(frames):
        if frame >= last:
            yield last // step + frame - last, 0, 0
        else:
            yield frame // step, frame // step + (frame % step > 0), frame % step / step


def _start(data):
    """Where the only movement of a file is"""
    block, = struct.unpack_from("<I", data, 16)
    assert data[:4] == b"BCA0" and data[block:block + 4] == b"JNT0" and data[block + 9] == 1
    names = block + 8 + struct.unpack_from("<H", data, block + 14)[0]
    start = block + struct.unpack_from("<I", data, names + 4)[0]
    assert data[start:start + 4] == b"J\0AC"
    return block, start


def read(data):
    """For each joint its place and its turn in each picture, or None"""
    _, base = _start(data)
    frames, joints, _, short, long = struct.unpack_from("<2H3I", data, base + 4)
    short, long, result = short + base, long + base, []
    for joint in range(joints):
        at = base + struct.unpack_from("<H", data, base + 20 + 2 * joint)[0]
        flags, = struct.unpack_from("<I", data, at)
        assert flags & 0x200 and flags >> 24 == joint       # None gets bigger or smaller
        at, places, turns = at + 4, None, None
        if not flags & 7:
            places = []
            for fixed in (8, 16, 32):
                info, start = struct.unpack_from("<2I", data, at)
                if flags & fixed:
                    places.append([_signed(info, 32) / 4096] * frames)
                    at += 4
                    continue
                kind, size = ("<h", 2) if info >> 29 & 1 else ("<i", 4)
                value = lambda key: struct.unpack_from(kind, data, base + start + size * key)[0] / 4096
                places.append([value(a) * (1 - part) + value(b) * part for a, b, part in _keys(info, frames)])
                at += 8
            places = [list(place) for place in zip(*places)]
        if flags & 0xC1:
            pass
        elif flags & 0x100:
            turns = [_turn(data, short, long, struct.unpack_from("<H", data, at)[0])] * frames
        else:
            info, start = struct.unpack_from("<2I", data, at)
            value = lambda key: _turn(data, short, long, struct.unpack_from("<H", data, base + start + 2 * key)[0])
            turns = [[x * (1 - part) + y * part for x, y in zip(value(a), value(b))] for a, b, part in _keys(info, frames)]
        result.append((places or [None] * frames, turns or [STRAIGHT] * frames))
    return result


def write(like, joints):
    """The other way around, with the header of another file"""
    frames, turns, info, keys = len(joints[0][0]), {}, [], b""
    for joint, (places, rows) in enumerate(joints):
        flags, words = joint << 24 | 0x3A00, []
        if places[0] is None:
            flags |= 2
        else:
            for fixed, values in zip((8, 16, 32), zip(*places)):
                values = [round(value * 4096) for value in values]
                if len(set(values)) == 1:
                    flags |= fixed
                    words.append(values[0])
                else:
                    words.append(values)
        rows = [turns.setdefault(_pack(turn), len(turns)) for turn in rows]
        if len(set(rows)) == 1:
            flags |= 0x100
            words.append(rows[0])
        else:
            words.append(tuple(rows))
        info.append((flags, words))
    at, starts = 20 + 2 * len(joints) + 3 & ~3, []
    for _, words in info:
        starts.append(at)
        at += 4 + sum(4 if isinstance(word, int) else 8 for word in words)
    records = b""
    for flags, words in info:
        records += struct.pack("<I", flags)
        for word in words:
            if isinstance(word, int):
                records += struct.pack("<i", word)
            else:
                records += struct.pack("<2I", frames - 1 << 16, at + len(keys))
                keys += struct.pack(f"<{frames}{'H' if isinstance(word, tuple) else 'i'}", *word)
                keys += bytes(-len(keys) % 4)
    data = struct.pack(f"<4s2H3I{len(joints)}H", b"J\0AC", frames, len(joints), 3, at + len(keys), at + len(keys), *starts)
    data += bytes(-len(data) % 4) + records + keys + b"".join(turns)
    block, start = _start(like)
    data = bytearray(like[:start] + data + bytes(-len(data) % 4))
    struct.pack_into("<I", data, 8, len(data))
    struct.pack_into("<I", data, block + 4, len(data) - block)
    return bytes(data)


def _on(turn, by):
    return [sum(turn[3 * row + n] * by[3 * n + column] for n in range(3)) for row in range(3) for column in range(3)]


def _lowest(figure):
    """How far the lowest shoe is below the hip"""
    low = 0
    for leg in LEGS:
        turn, height = figure[HIP][1], 0
        for joint in leg:
            height += sum(place * turn[3 * n + 1] for n, place in enumerate(figure[joint][0]))
            turn = _on(figure[joint][1], turn)
        low = min(low, *(height + sum(place * turn[3 * n + 1] for n, place in enumerate(point)) for point in SOLE))
    return low


def join(standing, *others):
    """The figure's own movement with others behind it, each with whether it stays on the ground"""
    figure = [(list(places), list(turns)) for places, turns in read(standing)]
    first = [(places[0], STRAIGHT) for places, _ in figure]
    for data, grounded in others:
        party = read(data)
        for frame in range(len(party[0][0])):
            picture = [(place, party[JOINTS[joint]][1][frame] if joint in JOINTS else turn)
                       for joint, (place, turn) in enumerate(first)]
            x, y, z = (TALLER * value for value in party[HIP][0][frame])
            picture[HIP] = [x, y, z], picture[HIP][1]
            if grounded:
                picture[HIP] = [x, -_lowest(picture), z * STEP], picture[HIP][1]
            for (places, turns), (place, turn) in zip(figure, picture):
                places.append(place)
                turns.append(turn)
    return write(standing, figure)


def files(load, archive, ndspy):
    """The movements for a female and a male character"""
    figure, party = (dict(archive(load(name))[1]) for name in (FIGURE, PARTY))
    take = lambda name, movement: ndspy.narc.NARC(party[name]).getFileByName(movement + ".nsbca")
    return [join(figure[f"md0201{kind}.nsbca"], (take(f"{kind}p0201n.chr", "attack0a"), True), (take(f"{kind}p0201f.chr", "run"), False))
            for kind in "wm"]
