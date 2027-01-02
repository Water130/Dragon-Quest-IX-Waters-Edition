"""Build 182: the second of two boomerangs leaves the left hand like the first one leaves the right, and comes from the other side.

Its file starts with the hand drawing back, so its clock has to run along with the left arm. The script of dual_others.py started
it behind the game's own wait for half of the movement, six pictures too late: the boomerang stayed in the air behind the arm,
went back around it, and only then flew off. Now that start comes before the wait. The sound of the second throw has moved with it.

At the enemies, the second one has the first one's white streak in a mirror, so it goes from right to left. Its hits are shown in
that order too. They're worked out before the script begins, so this only changes which one the game shows first.

Everyone in a battle has 21456 bytes for their poses and their script, and the boomerang's has the longest one. So this leaves out
what the branch for two boomerangs loads without using it, the same as the scripts of the other kinds do."""
import struct

from ndspy import fnt

import dual_others
from dual_others import LEFT_WEAPON, OVER, PARTY, SECOND, THROW_CUT, THROW_FIRST, THROW_LENGTH
from formats import archive, u32

PACK, SCRIPT = "mp0208b.chr", "mp0208.bact"
STREAK, FOLDER, NAME = "eb1500", "throw", "eb1500.chr"     # In data/chara: the game only loads from folders it knows
OVERLAY = 25
BEGIN, NEXT = 0x021ECCD0, 0x021ED070                        # Where it takes one of the hits to show them, and goes on to the next
BACKWARDS = 0x100                                           # With the numbers that command 5d already knows
# What a command takes in memory without its text, which comes behind it. Each text is filled up to a multiple of 4.
SIZES = {0x03: 16, 0x05: 16, 0x08: 16, 0x09: 20, 0x0A: 12, 0x0B: 8, 0x0C: 24, 0x10: 8, 0x11: 8, 0x12: 12, 0x13: 8, 0x14: 16,
         0x15: 28, 0x16: 12, 0x1A: 12, 0x21: 16, 0x29: 12, 0x2A: 36, 0x2B: 16, 0x31: 24, 0x32: 24, 0x3D: 8, 0x3E: 8, 0x3F: 12,
         0x43: 8, 0x45: 12, 0x46: 12, 0x4E: 12, 0x4F: 12, 0x50: 12, 0x5B: 16, 0x5C: 12, 0x5D: 12, 0x5F: 12, 0x72: 12}
ROOM = 164                                                  # That many bytes were left with the script of Build 162


def streak(rom, ndspy, effect=STREAK):
    """The white streak in a mirror, with the box around its model. trail() was made for the whips' one, whose joints have no place
    of their own. This one's do, and there it writes a joint's first number over the last one of its place."""
    name = f"{effect}.nsbmd"
    old = ndspy.narc.NARC(bytes(rom.getFileByName(f"data/effect/{effect}.chr"))).getFileByName(name)
    files = ndspy.narc.NARC(dual_others.trail(rom, ndspy, effect))
    data = bytearray(files.getFileByName(name))
    block = u32(data, 16)
    assert data[block:block + 4] == b"MDL0"
    model = block + u32(data, dual_others._entries(data, block + 8)[0])
    joints = model + 0x40
    for entry in dual_others._entries(data, joints):
        at = joints + u32(data, entry)
        flags, = struct.unpack_from("<H", data, at)
        if flags & 11 == 8:                                 # A place and a short turn
            data[at:at + 2] = data[at + 12:at + 14]
            data[at + 12:at + 14] = old[at + 12:at + 14]
    left, width = (struct.unpack_from("<h", data, model + at)[0] for at in (0x2C, 0x32))
    struct.pack_into("<h", data, model + 0x2C, -left - width)
    files.setFileByName(name, bytes(data))
    return files.save()


def size(commands):
    return sum(SIZES[op] + sum(len(value) // 4 * 4 + 4 for value in args if isinstance(value, str)) for op, *args in commands)


def script(old):
    """The boomerang's script with another branch for two of them"""
    s = dual_others._Script(old)
    commands = [(op, *(s.value(*arg) for arg in args)) for _, op, args in s.commands]
    assert s.rows(commands) == old[16:s.end]                # Nothing gets lost on the way
    start, end = commands.index((0x0A, 9)), commands.index((0x0A, 5))
    branch = commands[start:end]

    def once(*rows):
        at, = (n for n in range(len(branch)) if branch[n:n + len(rows)] == [*rows])
        return at

    def when(picture):
        return dual_others._when(picture, THROW_CUT + 1 + THROW_LENGTH - THROW_FIRST)

    # The flight starts where its pictures are the left arm's, and then the game's wait for the first sound
    flight = (0x1A, 7, when(THROW_CUT + 1 - THROW_FIRST)), (0x15, 102, 28, "attack1a")
    at = once((0x1A, 7, 500), (0x46, 83), *flight)
    branch[at:at + 4] = *flight, (0x1A, 7, 500), (0x46, 83)
    # The second sound is as long before the boomerang leaves the hand as the first one is in the game: halfway through the attack
    at = once((0x1A, 7, when(THROW_CUT + OVER + 1)), (0x46, 83))
    assert branch[at - 1] == (0x2A, LEFT_WEAPON, 0)
    branch[at] = 0x1A, 7, when(THROW_CUT + 1 - THROW_FIRST + THROW_LENGTH // 2)

    own, mirror = "chara/mp0208be.chr", f"chara/{FOLDER}/{NAME}"
    del branch[once((0x12, own))]
    branch.insert(once((0x13,)), (0x12, mirror))
    branch.insert(once((0x21, 7, f"chara/{dual_others.FOLDER}/two08.chr")), (0x14, 103, mirror))
    branch[once((0x15, 100, 29, "0"))] = 0x15, 103, 29, "0"
    branch[once((0x5D, 1 | SECOND | 4))] = 0x5D, 1 | SECOND | 4 | BACKWARDS

    new = commands[:start] + branch + commands[end:]
    assert size(new) <= size(commands) + ROOM
    place = s.commands[0][0]
    code = s.rows(new)
    code += b"\xff" * (-(place + len(code)) % 16)
    data = struct.pack("<4I", len(new), place + len(code), len(s.text), len(s.offsets)) + code + bytes(s.text)
    return data + bytes(-len(data) % 16)


def _order(rom, mod):
    """With BACKWARDS, the last hit is shown first. The number of a hit turns around before the game takes it and back behind that,
    so the loop itself goes on as always. It takes 64 bytes behind the overlay, 0x021F02C0 to 0x021F0300."""
    overlays = rom.loadArm9Overlays()
    overlay = overlays[OVERLAY]
    base = overlay.ramAddress
    data = bytearray(overlay.data) + bytes(-len(overlay.data) % 4)
    was = struct.unpack_from("<I", data, BEGIN - base)[0]
    assert was >> 24 == 0xEA and overlay.bssSize == 0       # dual_others.py's way to only one blow's hits
    hand = BEGIN + 8 + 4 * ((was & 0xFFFFFF ^ 0x800000) - 0x800000)
    assert base <= hand < base + len(data)
    # r4: 1 for those who are hit, r5: what the script asked for, sb: the number of the hit, sp+0x10: how many there are
    backwards = f"cmp r4,#1; ldrheq r0,[r5,#0x26]; movne r0,#0; tst r0,#{BACKWARDS}; ldrne r0,[sp,#0x10]; subne sb,r0,sb; "
    begin = base + len(data)
    data += mod.asm(f"{backwards} subne sb,sb,#1; b {hand}", begin)
    following = base + len(data)
    data += mod.asm(f"{backwards} addeq sb,sb,#1; b {NEXT + 4}", following)
    for place, old, new in (BEGIN, f"b {hand}", begin), (NEXT, "add sb,sb,#1", following):
        mod._patch_buf142(data, base, place, mod.asm(old, place), mod.asm(f"b {new}", place), "order of the hits")
    overlay.data, overlay.ramSize = bytes(data), len(data)
    assert base + len(data) <= min(other.ramAddress for other in overlays.values() if other.ramAddress > base)
    rom.files[overlay.fileID] = overlay.save(compress=overlay.compressed)
    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(overlays)


def apply(source, mod):
    ndspy = mod.ndspy
    rom = ndspy.rom.NintendoDSRom.fromFile(str(source))
    pack = bytes(rom.getFileByName(PARTY))
    scripts = ndspy.narc.NARC(dict(archive(pack)[1])[PACK])
    scripts.setFileByName(SCRIPT, script(scripts.getFileByName(SCRIPT)))
    rom.setFileByName(PARTY, dual_others.repack(pack, {PACK: scripts.save()}))
    chara = rom.filenames["data"]["chara"]
    assert not any(name == FOLDER for name, _ in chara.folders)
    chara.folders.append((FOLDER, fnt.Folder(files=[NAME], firstID=len(rom.files))))
    rom.files.append(streak(rom, ndspy))
    _order(rom, mod)
    rom.saveToFile(str(source))
