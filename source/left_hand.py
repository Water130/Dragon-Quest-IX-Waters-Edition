"""Build 159: someone with two swords or knives cuts with both hands in turns.

The game's own movement for two cuts, Falcon Slash's, does both with the right one, and steps back for the second. This
makes others from the player's own copy of the game: the first cut stays, and the left hand's is that cut mirrored, with
the legs and the whole body. Falcon blades and Falcon Slash hit up to four times, so there is one for each case. Six hits
are four of one hand and two of the other. The right one always starts, so in some a hand cuts twice in a row.

The second white trail is the first one mirrored in the same way."""
import struct

FILE, MOVEMENT = "data/chara/ms01_hayabusa.chr", "skill.nsbca"
TRAILS, SECOND = "data/effect/et0030.chr", 4        # The two white trails, and the part of it that holds the second one
# The first trail mirrored: its middle, and the direction of the first two of its three axes
MIDDLE = -3.54, 11.6, 6.89
AXES = 0.725, 0.558, 0.403, -0.649, 0.749, 0.130
FRAMES = 31
SIDES = 0, 1, 2, 3, 6, 7, 4, 5, 8, 9, 12, 13, 10, 11    # For each joint the same one on the other side
HIP, LEGS, SOLE = 2, ((10, 11), (12, 13)), -5.1         # Upper and lower legs, and how far below the last joint the sole is
FORWARD, SIDEWAYS, GROUND = 6.5, 1.5, -0.3              # The body doesn't go back for the next swing
CUTS = 12, 19, 25, 32, 38, 45                               # The pictures of up to six cuts, when[] in two_weapons156.c
# The hands of three cuts with a Falcon blade in the left one, and of six with one in the right one or the left one
THREE, SIX = (0, 1, 1), ((0, 1, 0, 0, 1, 0), (0, 1, 1, 0, 1, 1))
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


def _four(turn):
    """The same turn as four numbers, which can be mixed. Only with square roots, so that it's the same on every computer."""
    a, b, c, d, e, f, g, h, i = turn
    size = [1 + a - e - i, 1 - a + e - i, 1 - a - e + i, 1 + a + e + i]
    most = size.index(max(size))
    rows = ((size[0], b + d, c + g, f - h), (b + d, size[1], f + h, g - c), (c + g, f + h, size[2], b - d), (f - h, g - c, b - d, size[3]))
    return _one([value / 2 for value in rows[most]])


def _one(four):
    length = sum(value * value for value in four) ** 0.5
    return [value / length for value in four]


def _mix(first, second, part):
    if part <= 0 or part >= 1:
        return second if part >= 1 else first
    p, q = _four(first), _four(second)
    side = -1 if sum(a * b for a, b in zip(p, q)) < 0 else 1
    x, y, z, w = _one([a * (1 - part) + side * b * part for a, b in zip(p, q)])
    return [1 - 2 * (y * y + z * z), 2 * (x * y + z * w), 2 * (x * z - y * w), 2 * (x * y - z * w), 1 - 2 * (x * x + z * z),
            2 * (y * z + x * w), 2 * (x * z + y * w), 2 * (y * z - x * w), 1 - 2 * (x * x + y * y)]


def _soft(part):
    part = min(max(part, 0), 1)
    return part * part * (3 - 2 * part)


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


def _blend(first, second, part):
    """A picture is a list with the place and the turn of each joint. No place: where the model has it."""
    if part <= 0 or part >= 1:
        return second if part >= 1 else first
    return [(place and [x * (1 - part) + y * part for x, y in zip(place, other)], _mix(turn, to, part))
            for (place, turn), (other, to) in zip(first, second)]


def _mirror(picture):
    result = []
    for side in SIDES:
        place, (a, b, c, d, e, f, g, h, i) = picture[side]
        result.append((place and [-place[0], *place[1:]], [a, -b, -c, -d, e, f, -g, h, i]))
    return result


def _move(picture, x=0, y=0, z=0):
    place, turn = picture[HIP]
    return picture[:HIP] + [([place[0] + x, place[1] + y, place[2] + z], turn)] + picture[HIP + 1:]


def _ground(picture, height=GROUND):
    """Never lower than this with a foot"""
    low = []
    for leg in LEGS:
        (_, at, _), turn = picture[HIP]
        for joint in leg:
            at += sum(value * turn[3 * n + 1] for n, value in enumerate(picture[joint][0]))
            turn = _on(picture[joint][1], turn)
        low.append(at + SOLE * turn[4])
    return _move(picture, y=max(0, height - min(low)))


def movements(data):
    """Six movements from the game's: right and left, right left left, right left right, right left right left, and the two
    for six cuts"""
    joints = read(data)
    old = [[(places[frame], turns[frame]) for places, turns in joints] for frame in range(FRAMES)]
    stand = old[-1]

    def at(value):
        frame = int(value)
        return old[frame] if frame == value else _blend(old[frame], old[frame + 1], value - frame)

    two = old[:14]
    for frame in range(14, FRAMES):
        # The first cut again, seven pictures later. It then stays low for a while, with the weapon at the enemy.
        source = max(frame - 7, 10) if frame < 20 else (12.8, 13.3, 13.7, 14, 14.2)[min(frame - 20, 4)]
        near = 1 - _soft((frame - 17) / 2)
        new = _move(_mirror(at(source)), SIDEWAYS * near, 0, FORWARD * near if frame < 18 else 0)
        new = _blend(new, stand, _soft((frame - 24) / 6)) if frame > 24 else _blend(old[min(frame, 17)], new, _soft((frame - 13.5) / 3.5))
        two.append(_ground(new, GROUND - 0.55 * _soft((frame - 26) / 4)))
    # From the left hand's cut to another one with the right
    again = _move(old[10], -SIDEWAYS, 0, FORWARD)
    three = two[:21] + [_ground(_blend(two[21], again, _soft(part))) for part in (0.4, 0.8, 1)] + [old[11]]
    four = three + two[12:]
    three += [at(value) for value in (12, 12.8, 13.3, 13.7, 14, 14.2, 14.2)]
    three += [_ground(_blend(three[-1], stand, _soft(frame / 6)), GROUND - 0.55 * _soft((frame - 2) / 4)) for frame in range(1, 6)] + [stand]

    def row(hands):
        """Several cuts, 1 for each with the left hand. The pictures in between are the way back up for the next one."""
        side = lambda value, hand, *by: _move(_mirror(at(value)) if hand else at(value), (by[0] if hand else -by[0]) if by else 0, 0, FORWARD if by else 0)
        cuts = old[:CUTS[0] + 1]
        for number, (cut, hand) in enumerate(zip(CUTS[1:], hands[1:]), 1):
            low, up = side(12.8, hands[number - 1]), side(10, hand, SIDEWAYS)
            ways = cut - len(cuts) - 2                      # As in the movement for two, with one picture less where it's short
            cuts.append(low)
            cuts += [_ground(_blend(low, up, _soft(way / ways))) for way in range(1, ways + 1)] + [_ground(side(11, hand)), _ground(side(12, hand))]
        low = [_ground(side(value, hands[-1])) for value in (12.8, 13.3, 13.7, 14, 14.2, 14.2)]
        return cuts + low + [_ground(_blend(low[-1], stand, _soft(frame / 6)), GROUND - 0.55 * _soft((frame - 2) / 4)) for frame in range(1, 6)] + [stand]

    return [write(data, [tuple(zip(*(picture[joint] for picture in cuts))) for joint in range(len(joints))]) for cuts in (two, row(THREE), three, four, *map(row, SIX))]


def files(rom, ndspy):
    """The game's file with ours behind it, where each one is and how long, and what tells it apart from the other files: a
    place in it and the four bytes there"""
    old = bytes(rom.getFileByName(FILE))
    data, parts = old + bytes(-len(old) % 4), []
    for movement in movements(ndspy.narc.NARC(old).getFileByName(MOVEMENT)):
        new = ndspy.narc.NARC(old)
        new.setFileByName(MOVEMENT, movement)
        new = new.save()
        parts.append((len(data), len(new)))
        data += new + bytes(-len(new) % 4)
    place = old.index(b"hayabusa")
    place += -place % 4
    return data, parts, place, old[place:place + 4]


def trails(rom):
    """What changes in the loaded file of the white trails: places in it with their new bytes, and what tells it
    apart from the other files: a place with the four bytes there, which are different afterwards"""
    old = bytes(rom.getFileByName(TRAILS))
    data = bytearray(old)
    start = data.index(b"BCA0")
    base = start + struct.unpack_from("<I", data, start + 16)[0] + 0x30     # The only one in this file
    frames, _, _, short, long = struct.unpack_from("<2H3I", data, base + 4)
    place = base + struct.unpack_from("<H", data, base + 20 + 2 * SECOND)[0]
    assert data[base:base + 4] == b"J\0AC" and struct.unpack_from("<I", data, place)[0] == SECOND << 24 | 0x3900
    place += 4
    for middle in MIDDLE:
        info, keys = struct.unpack_from("<2I", data, place)     # The way it goes later stays
        last = info >> 16 & 0x1FFF                              # One for every fourth picture, and from this one on for each
        assert info >> 30 == 2
        form = f"<{last // 4 + frames - last}{'h' if info >> 29 & 1 else 'i'}"
        ways = struct.unpack_from(form, data, base + keys)
        struct.pack_into(form, data, base + keys, *(way - ways[0] + round(middle * 4096) for way in ways))
        place += 8
    index, = struct.unpack_from("<H", data, place)
    assert not index & 0x8000
    data[base + long + 10 * index:base + long + 10 * index + 10] = _pack(AXES)
    words = [place for place in range(0, len(data), 4) if data[place:place + 4] != old[place:place + 4]]
    starts = [place for place in words if place - 4 not in words]
    ends = [place + 4 for place in words if place + 4 not in words]
    assert all((end - start) % 12 == 0 for start, end in zip(starts, ends))
    spot = starts[0] + 4
    return [(start, bytes(data[start:end])) for start, end in zip(starts, ends)], spot, old[spot:spot + 4]
