"""Build 183: in Rebal.+ and Reimagined, a boss no longer hits the wrong character, or itself, when it changes lists in a round.

A boss's list of moves says when it picks them: for the whole round when it begins, or each one at the boss's own turn. In the base
game, all lists of a boss say the same. _smarter() in difficulties.py changed most of them to the boss's own turn, but not the
ones with a fixed order. Six bosses go from such a list to one of the others. If that happened before their last turn, the game
picked the turns after it twice, and the new targets went behind the old ones. Now these six lists pick at the boss's turn too."""
import struct

TABLES = "data/prm/mon_btldata.nat", "water/b/mon_btldata.nat"     # Rebal.+ and Reimagined
LISTS = {643: "Mortamor", 660: "Rhapthorne", 755: "Corvus", 757: "Tyrannosaurus Wrecks", 759: "Greygnarl", 775: "Nokturnus"}
AT, TIME, BEGINNING, TURN, ORDER, FIXED = 0x10, 0x18, 1 << 3, 2 << 3, 0xE0, 3 << 5


def lists(data):
    data, left = bytearray(data), set(LISTS)
    for at in range(4, len(data) - 131, 132):
        number = struct.unpack_from("<H", data, at)[0] & 1023
        if number not in left:
            continue
        if data[at + AT] & (TIME | ORDER) != BEGINNING | FIXED:
            raise ValueError(f"Enemy {number}: expected a fixed order that's picked when the round begins")
        data[at + AT] = data[at + AT] & ~TIME | TURN
        left.discard(number)
    if left:
        raise ValueError(f"Enemies not found: {sorted(left)}")
    return bytes(data)


def apply(source, mod):
    rom = mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    for name in TABLES:
        rom.setFileByName(name, lists(rom.getFileByName(name)))
    rom.saveToFile(str(source))
