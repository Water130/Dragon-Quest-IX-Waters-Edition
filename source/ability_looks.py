"""The scripts for abilities.py: what the camera, the characters and the effects do. A .bact file is a list of commands.

The ones used here:
  12 loads an effect, 14 gives it a slot from 100 on, 21 gives a character (7 is the user) more movements, 25 drops what came since 24
  45 loads a sound archive, 46 plays a sound of it
  16, 0C, 31, 32, 4F who's in the picture and from where, 60 darkens the ground, 6A, 77 and 78 hide it, 71 shakes the camera
  03 a movement, 1A waits for a moment of it, 08 waits for that long (ms)
  15 shows an effect, 29, 2A and 2B fade it and say where it is, 42 shows one on every target
  3D to 43 the damage: 37 and 50 the targets' flinching, 5D the numbers and texts, 5F the bursts, 3F a pause"""
import struct

import left_hand

SLICES = "slices/ms01.chr"                    # In data/chara, made by slices() for Multislice
INT, FLOAT, STRING = 1, 2, 0


class Script:
    """A .bact file as a list of (command, arguments); an argument is an int, a float or a string."""

    def __init__(self, raw):
        count, base, length, _ = struct.unpack_from("<4I", raw)
        strings, at, self.ops = raw[base:base + length] + b"\0", 16, []
        for _ in range(count):
            op, size, kinds = struct.unpack_from("<HBB", raw, at)
            more = (size + 11) // 16 * 4 if size > 4 else 0
            kinds = [k >> i & 3 for k in bytes([kinds]) + raw[at + 4:at + 4 + more] for i in (0, 2, 4, 6)]
            at += 4 + more
            args = []
            for kind in kinds[:size]:
                value, = struct.unpack_from("<f" if kind == FLOAT else "<i", raw, at)
                args.append(strings[value:strings.index(0, value)].decode("ascii") if kind == STRING else value)
                at += 4
            self.ops.append((op, args))

    def save(self):
        strings, places, code = bytearray(), {}, bytearray()

        def packed(kinds):
            kinds = kinds + [0] * (-len(kinds) % 16)
            return bytes(sum(kind << 2 * i for i, kind in enumerate(kinds[at:at + 4])) for at in range(0, len(kinds), 4))

        for op, args in self.ops:
            kinds, values = [], b""
            for value in args:
                if isinstance(value, str):
                    if value not in places:
                        places[value] = len(strings)
                        strings += value.encode("ascii") + b"\0"
                    kinds.append(STRING)
                    values += struct.pack("<i", places[value])
                else:
                    kinds.append(FLOAT if isinstance(value, float) else INT)
                    values += struct.pack("<f" if isinstance(value, float) else "<i", value)
            code += struct.pack("<HB", op, len(args)) + (packed(kinds[:4])[:1] if args else b"\xFF") + packed(kinds[4:]) + values
        code += b"\xFF" * (-len(code) % 16)
        length = len(strings)
        return struct.pack("<4I", len(self.ops), 16 + len(code), length, len(places)) + code + strings + b"\xFF" * (-length % 16)


def _find(ops, op, *args):
    return next(i for i, (code, values) in enumerate(ops) if code == op and list(values[:len(args)]) == list(args))


def _load(*effects, movements=None):
    """Effects for the slots from 100 on, and more movements for the user"""
    names = [f"effect/{name}.chr" for name in effects]
    more = ["chara/ms_shield.chr"] if movements else []
    return ([(0x01, [])] + [(0x12, [name]) for name in names + more] + [(0x13, [])]
            + [(0x14, [100 + i, name]) for i, name in enumerate(names)] + [(0x21, [7, name]) for name in more])


USER = [(0x16, [4, 0]), (0x16, [7, 1]), (0x0C, [5])]
ENEMIES = [(0x16, [4, 0]), (0x16, [1, 1]), (0x4F, [0]), (0x0C, [9])]


def _over_all(slot):
    """An effect over all enemies, the way the game shows the one of Crosscutter Throw"""
    return [(0x15, [slot, 26, "0"]), (0x29, [26, 255]), (0x2A, [26, 2]), (0x2B, [26, 0])]


RING = "effect/w/reheal.chr"                  # Made in abilities.py


def green(model):
    """The colours of Heal's ring, blue as strong as red: white stays white"""
    model = bytearray(model)
    start = model.index(b"TEX0")
    size, = struct.unpack_from("<H", model, start + 0x30)
    first = start + struct.unpack_from("<I", model, start + 0x38)[0]
    assert size * 8 == 32 and first + 32 == len(model)
    for at in range(first, first + 32, 2):
        colour, = struct.unpack_from("<H", model, at)
        struct.pack_into("<H", model, at, colour & 0x3FF | min(31, (colour & 31) + 4) << 10)
    return bytes(model)


def _swap(ops, old, new):
    assert any(old in args for _, args in ops), old
    return [(op, [new if value == old and type(value) is type(old) else value for value in args]) for op, args in ops]


def _ending(raw):
    """What comes after the damage: who faints, who's sent flying, and the text"""
    ops = Script(raw).ops
    return ops[_find(ops, 0x09, 202, 8):]


def multislice(raw):
    """Falcon Slash's movement twice, so four blows, then every enemy's hit at once"""
    swing = [(0x03, [7, "skill"]), (0x08, [40]), (0x15, [100, 26, "0"]), (0x1A, [7, 40]), (0x46, [40]), (0x1A, [7, 260]),
             (0x71, [0.1, 200]), (0x1A, [7, 400]), (0x46, [40]), (0x71, [0.12, 250]), (0x1A, [7, 680])]
    script = Script(raw)
    script.ops = (_load("et0030", movements="ms01_hayabusa") + [(0x45, [101, 101])] + USER
                  + [(0x31, [0.0, 0.92, 0.0]), (0x32, [1.6, -0.1, 5.4])] + swing + [(0x03, [7, "stand"]), (0x08, [30])] + swing
                  + ENEMIES + [(0x45, [203, 203]), (0x46, [0]), (0x3D, []), (0x3F, [300]), (0x50, [0.3, 300]), (0x5F, [0]), (0x5D, [5]),
                     (0x3E, []), (0x43, []), (0x08, [300])] + _ending(raw))
    return script.save()


def one_movement(raw):
    """Build 181: Multislice with Falcon Slash's movement. multislice() loaded Blockenspiel's, and played it twice. Two cuts are
    enough: with a second weapon the game makes them one with each hand, see left_hand.py and slices(). The white trails start with
    the movement, like in Falcon Slash, so they fit. The cuts are at 400 and about 640. The camera is a bit further away and higher,
    because the movement starts with a leap."""
    script = Script(raw)
    script.ops = ops = _swap(script.ops, "chara/ms_shield.chr", f"chara/{SLICES}")
    ops[_find(ops, 0x31)], ops[_find(ops, 0x32)] = (0x31, [0.0, 1.1, 0.0]), (0x32, [1.85, -0.1, 6.3])
    start = _find(ops, 0x03, 7, "skill")
    end = ops.index((0x16, [4, 0]), start)
    ops[start:end] = [(0x03, [7, "skill"]), (0x15, [100, 26, "0"]), (0x1A, [7, 40]), (0x46, [40]), (0x1A, [7, 400]), (0x46, [40]),
                      (0x71, [0.1, 200]), (0x1A, [7, 640]), (0x71, [0.12, 250]), (0x1A, [7, 850])]
    return script.save()


def slices(rom, ndspy):
    """Falcon Slash's file once more for Multislice: the game's movement for one weapon, and left_hand.py's for two at its place behind
    that, so the game finds it the same way. In that one the hand that waits has its weapon across the body, where an axe can't be seen.
    Here the left one stays in front until its cut, and the right one goes the short way back after its own."""
    data = bytes(rom.getFileByName(left_hand.FILE))
    length = struct.unpack_from("<I", data, 8)[0] + 3 & ~3
    size, = struct.unpack_from("<I", data, length + 8)
    files = ndspy.narc.NARC(data[length:length + size])
    like = files.getFileByName(left_hand.MOVEMENT)
    joints = left_hand.read(like)
    # Each arm with the pictures it moves between, and the one it's on its way to
    for arm, start, first, last, goal in ((4, 5), 0, 7, 13, 17), ((6, 7), 14, 14, 19, 19):
        for joint in arm:
            turns = joints[joint][1]
            before = turns[start]
            for frame in range(start, goal):
                turns[frame] = left_hand._mix(before, turns[goal], left_hand._soft((frame - first) / (last - first)))
    files.setFileByName(left_hand.MOVEMENT, left_hand.write(like, joints))
    new = files.save()
    assert len(new) <= size
    return data[:length] + new + bytes(size - len(new))


def thin_air(raw):
    """The enemies' Thin Air: a whirl over everyone while the ground is gone. The user moves like for Wizard Ward."""
    script = Script(raw)
    script.ops = (_load("b112020", movements="ms_mahou") + [(0x45, [881, 881])] + USER
                  + [(0x60, [0.4, 600]), (0x03, [7, "skill"]), (0x1A, [7, 400]), (0x60, [0.0, 250]), (0x1A, [7, 650]),
                     (0x6A, [0]), (0x77, [0]), (0x78, [0]), (0x46, [0])] + ENEMIES + _over_all(100)
                  + [(0x46, [1]), (0x3D, []), (0x50, [0.3, 300]), (0x37, [-1, -1]), (0x5F, [0]), (0x5D, [5]), (0x3E, []),
                     (0x43, []), (0x08, [500]), (0x60, [0.5, 500]), (0x6A, [1]), (0x77, [1]), (0x78, [1])] + _ending(raw))
    return script.save()


def wind_first(raw):
    """Build 164: Thin Air's damage waits until the whirl is strong, 300 ms after it starts"""
    script = Script(raw)
    script.ops.insert(_find(script.ops, 0x3D), (0x08, [300]))
    return script.save()


def for_two(raw, party):
    """Build 170: a spell for one ally, the way the game shows `party`, which is for everybody: all its targets in the picture and
    the effect on each. The effect, its sound and when it shows are this spell's."""
    one, script = Script(raw), Script(party)
    own = {op: args for op, args in one.ops if op in (0x12, 0x45, 0x75)}
    script.ops = [(op, own.get(op, args)) for op, args in script.ops]
    at = _find(script.ops, 0x14)
    script.ops[at] = (0x14, [script.ops[at][1][0], own[0x12][0]])
    return script.save()


def then_both(raw, party, effect):
    """Build 170: an ability for its user, and then a short effect on both allies, like in `party`. The ability's own effect takes
    too long for a second time."""
    script, scene = Script(raw), Script(party).ops
    start = script.ops[:_find(script.ops, 0x3D)]
    if start[-1] != (0x1A, [7]):
        start.append((0x1A, [7]))           # Waits until the user's movement is over
    at = _find(start, 0x13)
    start.insert(at, (0x12, [effect]))
    start.insert(_find(start, 0x14) + 1, (0x14, [101, effect]))
    script.ops = start + scene[_find(scene, 0x4F):]
    return script.save()


def reheal(raw):
    """Heal with a green ring"""
    script = Script(raw)
    script.ops = _swap(script.ops, "effect/em1500.chr", RING)
    return script.save()


def again(raw, numbers):
    """The game's own scripts for HP Regen after a round once more, with Reheal's ring, under new numbers"""
    script = Script(raw)
    for number, like in numbers.items():
        first = script.ops.index((0x01, [like]))
        last = next(i for i in range(first, len(script.ops)) if script.ops[i][0] == 0x02)
        # The ring goes around the middle of a character, like Heal's
        ops = [(0x75, [0, 1.0, 0.375]) if op == (0x44, [1]) else op for op in script.ops[first + 1:last + 1]]
        script.ops += [(0x01, [number])] + _swap(ops, "effect/eb0030.chr", RING)
    new = script.save()
    assert Script(new).ops == script.ops
    return new


# Crackerwhack's rocks, and the ones for laying the trap and for the trap itself. The last two are made in abilities.py
CRACKERWHACK, LAID, ROCKS = "effect/et0940.chr", "effect/w/laid.chr", "effect/w/rocks.chr"


def no_middle(model):
    """The rocks without the tall one in the middle: its part of the model is switched off"""
    part = (model.index(b"a_04_1\0") - model.index(b"out\0")) // 16
    shown = bytes([0x66, part, 0, 0, part, 0, 0x02, part])
    assert model.count(shown + b"\1") == 1
    return model.replace(shown + b"\1", shown + b"\0")


def no_spray(fading):
    """The rocks without the dust that sprays up with the tall one, in pictures 22 and 23"""
    for shown in ((10, 11, 17, 18, 22, 23), (19, 20, 22, 23)):
        old, new = (bytes(25 * (i in shown and i < end) for i in range(44)) for end in (44, 22))
        assert fading.count(old) == 1
        fading = fading.replace(old, new)
    return fading


def at_once(settings):
    """The rocks without the half second before the first one comes out of the ground"""
    settings = bytearray(settings)
    assert struct.unpack_from("<3f", settings, 0x20) == (1.0, 43.0, 0.25)      # The first picture, the last one and the speed
    struct.pack_into("<f", settings, 0x20, 9.0)
    return bytes(settings)


def trap(raw, numbers):
    """Rubblerouser's trap goes off: the rocks come up under whoever's in the picture, and the tall one in the middle, the
    last one, hurts. The game shows the damage when the script gets to 3D, so that waits for the rock."""
    script = Script(raw)
    (number, like), = numbers.items()
    at = script.ops.index((0x01, [like]))
    ops = script.ops[at + 1:next(i for i in range(at, len(script.ops)) if script.ops[i][0] == 0x02) + 1]
    assert [op for op, _ in ops[:6]] == [0x16, 0x16, 0x0C, 0x3D, 0x4E, 0x5D]
    script.ops += ([(0x01, [number]), (0x12, [ROCKS]), (0x13, []), (0x14, [100, ROCKS]), (0x45, [258, 258])] + ops[:3]
                   + [(0x46, [0]), (0x15, [100, 28, "0"]), (0x29, [28, 255]), (0x2A, [28, 7, 24]), (0x2B, [28, 0]), (0x08, [900]),
                      (0x3D, []), (0x50, [0.25, 300])] + ops[4:])
    return script.save()


def rubblerouser(raw):
    """Crackerwhack without the damage and the tall rock in the middle, and with only one enemy in the picture"""
    script = Script(raw)
    script.ops = ops = _swap(script.ops, CRACKERWHACK, LAID)
    at = _find(ops, 0x16, 1, 1)
    assert [op for op, _ in ops[at:at + 6]] == [0x16, 0x4F, 0x15, 0x29, 0x2A, 0x2B]
    ops[at], ops[at + 1] = (0x16, [15, 1]), (0x0C, [6])
    ops[_find(ops, 0x2A, 28)] = (0x2A, [28, 7, 15])
    first, last = _find(ops, 0x3D), _find(ops, 0x3E)
    assert [op for op, _ in ops[first:last]] == [0x3D, 0x37, 0x50, 0x5D]
    del ops[first + 1:last]
    return script.save()


def cop_out(raw):
    """Back Atcha, only that the user ducks to the side, Blockenspiel's movement"""
    script = Script(raw)
    ops = script.ops
    first = _find(ops, 0x12)
    ops.insert(first, (0x12, ["chara/ms_shield.chr"]))
    ops.insert(_find(ops, 0x14) + 1, (0x21, [7, "chara/ms_shield.chr"]))
    ops.insert(_find(ops, 0x15), (0x03, [7, "skill"]))
    ops.insert(_find(ops, 0x3D), (0x1A, [7]))
    ops.insert(_find(ops, 0x43), (0x08, [1400]))           # The sentence has two lines
    return script.save()


def fource_break(raw):
    """The glow of Life Fource around the user, Rake 'n' Break's blow, and Spooky Aura's circle under the enemy"""
    script = Script(raw)
    ops = script.ops
    fource, blow, circle = "effect/et2741.chr", "effect/et0640.chr", "effect/em1220.chr"
    start, hit = _find(ops, 0x16, 4, 0), _find(ops, 0x0A, 108)
    assert ops[start:start + 5] == [(0x16, [4, 0]), (0x16, [7, 1]), (0x16, [15, 1]), (0x4F, [2]), (0x0C, [1])]
    assert [op for op, _ in ops[hit + 1:hit + 6]] == [0x3D, 0x50, 0x5D, 0x3E, 0x1A]
    # The circle comes with the second sentence, about the resistance
    ops[hit + 4:hit + 6] = [(0x3F, [1000]), (0x47, [0]), (0x42, [102]), (0x75, [0, 1.2, 0.3]), (0x76, [1, 2.0, 1.0]), (0x3E, []),
                            (0x1A, [7, 700]), (0x45, [160, 160])]
    # What's loaded between 24 and 25 goes away again, so the two movements don't get mixed up
    script.ops = ([(0x01, []), (0x60, [0.7, 300]), (0x12, [blow]), (0x12, [circle]), (0x12, ["chara/ms12_rekkou.chr"]), (0x13, []),
                   (0x14, [101, blow]), (0x14, [102, circle]), (0x24, []), (0x12, [fource]), (0x12, ["chara/ms_force.chr"]), (0x13, []),
                   (0x14, [100, fource]), (0x21, [7, "chara/ms_force.chr"]), (0x45, [328, 328])] + USER
                  + [(0x03, [7, "skill"]), (0x15, [100, 26, "0"]), (0x1A, [7, 300]), (0x46, [1]), (0x1A, [7]), (0x08, [100]), (0x28, [100]),
                     (0x25, []), (0x21, [7, "chara/ms12_rekkou.chr"]), (0x45, [239, 239])]
                  + ops[start:])
    return script.save()


def backdraft(raw):
    """Reverse Cycle, and then its whirl once more around the ally"""
    script = Script(raw)
    ops = script.ops
    at = _find(ops, 0x3D)
    ops[at:at + 1] = [(0x16, [4, 0]), (0x16, [15, 1]), (0x0C, [6, 0, 0.0, 0.21, 1.1]), (0x46, [1]), (0x3D, []), (0x42, [100]), (0x3F, [600])]
    return script.save()


def drain_magic(raw):
    """The enemies' Drain Magic. Their script only counts for their number."""
    script = Script(raw)
    assert script.ops[0] == (0x01, [469])
    script.ops[0] = (0x01, [])
    return script.save()


def ripple(raw):
    """Disruptive Wave with only one enemy in the picture"""
    script = Script(raw)
    ops = script.ops
    at = _find(ops, 0x16, 1, 1)
    assert [op for op, _ in ops[at:at + 7]] == [0x16, 0x4F, 0x0C, 0x15, 0x29, 0x2A, 0x2B]
    ops[at], ops[at + 1:at + 3], = (0x16, [15, 1]), [(0x0C, [6])]
    ops[_find(ops, 0x2A, 27)] = (0x2A, [27, 7, 15])
    ops.insert(_find(ops, 0x3D) + 1, (0x3F, [900]))     # Every attribute has its own sentence
    del ops[_find(ops, 0x08, 1100)]                     # The last one doesn't stay longer than the others, see reading() in abilities.c
    return script.save()


def salvation(raw):
    """Hustle Dance, then Kerplunk's camera with Kazing's light on everyone who gets up"""
    script = Script(raw)
    ops = script.ops
    end = _find(ops, 0x45, 101, 101)
    dance = [op for op in ops[:end] if op[1] != ["effect/eb0030.chr"] and op != (0x14, [101, "effect/eb0030.chr"])]
    at = _find(dance, 0x12, "chara/ms13_hasle.chr")
    dance.insert(at, (0x12, ["effect/em1640.chr"]))
    dance.insert(_find(dance, 0x14, 100) + 1, (0x14, [101, "effect/em1640.chr"]))
    script.ops = (dance + [(0x45, [175, 175]), (0x16, [4, 0]), (0x16, [24, 1]), (0x0C, [5]), (0x3D, []), (0x4E, [1]), (0x5D, [1]),
                           (0x6D, [101]), (0x41, [1500]), (0x3F, [2800]), (0x6E, [0]), (0x3E, []), (0x43, []), (0x08, [300]), (0x02, [])])
    return script.save()


def divination():
    """Praying, and the light from above of Choir of Angels: on the user, then on the enemy"""
    light = "effect/ex0210.chr"
    script = Script(bytes(16))
    script.ops = [
        (0x01, []), (0x12, [light]), (0x12, ["chara/ms_inori.chr"]), (0x13, []), (0x14, [100, light]), (0x21, [7, "chara/ms_inori.chr"]),
        (0x45, [293, 293]), (0x16, [4, 0]), (0x16, [7, 1]), (0x16, [34, 0]), (0x0C, [5]), (0x60, [0.5, 500]), (0x03, [7, "skill"]),
        (0x08, [200]), (0x15, [100, 26, "0"]), (0x46, [0]), (0x1A, [7, 100]), (0x08, [1900]),
        (0x16, [4, 0]), (0x16, [15, 1]), (0x0C, [6]), (0x15, [100, 27, "0"]), (0x29, [27, 255]), (0x2A, [27, 7, 15]), (0x2B, [27, 0]),
        (0x08, [1100]), (0x3D, []), (0x5D, [5]), (0x3E, []), (0x43, []), (0x08, [300]), (0x02, [])]
    return script.save()
