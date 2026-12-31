"""Build 156: how the character shows the speeds in a new game.

The character creator's figure can only stand. The slice and the run are the ones with a sword from battles and from
walking around, taken from the player's own copy of the game. That character has fewer joints, but they have the same names
and directions, so their turns fit. The movements go into one file, one after the other: standing, slice, run. In Build 160
the two cuts with two swords, from left_hand.py, have their own one: standing, cuts."""
import struct

import left_hand
from left_hand import STRAIGHT, _on, read, write

FIGURE, PARTY = "data/pack_lv5/chara_pd.gp2", "data/pack_lv5/chara_mp.gp2"
# For each joint of the figure the one it follows. The hands, the feet and the skirt have none.
JOINTS = {0: 0, 1: 1, 2: 2, 3: 3, 4: 4, 5: 5, 8: 6, 9: 7, 12: 8, 13: 9, 14: 10, 15: 11, 17: 12, 18: 13}
HIP = 2
LEGS = (14, 15, 16), (17, 18, 19)
SOLE = (0, -1.5, 1.5), (0, -1.5, -1)        # The front and the back of a shoe, from its joint
TALLER, STEP = 10.822 / 8.992, 0.3          # The figure's hip is higher, and the cuts don't leave their place as much
HEAD, CLOSE = (3, 12), 3.5                  # The joints up to the head, and how far it can go towards the list on the right
RIGHT = 0.957, 0.290                        # Which way that is, x and z: the figure is turned a little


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


def _over(figure):
    """How much too far to the right the head is"""
    turn, at = STRAIGHT, [0, 0, 0]
    for joint in (HIP, *HEAD):
        at = [value + sum(place * turn[3 * n + column] for n, place in enumerate(figure[joint][0] or ())) for column, value in enumerate(at)]
        turn = _on(figure[joint][1], turn)
    return max(0, at[0] * RIGHT[0] + at[2] * RIGHT[1] - CLOSE)


def join(standing, *others, build=156):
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
                picture[HIP] = [x if build == 156 else x * STEP, -_lowest(picture), z * STEP], picture[HIP][1]
                if build > 156:
                    (x, y, z), over = picture[HIP][0], _over(picture)
                    picture[HIP] = [x - over * RIGHT[0], y, z - over * RIGHT[1]], picture[HIP][1]
            for (places, turns), (place, turn) in zip(figure, picture):
                places.append(place)
                turns.append(turn)
    return write(standing, figure)


def files(load, archive, ndspy, build=156):
    """The movements for a female and a male character, then in Build 160 the ones with two swords"""
    figure, party = (dict(archive(load(name))[1]) for name in (FIGURE, PARTY))
    take = lambda name, movement: ndspy.narc.NARC(party[name]).getFileByName(movement + ".nsbca")
    sets = [lambda kind: ((take(f"{kind}p0201n.chr", "attack0a"), True), (take(f"{kind}p0201f.chr", "run"), False))]
    if build > 156:
        cuts = left_hand.movements(ndspy.narc.NARC(load(left_hand.FILE)).getFileByName(left_hand.MOVEMENT))[0]
        sets.append(lambda kind: ((cuts, True),))
    return [join(figure[f"md0201{kind}.nsbca"], *others(kind), build=build) for others in sets for kind in "wm"]
