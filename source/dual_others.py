"""Build 161: the second blow of someone with two axes, hammers, wands, fans, claws or boomerangs is with the left hand.

The battle scripts of swords and knives ask whether the one attacking hits twice. Those of the other kinds never do, so
two weapons gave one movement and both numbers at once. This adds the question to five scripts. The movement for it is
made from the player's own copy of the game: the first blow is the start of the first attack, the second one is the
second attack mirrored, with a small hop while the feet change sides. It gets a mirrored white trail of its own.

Each blow does what a hit of the game does, at the picture where its weapon touches the enemy: the script starts the hits
of the first blow there, and those of the second one when that touches. A blow that misses shows the game's miss. A
Falcon blade in the left hand hits twice, so it gets a third blow: the first attack mirrored.

Two boomerangs are thrown one after the other: the first attack up to the throw, then the same one mirrored. The second
flies on a mirrored copy of the game's own file for the thrown boomerang.

With another kind behind a boomerang or a whip, that comes first and hits everyone it does alone. Then the one attacking
steps up to the first enemy and strikes with the left hand: the first attack of that kind mirrored, and for a Falcon blade
the second one too. A whip behind a boomerang, or the other way round, strikes the first enemy like a sword.
The game shows the enemies hit by a boomerang or whip from the front, and next to a big boss there's no room for whoever steps
up. So with a boss, the strike has the game's wide view from higher up."""
import struct

from ndspy import lz10

import hero_moves
import left_hand
from formats import archive, decode, u32
from left_hand import _mix, _turn

PARTY = "data/pack_lv5/chara_mp.gp2"
LIKE, MOVEMENT, SETTINGS = "data/chara/ms01_hayabusa.chr", "skill.nsbca", "ms01_hayabusa.bcfg"
FOLDER = "two"                              # In data/chara: the game only loads from folders it knows
CUT, OVER, BACK = 12, 4, 4                  # Pictures of the first attack, then the second one; see movement()
HOP = 1.75, 2.5, 1.75                       # How much higher the hip is, each time the feet change sides
HIP = 2                                     # The joint the hop lifts; the two before it stay at the middle
MIDDLE = 0, 1
PAIR = 0, 1, 2, 3, 6, 7, 4, 5, 8, 9, 12, 13, 10, 11                 # Each joint's one on the other side

# For each kind: the white trail of its second attack, the first one's has 00 at the end; what the script loads for that
# one (a number of an effect the game knows, or a file); the step towards the enemy; the sounds of a swing and of a hit;
# the pictures of the first and second attack where the weapon touches; the picture the second attack starts at, for as
# much time between the two hits as two swords have.
KINDS = {
    "03": ("eb1410", "effect/eb1400.chr", (0, 450, 0.5), 40, 81, 10.4, 7.8, 4),     # Hammers
    "05": ("eb0810", "effect/eb0800.chr", (0.0, 0.45, 0.5), 40, 81, 9.5, 8.5, 5),   # Wands
    "07": ("eb1310", 3001300, (0.06, 0.27, 0.5), 40, 81, 11.4, 8.4, 4),             # Axes
    "12": ("eb1110", 3001100, (0.16, 0.42, 0.5), 41, 85, 9.5, 8.5, 5),              # Claws
    "13": ("eb1210", 3001200, (0.0, 0.55, 0.75), 40, 80, 11.2, 8.5, 4),             # Fans
}
FIRST_LENGTH, SECOND_LENGTH = 19, 17        # Pictures of their attacks

# The left hand's strike behind a boomerang or whip: like in KINDS, and which hundreds of items it is for. In the game
# knives cut like swords and hammers strike like axes, and that's one here too, because there isn't much room for a script.
SWORD = "eb0510", 3000500, (0.0, 0.55, 0.75), 40, 80, 11.2, 8.5, 4
# Everything else is like a sword, also a boomerang or whip. The step to the enemy is too short to throw one.
STRIKES = {"07": (KINDS["07"], 20200, 19150), "05": (KINDS["05"], 20400), "12": (KINDS["12"], 20800),
           "13": (KINDS["13"], 20100), "01": (SWORD,)}
PAUSE = 400                                 # Between the last hit of the right hand and the step
ITS_OWN = 103, 29                           # The place of the strike's trail, and of what it is drawn on
# Everyone in a battle has 21456 bytes for their poses and their script, which takes more there than in its file. With this
# many in the file of the boomerang 164 were left, and with 960 more the battle didn't start.
ROOM = 18644

# Boomerangs: pictures of the throw, then the same one mirrored from THROW_FIRST on, once the right one is away
THROW_CUT, THROW_FIRST, THROW_LENGTH = 13, 4, 22
FLIGHT = "mp0208bw.chr"                     # The thrown boomerang: its movement carries the hand's weapon away
SHAKE, BEHIND = (0.2, 300), 450             # The game's shake for each hit, and how much later the second one comes
RIGHT_WEAPON, LEFT_WEAPON = 34, 53           # The script's numbers for the two weapons
# A question of the scripts that the game has but none of them asks. Its code now asks: does this attack hit someone with
# the second hand too? With a boomerang in the main hand, TWO is only for two boomerangs.
BOTH, BOTH_AT = 9, 0x021E3B70
BOTH_WAS = "1d57faeb"                       # Its first instruction
TWO, THREE = 1.0, 2.0                       # What it is asked: is there a second blow, or even a third one?
STEP = 3.0                                  # The same as TWO, but two boomerangs never get to it
NO_BOSS = 4.0                               # Is the first one it hits an ordinary enemy?
# And for numbers from 19000 on: is the second weapon one of the hundred from there on?
# Where a script starts the hits, it can now ask for one blow's. This place goes through everyone who is hit.
HITS, HITS_WAS = 0x021ECCD0, "010054e3"
# The script of Falcon Slash says this first: a critical or blocked hit then doesn't slow the attack down.
AT_FULL_SPEED = 0x72, 1
FIRST, SECOND, THIRD = BLOWS = 0x40, 0x80, 0xC0     # With the numbers that command 5d already knows
# The code for both, in place of the game's command 62, which no script has
CODE, CODE_END, CODE_WAS = 0x021E75A4, 0x021E7890, "f84f2de9"


def _float(value):
    return struct.unpack("<I", struct.pack("<f", value))[0]


def _soft(frame, start, stop):
    part = min(max((frame - start) / (stop - start), 0), 1)
    return part * part * (3 - 2 * part)


# --- The movement

def _mirrored(pose):
    """A picture as each joint's place and turn, seen in a mirror"""
    result = []
    for joint, other in enumerate(PAIR):
        place, (a, b, c, d, e, f, g, h, i) = pose[other]
        result.append((place and [-place[0], place[1], place[2]], [a, -b, -c, -d, e, f, -g, h, i]))
    return result


def _arc(first, second, part):
    """A turn that far along the shortest way from one to the other, at an even speed. _mix() does that for the middle,
    so this halves the way until it's there. That needs no angles, which could differ from computer to computer."""
    if part <= 0 or part >= 1:
        return second if part >= 1 else first
    low, high = 0.0, 1.0
    while True:
        middle, turn = (low + high) / 2, _mix(first, second, 0.5)
        if middle == part:
            return turn
        if part < middle:
            high, second = middle, turn
        else:
            low, first = middle, turn


def _between(first, second, part):
    return [(a and [x * (1 - part) + y * part for x, y in zip(a, b)], _arc(s, t, part))
            for (a, s), (b, t) in zip(first, second)]


def movement(first, cut, *more):
    """Pictures 0 to cut of the first attack, then others mirrored, each as (the attack, its first picture, its last one)
    and going over from the one before in OVER pictures. The feet change sides after the first attack, and back again
    over the last BACK pictures."""
    def pictures(data):
        joints = hero_moves.read(data)
        assert len(joints) == len(PAIR)
        assert joints[HIP][0][0] is not None and all(joints[joint][0][0] is None for joint in MIDDLE)
        length = len(joints[0][1])
        # Every joint keeps its place: one that is written without it sits on the joint before, and the legs are gone.
        rows = [([[0, 0, 0]] * length if joint in MIDDLE else places, turns)
                for joint, (places, turns) in enumerate(joints)]
        return [[(places[n], turns[n]) for places, turns in rows] for n in range(length)]

    first = pictures(first)
    assert len(first) > cut
    result = first[:cut + 1]
    for number, (data, start, end) in enumerate(more, 1):
        attack, before = pictures(data), result[-1]
        assert start + OVER <= end < len(attack)
        for i, frame in enumerate(range(start, end + 1), 1):
            back = _soft(frame, end - BACK, end) if number == len(more) else 0
            side = _between(_mirrored(attack[frame]), attack[frame], back)
            result.append(_between(before, side, _soft(i, 0, OVER)))
    for frame, height in [*enumerate(HOP, cut + 1), *enumerate(HOP, len(result) - BACK)]:
        (x, y, z), turn = result[frame][HIP]
        result[frame] = [*result[frame][:HIP], ([x, y + height, z], turn), *result[frame][HIP + 1:]]
    return [([picture[joint][0] for picture in result], [picture[joint][1] for picture in result])
            for joint in range(len(PAIR))]


def _file(rom, ndspy, joints):
    """A movement file like the one of Falcon Slash"""
    files = ndspy.narc.NARC(bytes(rom.getFileByName(LIKE)))
    files.setFileByName(MOVEMENT, hero_moves.write(files.getFileByName(MOVEMENT), joints))
    settings = bytearray(files.getFileByName(SETTINGS))
    end = struct.pack("<f", 28.0)
    assert settings.count(end) == 1
    at = settings.index(end)
    settings[at:at + 4] = struct.pack("<f", len(joints[0][1]) - 1)
    files.setFileByName(SETTINGS, bytes(settings))
    # two_weapons.py knows Falcon Slash's file by this word and would put its own movement into ours.
    result = files.save().replace(b"hayabusa", b"twoblows")
    assert b"hayabusa" not in result
    return result


def strikes(blows):
    """The left hand's one or two blows as movement() takes them, where each one's first picture would be, and how many
    pictures there are"""
    if blows == 1:
        return [("attack1a", 1, FIRST_LENGTH - 1)], [0], FIRST_LENGTH
    *_, touch, _, start = SWORD
    more = [("attack1a", 1, int(touch) + 1), ("attack1b", start, SECOND_LENGTH - 1)]
    second = int(touch) + 2
    return more, [0, second - start], second + SECOND_LENGTH - start


def _attacks(rom, ndspy, kind, *names):
    attacks = ndspy.narc.NARC(bytes(rom.getFileByName(f"data/chara/mp02{kind}be.chr")))
    return [attacks.getFileByName(f"{name}.nsbca") for name in names]


def mirrored_flight(data, ndspy):
    """The thrown boomerang's file with its way on the other side. It has no model that would need a mirror."""
    files = ndspy.narc.NARC(data)
    number, = (n for n in range(len(files.files)) if files.filenames.filenameOf(n).endswith(".nsbca"))
    files.files[number] = trail_movement(bytes(files.files[number]))
    return files.save()


# --- The white trail on the other side

def trail_movement(data):
    """Its movement in a mirror: the places' x, and each turn"""
    data = bytearray(data)
    block = u32(data, 16)
    base = block + u32(data, _entries(data, block + 8)[0])
    assert data[block:block + 4] == b"JNT0" and data[base:base + 4] == b"J\0AC"
    frames, joints, _, short, long = struct.unpack_from("<2H3I", data, base + 4)
    short, long = short + base, long + base
    ways, turns = {}, {}                    # Where the values are, each one only once

    def keys(info):                         # Some are only there for every second or fourth picture, up to the last ones
        step, last = 1 << (info >> 30), info >> 16 & 0x1FFF
        return last // step + frames - last if frames > last else (frames + step - 2) // step + 1

    for joint in range(joints):
        at = base + struct.unpack_from("<H", data, base + 20 + 2 * joint)[0]
        flags = u32(data, at)
        at += 4
        if flags & 1:
            continue
        if not flags & 6:
            for axis, fixed in enumerate((8, 16, 32)):
                if flags & fixed:
                    if not axis:
                        ways[at] = 4
                    at += 4
                    continue
                info, start = struct.unpack_from("<2I", data, at)
                at += 8
                size = 2 if info >> 29 & 1 else 4
                if not axis:
                    ways.update((base + start + size * key, size) for key in range(keys(info)))
        if not flags & 0xC0:
            if flags & 0x100:
                turns[struct.unpack_from("<H", data, at)[0]] = None
            else:
                info, start = struct.unpack_from("<2I", data, at)
                for key in range(keys(info)):
                    turns[struct.unpack_from("<H", data, base + start + 2 * key)[0]] = None
    for at, size in sorted(ways.items()):
        value = int.from_bytes(data[at:at + size], "little", signed=True)
        data[at:at + size] = (-value).to_bytes(size, "little", signed=True)
    for index in sorted(turns):
        if index & 0x8000:
            _mirror_short(data, short + 6 * (index & 0x7FFF))
        else:
            # Its first five numbers: one row and two of the next. The sixth is in the low bits and stays.
            at = long + 10 * index
            a, b, c, d, e = words = struct.unpack_from("<5h", data, at)
            new = (a >> 3, -(b >> 3), -(c >> 3), -(d >> 3), e >> 3)
            struct.pack_into("<5h", data, at, *(max(-4096, min(4095, value)) << 3 | word & 7
                                                for value, word in zip(new, words)))
    return bytes(data)


def _mirror_short(data, at):
    """One turn in its short form: which of the nine numbers is 1 or -1, two of the others and two signs"""
    info, a, b = struct.unpack_from("<H2h", data, at)
    pivot = info & 15
    turn = [round(value * 4096) for value in _turn(data, at, 0, 0x8000)]
    for place in (1, 2, 3, 6):
        turn[place] = -turn[place]
    a, b, c, d = (turn[place] for place in left_hand.SHORT[pivot])
    minus_c = c == -b if b else bool(info & 32)     # A number that is 0 keeps its sign bit
    minus_d = d == -a if a else bool(info & 64)
    info = info & ~0x7F | pivot | (16 if turn[pivot] < 0 else 0) | minus_c << 5 | minus_d << 6
    struct.pack_into("<H2h", data, at, info, a, b)


# How many words follow each command in a list of points to draw
SIZES = {0x00: 0, 0x11: 0, 0x15: 0, 0x20: 1, 0x21: 1, 0x22: 1, 0x23: 2, 0x24: 1, 0x25: 1, 0x26: 1, 0x27: 1, 0x28: 1,
         0x29: 1, 0x2A: 1, 0x2B: 1, 0x30: 1, 0x31: 1, 0x32: 1, 0x33: 1, 0x34: 32, 0x40: 1, 0x41: 0}


def _entries(data, at):
    """Where the entries of one of the file's lists of names are"""
    where = at + struct.unpack_from("<H", data, at + 6)[0]
    size = struct.unpack_from("<H", data, where)[0]
    return [where + 4 + size * number for number in range(data[at + 1])]


def trail_model(data):
    """Its model in a mirror: the joints, the points and their normals, and which side of a face is drawn"""
    data = bytearray(data)
    block, = (at for at in (u32(data, 16 + 4 * n) for n in range(struct.unpack_from("<H", data, 14)[0]))
              if data[at:at + 4] == b"MDL0")
    model = block + u32(data, _entries(data, block + 8)[0])

    def negate(at):
        struct.pack_into("<h", data, at, max(-32768, min(32767, -struct.unpack_from("<h", data, at)[0])))

    def negate_ten(at):                     # x in the low ten bits
        word = u32(data, at)
        struct.pack_into("<I", data, at, word & ~0x3FF | -(word & 0x3FF) & 0x3FF)

    joints = model + 0x40
    for entry in _entries(data, joints):
        at = joints + u32(data, entry)
        flags = struct.unpack_from("<H", data, at)[0]
        at += 4
        if not flags & 1:
            struct.pack_into("<i", data, at, -struct.unpack_from("<i", data, at)[0])
            at += 12
        if flags & 2:
            continue
        if flags & 8:                       # The short form of a turn, with its first word in the joint's flags
            turn = bytearray(struct.pack("<H", flags >> 4 & 127) + data[at:at + 4])
            _mirror_short(turn, 0)
            struct.pack_into("<H", data, at - 4, flags & ~(127 << 4) | (struct.unpack_from("<H", turn)[0] & 127) << 4)
            data[at:at + 4] = turn[2:]
        else:
            for number in (0, 1, 2, 5):     # Eight numbers without the first: _01, _02, _10 and _20
                negate(at + 2 * number)
    materials = model + u32(data, model + 8)
    for entry in _entries(data, materials + 4):
        at = materials + u32(data, entry) + 12
        word = u32(data, at)
        side = word >> 6 & 3
        struct.pack_into("<I", data, at, word & ~0xC0 | ((side & 1) << 1 | side >> 1) << 6)
    shapes, done = model + u32(data, model + 12), set()
    for entry in _entries(data, shapes):
        shape = shapes + u32(data, entry)
        at, size = shape + u32(data, shape + 8), u32(data, shape + 12)
        assert at not in done
        done.add(at)
        end = at + size
        while at < end:
            commands = data[at:at + 4]
            at += 4
            for command in commands:
                if command in (0x23, 0x25, 0x26):   # x is the first half of the word
                    negate(at)
                elif command in (0x21, 0x24, 0x28):
                    negate_ten(at)
                at += 4 * SIZES[command]            # No matrix commands in these
    return bytes(data)


def trail(rom, ndspy, name):
    files = ndspy.narc.NARC(bytes(rom.getFileByName(f"data/effect/{name}.chr")))
    changed = 0
    for number, data in enumerate(files.files):
        ending = files.filenames.filenameOf(number).rsplit(".", 1)[-1]
        if ending in ("nsbca", "nsbmd"):
            files.files[number] = (trail_movement if ending == "nsbca" else trail_model)(bytes(data))
            changed += 1
    assert changed >= 2
    return files.save()


# --- The battle scripts

def _commands(data):
    """Each command with its place in the file and its arguments as (kind, word), and where they end. Behind them there
    is only filling up to a multiple of 16, or nothing."""
    number, end = struct.unpack_from("<2I", data)
    at, result = 16, []
    for _ in range(number):
        word = u32(data, at)
        count, kinds = word >> 16 & 255, word >> 24
        result.append((at, word & 0xFFFF, [(kinds >> 2 * n & 3, u32(data, at + 4 + 4 * n)) for n in range(count)]))
        at += 4 + 4 * count
    assert at <= end < at + 16 and data[at:end] == b"\xff" * (end - at)
    return result, at


class _Script:
    """A battle script of the game, and rows of commands written with its texts"""

    def __init__(self, old):
        self.old = old
        self.count, start, length, strings = struct.unpack_from("<4I", old)
        self.text, self.offsets = bytearray(old[start:start + length]), {}
        place = 0
        for part in bytes(self.text).split(b"\0")[:-1]:
            self.offsets.setdefault(part.decode("latin1"), place)
            place += len(part) + 1
        self.commands, self.end = _commands(old)
        assert self.commands[0][1:] == (0x10, []) and self.count == len(self.commands)

    def value(self, kind, word):
        """An argument as rows() takes it"""
        if kind == 2:
            return round(struct.unpack("<f", struct.pack("<I", word))[0], 3)
        return word if kind == 1 else self.text[word:self.text.index(0, word)].decode("latin1")

    def rows(self, commands):
        out = b""
        for op, *args in commands:
            kinds, words = 0 if args else 0xFF, []
            for n, value in enumerate(args):
                if isinstance(value, str):
                    if value not in self.offsets:
                        self.offsets[value] = len(self.text)
                        self.text.extend(value.encode() + b"\0")
                    words.append(self.offsets[value])
                else:
                    of, word = (1, value) if isinstance(value, int) else (2, _float(value))
                    kinds |= of << 2 * n
                    words.append(word & 0xFFFFFFFF)
            out += struct.pack(f"<{1 + len(words)}I", op | len(words) << 16 | kinds << 24, *words)
        return out

    def build(self, *more):
        """With more commands, each as (the place of the command they come before, rows)"""
        code, place, count = b"", 16, self.count
        for at, rows in more:
            code += self.old[place:at] + self.rows(rows)
            place, count = at, count + len(rows)
        code += self.old[place:self.end]
        code += b"\xff" * (-(16 + len(code)) % 16)
        data = struct.pack("<4I", count, 16 + len(code), len(self.text), len(self.offsets))
        data += code + bytes(self.text)
        return data + bytes(-len(data) % 16)


def _when(picture, pictures):
    """How much of a movement with that many pictures is over at this one, as the scripts count it"""
    return round((picture - 1) / (pictures - 2), 3)


def _hits(blow, shake, *more):
    """Starts the hits of one blow, each with the game's own shake"""
    return [(0x3D,), *more, (0x50, *shake), (0x5D, 1 | blow), (0x3E,)]


def plan(kind, blows):
    """For two or three blows: the attacks behind the first one, as movement() takes them. Then for each of them all where
    its first picture would be in the movement and where its weapon touches, and how many pictures there are."""
    *_, touch, second_touch, start = KINDS[kind]
    if blows == 2:
        more = [("attack1b", start, SECOND_LENGTH - 1)]
    else:                                               # A Falcon blade: the left hand cuts forth and back
        more = [("attack1b", start, int(second_touch) + 1), ("attack1a", int(touch) - 4, FIRST_LENGTH - 1)]
    places, pictures = [0], CUT + 1
    for _, first, last in more:
        places.append(pictures - first)
        pictures += last - first + 1
    return more, places, [place + at for place, at in zip(places, (touch, second_touch, touch))], pictures


def script(old, kind):
    """The game's own script of this kind with two questions behind its first command, and a branch for each yes"""
    trail_name, first_trail, step, swing, hit = KINDS[kind][:5]
    name = f"mp02{kind}"
    s = _Script(old)
    assert f"chara/{name}be.chr" in s.offsets and "skill" not in s.offsets
    assert [tuple(s.value(*arg) for arg in args) for _, op, args in s.commands if op == 0x05] == [step]
    assert not any(op == 0x0A and args[0][1] in (9, 20, 21, 22, 23) for _, op, args in s.commands if args)
    commands = [(op, *(s.value(*arg) for arg in args)) for _, op, args in s.commands]
    start = commands.index((0x0A, 1))
    assert commands[start + 1] == (0x46, hit)
    # Behind the last hit and the end of the movement all attacks go on the same way
    end, = (n for n in range(4, len(commands)) if commands[n - 4:n] == [(0x5D, 1), (0x3E,), (0x43,), (0x1A, 7)])
    shake = commands[end - 5][1:]
    assert commands[end - 5][0] == 0x50
    if isinstance(first_trail, int):
        load, use = (0x1D, first_trail), (0x1E, 100, first_trail)
    else:
        load, use = (0x12, first_trail), (0x14, 100, first_trail)

    def attack(blows, label, others):
        _, places, touches, pictures = plan(kind, blows)
        ours = f"chara/{FOLDER}/two{kind}{'t' if blows == 3 else ''}.chr"
        trails = {101: f"chara/{FOLDER}/two{kind}e.chr", 102: f"chara/{FOLDER}/two{kind}f.chr"}
        trails = {slot: trails[slot] for slot in range(101, 100 + blows)}
        # The step is as fast as before although the movement is longer. The game takes 450 as 0.45.
        span = (FIRST_LENGTH - 1) / (pictures - 2)
        near, there = (round((value / 1000 if isinstance(value, int) else value) * span, 3) for value in step[:2])
        events = [(place, 0, [(0x15, slot, slot - 74, "0")]) for slot, place in zip(trails, places[1:])]
        late = [event for event in events if event[0] > touches[0]]
        events.append((touches[0], 1, [
            # When someone steps in or hits back, the hits start here and come one after the other, as with two swords
            (9, others, 11), (9, others, 10), (9, others, 7), (0x46, hit), *_hits(FIRST, shake)]))
        for blow, touch in zip(BLOWS[1:], touches[1:]):
            events += [(touch - 2.8, 0, [(0x46, swing)]), (touch, 1, [(0x46, hit), *_hits(blow, shake)])]

        def follow(events):
            return [command for place, _, rows in sorted(events)
                    for command in [(0x1A, 7, _when(place, pictures)), *rows]]

        return [
            (9, 1),                                     # What is before this goes on at label 1, past ours
            (0x0A, label), load, *((0x12, trail) for trail in trails.values()), (0x12, ours), (0x13,), use,
            *((0x14, slot, trail) for slot, trail in trails.items()), (0x21, 7, ours), (0x45, 101, 101),
            (0x03, 7, "skill"), (0x15, 100, 26, "0"), (0x05, near, there, step[2]), (0x46, swing), AT_FULL_SPEED,
            *follow(events), (0x43,), (0x1A, 7), (9, 20, 0),
            (0x0A, others), *follow(late),
        ]

    return s.build((16 + 4, [(9, 22, BOTH, THREE), (9, 9, BOTH, TWO)]),
                   (s.commands[start][0], attack(2, 9, 21) + attack(3, 22, 23)), (s.commands[end][0], [(0x0A, 20)]))


def throws(old):
    """The boomerang's script. Its branch is the game's own start with our movement, the second boomerang's flight and the
    left hand's weapon on it. Then the first one goes through the enemies, and the second one right behind it."""
    s = _Script(old)
    step, *_ = steps_up(s)
    assert not any(op == 0x0A and args in ([(1, 5)], [(1, 9)]) for _, op, args in s.commands)
    wait, = (n for n, (_, op, args) in enumerate(s.commands) if op == 0x1A and args == [(1, 7)])
    ours, other = f"chara/{FOLDER}/two08.chr", f"chara/{FOLDER}/two08w.chr"
    own, flight = "chara/mp0208be.chr", f"chara/{FLIGHT}"
    pictures = THROW_CUT + 1 + THROW_LENGTH - THROW_FIRST

    def when(picture):
        return _when(picture, pictures)

    changes = {
        (0x12, own): [(0x12, own), (0x12, ours), (0x12, other)],
        (0x14, 101, flight): [(0x14, 101, flight), (0x14, 102, other)],
        (0x21, 7, own): [(0x21, 7, ours)],
        (0x03, 7, "attack1a"): [(0x03, 7, "skill")],
    }
    commands = [(op, *(s.value(*arg) for arg in args)) for _, op, args in s.commands]
    start, hit = commands[1:wait], commands.index((0x3D,))
    end = commands.index((0x43,)) + 1
    assert commands[hit:end] == [(0x3D,), (0x3F, 100), (0x50, *SHAKE), (0x5F, 0), (0x5D, 5), (0x3E,), (0x08, 800), (0x43,)]
    again = commands.index((0x15, 100, 26, "0"))
    assert wait < again < hit
    assert all(command in start for command in changes)
    branch = [(9, 5), (0x0A, 9)]                        # The game's own attack skips ours
    for command in start:
        branch += changes.get(command, [command])
    branch += [
        (0x1A, 7, when(THROW_CUT + 1 - THROW_FIRST)), (0x15, 102, 28, "attack1a"),  # Its own clock starts early
        (0x1A, 7, when(THROW_CUT + OVER)), (0x5B, LEFT_WEAPON, 28, "weapon"), (0x2A, LEFT_WEAPON, 0),
        (0x1A, 7, when(THROW_CUT + OVER + 1)), (0x46, 83),
        *commands[wait:hit], AT_FULL_SPEED, *_hits(FIRST | 4, SHAKE, (0x3F, 100), (0x5F, 0)), (0x08, BEHIND),
        *(tuple(29 if value == 26 else value for value in command) for command in commands[again:hit]),
        *_hits(SECOND | 4, SHAKE, (0x3F, 100), (0x5F, 0)), (0x08, 800), (0x43,), (9, 20, 0), (0x0A, 5),
    ]
    return s.build((16 + 4, [(9, 9, BOTH, TWO)]), (s.commands[wait][0], branch), (s.commands[hit][0], step),
                   (s.commands[end][0], [(0x0A, 20)]))


def steps_up(s):
    """What the script of a boomerang or whip gets before the hits: a question, and for a yes only the right hand's hits,
    and then the left hand's strike from close by. The enemies stay in view, so the one attacking comes into it."""
    commands = [(op, *(s.value(*arg) for arg in args)) for _, op, args in s.commands]
    slot, place = ITS_OWN
    assert not any(command[0] in (0x0A, 0x14, 0x15, 0x1E) and command[1:] and command[1] in (*range(29, 44), slot, slot + 1)
                   for command in commands)
    hit, end = commands.index((0x3D,)), commands.index((0x43,)) + 1
    hits = commands[hit:end]
    assert hits.count((0x5D, 5)) == 1 and sorted(hits[-2:]) == [(0x08, 800), (0x43,)]

    def cut(slot, place, first, touch, pictures, swing, sound):
        return [*([(0x1A, 7, _when(first, pictures))] if first else []), (0x15, slot, place, "0"), (0x46, swing),
                (0x1A, 7, _when(first + touch, pictures)), (0x46, sound)]

    rows = [(9, 30, BOTH, STEP), (9, 29), (0x0A, 30), AT_FULL_SPEED]
    rows += [(0x5D, 5 | FIRST) if command == (0x5D, 5) else command for command in hits[:-2]]
    rows += [(0x08, PAUSE), (0x16, 7, 1)]               # Someone attacking from far away isn't drawn next to the enemies
    if any(command[:2] == (0x5B, RIGHT_WEAPON) for command in commands):
        rows.append((0x5C, RIGHT_WEAPON))               # The boomerang is back in the hand
    rows += [(9, 43, BOTH, NO_BOSS), (0x0C, 11), (0x0A, 43)]
    strikes_of = [("01", 2, []), *((kind, 1, items) for kind, (_, *items) in STRIKES.items())]
    rows += [(9, 31, BOTH, THREE)]                      # The last kind is what's left, so nobody asks for it
    rows += [(9, label, BOTH, float(item)) for label, (*_, items) in enumerate(strikes_of[:-1], 31) for item in items]
    for label, (kind, blows, _) in [*enumerate(strikes_of, 31)][::-1]:
        _, _, step, swing, sound, touch, *_ = STRIKES[kind][0]
        ours, trails = f"chara/{FOLDER}/left{kind}{'t' * (blows - 1)}.chr", [f"chara/{FOLDER}/two{kind}{n}.chr" for n in "fe"[:blows]]
        *_, pictures = strikes(blows)
        near, there = (round((value / 1000 if isinstance(value, int) else value) * (FIRST_LENGTH - 2) / (pictures - 2), 3)
                       for value in step[:2])
        rows += [(0x0A, label), (0x12, ours), *((0x12, trail) for trail in trails), (0x13,),
                 *((0x14, slot + n, trail) for n, trail in enumerate(trails)), (0x21, 7, ours),
                 (0x03, 7, "skill"), (0x05, near, there, step[2]), *cut(slot, place, 0, touch, pictures, swing, sound), (9, 40)]
    _, places, pictures = strikes(2)
    return [*rows, (0x0A, 40), *_hits(SECOND, SHAKE), (9, 41, BOTH, THREE), (9, 42), (0x0A, 41),
            *cut(slot + 1, place + 1, places[1], SWORD[6], pictures, *SWORD[3:5]), *_hits(THIRD, SHAKE),
            (0x0A, 42), (0x43,), (0x1A, 7), (9, 20, 0), (0x0A, 29)], s.commands[hit][0], s.commands[end][0]


def lashes(old):
    s = _Script(old)
    rows, hit, end = steps_up(s)
    return s.build((hit, rows), (end, [(0x0A, 20)]))


def _code(rom, mod):
    """The question whether an attack hits someone with both hands, and the way to start the hits of only one hand"""
    ovs = rom.loadArm9Overlays()
    data, base = bytearray(ovs[25].data), ovs[25].ramAddress
    at, places = CODE, {}

    def add(name, text):
        nonlocal at
        code = mod.asm(text, at)
        assert at + len(code) <= CODE_END
        place = at - base
        data[place:place + len(code)] = code
        places[name] = at
        at += len(code)

    def patch(place, was, text):
        code = mod.asm(text, place)
        assert data[place - base:place - base + 4].hex() == was
        data[place - base:place - base + len(code)] = code

    assert data[CODE - base:CODE - base + 4].hex() == CODE_WAS
    # r0: the attack as the battle worked it out. How many hits the one attacking has with both hands, 0 for one; r1: them
    add("times", "push {r4,lr}; ldr r0,[r0,#0x10]; cmp r0,#0; beq no; ldrh r4,[r0,#0x20]; bl 0x0200f398; cmp r0,#0; beq no; "
        "mov r1,r4; bl 0x0200ff2c; cmp r0,#0; beq no; ldr r4,[r0,#0x150]; mov r0,r4; bl 0x020850e0; mov r1,r4; no: pop {r4,pc}")
    # r0: the attack, r1: the number of a hit. Which blow does it belong to, from 0 on? It goes by how many of the hits on
    # the same one came before: the main hand's come first, and it never has a Falcon blade here.
    add("blow", "push {r3-r9,lr}; mov r7,r0; mov r8,r1; mov r4,#0; mov r5,#0; mov r9,#0; bl 0x021600f8; cmp r0,#0; beq end; "
        "bl 0x0215ffa0; mov r6,r0; "
        "next: mov r0,r7; mov r1,r5; bl 0x021600f8; cmp r0,#0; beq all; bl 0x0215ffa0; cmp r0,r6; bne other; "
        "add r4,r4,#1; cmp r5,r8; addlo r9,r9,#1; other: add r5,r5,#1; b next; "
        f"all: mov r0,r7; bl {places['times']}; mul r1,r9,r0; mov r0,#0; "
        "less: subs r1,r1,r4; addhs r0,r0,#1; bhs less; end: pop {r3-r9,pc}")
    # r4: the attack, r5: the question with its number, see TWO. r7 becomes the blow it takes for a yes.
    add("both", f"mov r0,r4; bl {places['times']}; cmp r0,#0; beq no; add r1,r1,#0x200; ldrh r0,[r1,#0xac]; "
        "ldrh r2,[r1,#0xcc]; ldr r7,[r5,#0xc]; lsr r7,r7,#12; cmp r7,#0x4a00; blo blows; "
        "sub r2,r2,r7; cmp r2,#100; blo yes; no: b 0x021e3c20; "
        "blows: cmp r7,#4; beq boss; cmp r7,#3; moveq r7,#1; beq count; sub r3,r2,#0x5000; sub r3,r3,#0xdc; cmp r3,#100; blo count; "  # 20700 to 20799
        "cmp r7,#1; bne count; sub r0,r0,#0x5000; sub r0,r0,#0xdc; cmp r0,#100; blo no; "
        f"count: mov r6,#1; next: ldrb r0,[r4,#9]; cmp r6,r0; bhs no; mov r0,r4; mov r1,r6; bl {places['blow']}; "
        "add r6,r6,#1; cmp r0,r7; blo next; yes: b 0x021e3a64; "                                                 # To the jump
        "boss: mov r0,r4; mov r1,#0; bl 0x021600f8; cmp r0,#0; beq yes; ldrsh r7,[r0,#0xe]; bl 0x0200f398; mov r1,r7; "
        "bl 0x0200fe78; cmp r0,#0; ldrne r0,[r0,#0x148]; cmp r0,#0; beq yes; ldrb r0,[r0,#0x27]; tst r0,#0x10; beq yes; b no")
    # sb: the number of a hit, r5: what the script asked for, fp: the list of hits to show. The numbers of the blows
    # don't wait until the text of the one before is over; the game does the same for whips and boomerangs.
    add("hand", "cmp r4,#1; bne on; ldrh r0,[r5,#0x26]; ands r10,r0,#0xc0; beq on; mov r0,#1; strb r0,[r11,#0x311]; "
        f"ldr r0,[r5]; mov r1,r9; bl {places['blow']}; add r0,r0,#1; cmp r0,r10,lsr #6; bne 0x021ed070; "
        "on: cmp r4,#1; b 0x021eccd4")
    patch(BOTH_AT, BOTH_WAS, f"b {places['both']}")
    patch(HITS, HITS_WAS, f"b {places['hand']}")
    ovs[25].data = bytes(data)
    rom.files[ovs[25].fileID] = ovs[25].save(compress=ovs[25].compressed)
    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(ovs)


# --- Into the game

def repack(pack, updates):
    """A .gp2 whose index is packed, with these files changed. The index is stored as it is in the new one: the word
    at 20 is its size * 8 + how it's packed."""
    count = struct.unpack_from("<H", pack, 4)[0] & 4095
    names_at, data_at = (4 * word for word in struct.unpack_from("<HH", pack, 8))
    size = u32(pack, 20)
    assert size >> 3 == 12 * count
    index = bytearray(decode(pack[24:names_at], 12 * count, size & 7))
    raw, area = u32(pack, 16) & 1 << 28, b""
    entries = archive(pack)[1]
    for number, (name, _) in enumerate(entries):
        a, c = struct.unpack_from("<II", index, 12 * number + 4)
        at = data_at + 4 * (a & 0xFFFFFF)
        part = pack[at:at + (c & 0xFFFFFF)]
        if name in updates:
            # Packed like the game's own, so that reading them needs no more memory than before
            part = updates[name] if raw else struct.pack("<I", len(updates[name]) << 3 | 1) + lz10.compress(updates[name])[4:]
        struct.pack_into("<II", index, 12 * number + 4, a & 0xFF000000 | len(area) // 4, c & 0xFF000000 | len(part))
        area += part + bytes(-len(part) % 4)
    head = bytearray(pack[:24])
    start = 24 + len(index)
    names = pack[names_at:data_at]
    struct.pack_into("<HH", head, 8, start // 4, (start + len(names)) // 4)
    struct.pack_into("<2I", head, 16, u32(pack, 16) & 0xF0000000 | len(area) // 4, 12 * count << 3)
    result = bytes(head) + bytes(index) + names + area
    assert dict(archive(result)[1]) == {**dict(entries), **updates}
    return result


def apply(source, mod):
    ndspy = mod.ndspy
    rom = ndspy.rom.NintendoDSRom.fromFile(str(source))
    pack = bytes(rom.getFileByName(PARTY))             # As it is now: others change their scripts in it too
    party, updates, files = dict(archive(pack)[1]), {}, {}
    for kind in KINDS:
        attacks = _attacks(rom, ndspy, kind, "attack1a", "attack1b")
        assert [len(hero_moves.read(attack)[0][1]) for attack in attacks] == [FIRST_LENGTH, SECOND_LENGTH]
        for blows, name in (2, ""), (3, "t"):
            more = [(attacks[attack == "attack1b"], *pictures) for attack, *pictures in plan(kind, blows)[0]]
            files[f"two{kind}{name}.chr"] = _file(rom, ndspy, movement(attacks[0], CUT, *more))
        files[f"two{kind}e.chr"] = trail(rom, ndspy, KINDS[kind][0])
        files[f"two{kind}f.chr"] = trail(rom, ndspy, KINDS[kind][0][:-2] + "00")
        scripts = ndspy.narc.NARC(party[f"mp02{kind}b.chr"])
        scripts.setFileByName(f"mp02{kind}.bact", script(scripts.getFileByName(f"mp02{kind}.bact"), kind))
        updates[f"mp02{kind}b.chr"] = scripts.save()
    for kind in STRIKES:
        attacks = dict(zip(("attack1a", "attack1b"), _attacks(rom, ndspy, kind, "attack1a", "attack1b")))
        for blows, name in ((1, ""), (2, "t"))[:1 + (kind == "01")]:
            files[f"left{kind}{name}.chr"] = _file(rom, ndspy, movement(attacks["attack1a"], 0, *(
                (attacks[attack], *pictures) for attack, *pictures in strikes(blows)[0])))
    files["two01e.chr"] = trail(rom, ndspy, SWORD[0])
    files["two01f.chr"] = trail(rom, ndspy, SWORD[0][:-2] + "00")
    attack, = _attacks(rom, ndspy, "08", "attack1a")
    throw = movement(attack, THROW_CUT, (attack, THROW_FIRST, THROW_LENGTH - 1))
    files["two08.chr"] = _file(rom, ndspy, throw)
    files["two08w.chr"] = mirrored_flight(party[FLIGHT], ndspy)
    scripts = ndspy.narc.NARC(party["mp0208b.chr"])
    scripts.setFileByName("mp0208.bact", throws(scripts.getFileByName("mp0208.bact")))
    updates["mp0208b.chr"] = scripts.save()
    scripts = ndspy.narc.NARC(party["mp0210b.chr"])
    scripts.setFileByName("mp0210.bact", lashes(scripts.getFileByName("mp0210.bact")))
    updates["mp0210b.chr"] = scripts.save()
    assert max(map(len, updates.values())) <= ROOM
    _code(rom, mod)
    rom.setFileByName(PARTY, repack(pack, updates))
    chara = rom.filenames["data"]["chara"]
    assert not any(name == FOLDER for name, _ in chara.folders)
    chara.folders.append((FOLDER, ndspy.fnt.Folder(files=list(files), firstID=len(rom.files))))
    rom.files += files.values()
    rom.saveToFile(str(source))
    return len(files)
