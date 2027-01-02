"""Build 183, Rebal.+ and Reimagined: two whips, and two claws. Claws don't go together with other weapons any more.

Two whips are for the vocations with their own skill for them, like two swords for a Minstrel. The first lash is the game's own one.
Then the feet change sides, and the left hand does the same in a mirror, with its own whip. At the enemies, its white streak and its
hits go from right to left. A whip's model shows from both sides, so the game can draw it in a mirror by itself.

Two claws already have a movement, which dual_others.py made for claws with a knife or hammer. What's new is that the left hand
shows the second ones, turned around like the game does it with a copy of the first ones. What they do is in native/whips_and_claws.c."""
import os
import struct
import subprocess

from ndspy import fnt

import boomerang_throws
import dual_others
import hero_moves
import off_hand
import one_hit
import two_weapons
from battle_popup import _table
from dual_others import BOTH, FIRST, HIP, HOP, MIDDLE, OVER, PARTY, SECOND, TWO
from formats import archive
from modifiers import _section
from rebalance import expand

CODE, END = 0x026F6C00, 0x026F7000          # What abilities.py leaves of its first part, before thief.py
API = "fits match deadly often split left other_hand item clean".split()
# kinds[] of two_weapons156.c from the whips to the wands: the vocations with a skill for them, the ones that can use two, and the
# skill for 100 points
MINSTREL, ARMAMENTALIST, LUMINARY = 1 << 6, 1 << 8, 1 << 11
WHIPS, WHIP = MINSTREL | ARMAMENTALIST | LUMINARY, 4
KINDS = struct.pack("<HHBxHHBx", WHIPS, 0, 97, 1 << 2 | 1 << 3 | 1 << 10, 1 << 2 | 1 << 10, 64)
LEARNED = 0x02083B10                        # If someone has a skill
REACH = 0x021E8EA0                          # How often an attack hits, overlay 24
OTHER_HAND, COMMANDS = 0x68, 0x021EF538     # A command that no script uses, and the list of them in overlay 25
CLAWS = 20800                               # Their numbers, and the hundred from there on

PACK, SCRIPT = "mp0210b.chr", "mp0210.bact"
FOLDER, MOVEMENT, STREAK = "whips", "two10.chr", "eb0900"   # In data/chara, like boomerang_throws.py's
WHIPS_FROM = 20300.0                        # A question of dual_others.py: is the second weapon one of the hundred from there on?
SOUND = 5.5                                 # The picture with the sound of the lash, in the game at 0.3 of the movement
SWING, HIT, BEHIND = 82, 86, 450            # Two sounds, and how much later the second one's hits come
MIRROR, MIRROR_ON = dual_others.ITS_OWN     # The place of the second streak, and what it is drawn on


def _build(zig, work, source, names, show):
    folder = work / "whips_and_claws"
    folder.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env.setdefault("ZIG_GLOBAL_CACHE_DIR", str(work / "zig-global"))
    env.setdefault("ZIG_LOCAL_CACHE_DIR", str(work / "zig-local"))

    def run(*args):
        subprocess.run([str(zig), *map(str, args)], check=True, env=env)

    run("cc", "-target", "thumb-freestanding-eabi", "-mcpu=arm946e_s", "-mthumb", "-Oz", "-fno-builtin",
        "-ffreestanding", "-fno-stack-protector", "-fno-unwind-tables", "-fno-asynchronous-unwind-tables",
        "-fno-jump-tables", "-Wall", "-Wextra", "-Werror", "-c", source, "-o", folder / "both.o")
    (folder / "both.ld").write_text("".join(f"{name} = {address:#x};\n" for name, address in names.items()) + f"""SECTIONS {{
  . = {CODE:#x}; .text : {{ KEEP(*(.start)) *(.text .text.*) *(.rodata .rodata.*) *(.data .data.*) *(.bss .bss.*) . = ALIGN(4); }}
  . = {show:#x}; .show : {{ *(.show) . = ALIGN(4); }}
  /DISCARD/ : {{ *(.ARM.*) *(.comment) *(.note*) *(.eh_frame*) }}
}}
""", encoding="utf-8")
    run("ld.lld", "-T", folder / "both.ld", folder / "both.o", "-o", folder / "both.elf")
    parts = []
    for name in ("text", "show"):
        run("objcopy", "-O", "binary", f"--only-section=.{name}", folder / "both.elf", folder / f"{name}.bin")
        parts.append((folder / f"{name}.bin").read_bytes())
    return *parts, {name: address & ~1 for name, address in zip(API, struct.unpack_from(f"<{len(API)}I", parts[0]))}   # Thumb


# --- How two whips look

def movement(attack):
    """The whip's attack, then the same one in a mirror. It goes over from one to the other in OVER pictures while the feet change
    sides. In dual_others.movement() the last pictures go back again, but here the left hand's whip is on its way until the end."""
    joints = hero_moves.read(attack)
    assert joints[HIP][0][0] is not None and all(joints[joint][0][0] is None for joint in MIDDLE)
    length = len(joints[0][1])
    right = [[([0, 0, 0] if joint in MIDDLE else places[n], turns[n]) for joint, (places, turns) in enumerate(joints)]
             for n in range(length)]
    result = right + [dual_others._between(right[-1], dual_others._mirrored(picture), dual_others._soft(n, 0, OVER))
                      for n, picture in enumerate(right, 1)]
    for frame, height in enumerate(HOP, length):
        (x, y, z), turn = result[frame][HIP]
        result[frame][HIP] = [x, y + height, z], turn
    return [([picture[joint][0] for picture in result], [picture[joint][1] for picture in result]) for joint in range(len(joints))]


def script(old, length):
    """The whip's script with another branch for two of them. `length` is how many pictures one attack has."""
    s = dual_others._Script(old)
    commands = [(op, *(s.value(*arg) for arg in args)) for _, op, args in s.commands]
    assert s.rows(commands) == old[16:s.end]                # Nothing gets lost on the way
    assert not any(command[0] == OTHER_HAND or command[0] == 0x0A and command[1] in (5, 8, 9) for command in commands)
    ours, own, mirror = f"chara/{FOLDER}/{MOVEMENT}", "chara/mp0210be.chr", f"chara/{FOLDER}/{STREAK}.chr"

    def wait(picture):
        return 0x1A, 7, dual_others._when(picture, 2 * length)

    def hand(number, start=0):
        return OTHER_HAND, number, start

    def between(first, last):
        return commands[commands.index(first):commands.index(last)]

    load = between((0x12, own), (0x49,))
    for was, rows in ((0x12, own), [(0x12, ours), (0x12, mirror)]), ((0x21, 7, own), [(0x21, 7, ours), (0x14, MIRROR, mirror)]):
        at = load.index(was)
        load[at:at + 1] = rows
    view = between((0x3A, 0), (0x03, 7, "attack1a"))
    streak = between((0x0C, 9), (9, 30, BOTH, dual_others.STEP))
    start, = (n for n, command in enumerate(streak) if command[0] == 0x15)
    assert streak[-2:] == [(0x08, 100), (0x46, HIT)]
    _, slot, on, *_ = streak[start]
    again = [(0x15, MIRROR, MIRROR_ON, *streak[start][3:]),
             *(tuple(MIRROR_ON if value == on else value for value in command) for command in streak[start + 1:])]
    shake, = {command[1:] for command in between((0x72, 1), (0x08, 400)) if command[0] == 0x50}
    first, second = FIRST | 4, SECOND | 4 | boomerang_throws.BACKWARDS
    branch = [
        (9, 8, BOTH, TWO), (9, 5), (0x0A, 8), (9, 9, BOTH, WHIPS_FROM), (9, 5),
        (0x0A, 9), *load, hand(0), (0x49,), (0x4A,), hand(1), (0x49,), (0x4A,), hand(0), *view,
        (0x03, 7, "skill"), (0x4B,), wait(SOUND), (0x46, SWING), wait(length - 1), (0x5E,),
        # Each whip only moves while its hand does. Until the left arm is where that one's movement starts, it has the normal one.
        hand(1, length), wait(length + OVER - 1), (0x4B,), hand(1, length), wait(length + SOUND), (0x46, SWING),
        (0x1A, 7), (0x5E,), hand(0), *streak, dual_others.AT_FULL_SPEED,
        *dual_others._hits(first, shake, (0x3F, 100), (0x5F, 0)), (0x08, BEHIND), *again,
        *dual_others._hits(second, shake, (0x3F, 100), (0x5F, 0)), (0x08, 800), (0x43,), (9, 20, 0),
        (0x0A, 5),
    ]
    new = commands[:1] + branch + commands[1:]
    place = s.commands[0][0]
    code = s.rows(new)
    code += b"\xff" * (-(place + len(code)) % 16)
    data = struct.pack("<4I", len(new), place + len(code), len(s.text), len(s.offsets)) + code + bytes(s.text)
    return data + bytes(-len(data) % 16)


def _looks(rom, ndspy):
    """The script, the movement and the streak"""
    pack = bytes(rom.getFileByName(PARTY))
    scripts = ndspy.narc.NARC(dict(archive(pack)[1])[PACK])
    attack, = dual_others._attacks(rom, ndspy, "10", "attack1a")
    scripts.setFileByName(SCRIPT, script(scripts.getFileByName(SCRIPT), len(hero_moves.read(attack)[0][1])))
    update = scripts.save()
    assert len(update) <= dual_others.ROOM, len(update)
    rom.setFileByName(PARTY, dual_others.repack(pack, {PACK: update}))
    files = {MOVEMENT: dual_others._file(rom, ndspy, movement(attack)), f"{STREAK}.chr": boomerang_throws.streak(rom, ndspy, STREAK)}
    chara = rom.filenames["data"]["chara"]
    assert not any(name == FOLDER for name, _ in chara.folders)
    chara.folders.append((FOLDER, fnt.Folder(files=list(files), firstID=len(rom.files))))
    rom.files += files.values()


# --- The code

def apply(source, zig, work, mod):
    asm, rom = mod.asm, mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    _looks(rom, mod.ndspy)
    arm9, ovs = bytearray(rom.arm9), rom.loadArm9Overlays()
    screen, pictures = bytes(ovs[two_weapons.SCREEN].data), two_weapons._art()

    def place(at):
        part, = (start for start, length, _ in _table(arm9)[2] if start <= at < start + length)
        return at - part + _section(arm9, part)

    def word(at):
        return struct.unpack_from("<I", arm9, place(at))[0]

    def half(at):
        return struct.unpack_from("<H", arm9, place(at))[0]

    def jump(value, at):
        return at + 8 + ((value & 0xFFFFFF ^ 0x800000) - 0x800000) * 4

    def calls(at, count):
        """Where the first calls of a Thumb function go"""
        found = []
        while len(found) < count:
            high, low = half(at), half(at + 2)
            if high >> 11 == 0x1E and low >> 11 == 0x1F:
                found.append(at + 4 + (((high & 0x7FF) << 12 | (low & 0x7FF) << 1) ^ 0x400000) - 0x400000)
                at += 2
            at += 2
        return found

    action = bytearray(ovs[24].data)
    # both() asks for the kind of the second weapon and then whether it fits. second() starts with the other steps behind a hit's damage.
    listed = struct.unpack_from("<16I", screen, screen.index(pictures) + len(pictures))
    both, second = (listed[off_hand.LIST[name]] for name in ("both", "second"))
    kind, fits = calls(both - 1, 2)
    at = next(at for at in range(second - 1, second + 15, 2) if half(at) >> 11 == 9)        # ldr from behind the function
    damage = word((at + 4 & ~3) + 4 * (half(at) & 255))
    assert damage & 1 and half(at + 4) == 0x4780 | (half(at) >> 8 & 7) << 3                 # blx to it
    own = word(off_hand.CODE + 8)
    kinds = bytes(arm9).index(KINDS)
    table, = (start + kinds - _section(arm9, start) for start, length, _ in _table(arm9)[2]
              if _section(arm9, start) <= kinds < _section(arm9, start) + length)
    assert bytes(arm9).count(KINDS) == 1
    # The last step behind a hit's damage calls one_hit.py's
    last = jump(word(off_hand.HIT), off_hand.HIT)
    first, end = (struct.unpack("<I", asm(text, 0))[0] for text in ("push {r7,lr}", "pop {r7,pc}"))
    while (word(last), word(last + 8)) != (first, end):     # The others go on to the next one with their first b
        last = next(at for at in range(last, last + 32, 4) if word(at) >> 24 == 0xEA)
        last = jump(word(last), last)
    last += 4
    share = one_hit._blx(word(last), last)
    was, = struct.unpack_from("<I", action, REACH - ovs[24].ramAddress)
    step = jump(was, REACH)                                 # Takes what its function needs from r4 and r6
    assert share is not None and was >> 24 == 0xEB and word(step) == struct.unpack("<I", asm("push {r3,lr}", 0))[0]
    reach = one_hit._blx(word(step + 12), step + 12)
    assert reach is not None

    show = ovs[25]
    assert show.bssSize == 0
    tail = bytearray(show.data) + bytes(-len(show.data) % 4)
    behind = show.ramAddress + len(tail)
    names = {name: address | 1 for name, address in dict(both=both, kind=kind, reach=reach, damage=damage, own=own, share=share).items()}
    code, more, to = _build(zig, work, mod.NATIVE / "whips_and_claws.c", {**names, "kinds": table - 6 * WHIP}, behind)
    tail += more
    field, person, fight = (bytearray(ovs[number].data) for number in (17, 23, 0))
    data = {24: action, 25: tail, 17: field, 23: person, 0: fight}

    def resident(text):
        nonlocal code
        at = CODE + len(code)
        code += asm(text, at)
        return at

    def shown(text):
        at = show.ramAddress + len(tail)
        tail.extend(asm(text, at))
        return at

    def patch(number, at, old, new):
        mod._patch_buf142(data[number], ovs[number].ramAddress, at, asm(old, at), asm(new, at), "whips and claws")

    def patch_main(at, old, new):
        mod._patch_buf142(arm9, at - place(at), at, old, new, "whips and claws")

    # Which pairs there are
    patch_main(table, KINDS[:4], struct.pack("<HH", WHIPS, WHIPS))
    assert fits % 4 == 0 and half(fits) >> 9 == 0x5A        # It starts with push
    patch_main(fits, bytes(arm9[place(fits):place(fits) + 8]), struct.pack("<HHI", 0x4B00, 0x4718, to["fits"] | 1))     # ldr r3,[pc]; bx r3
    # Dually Deadly for off_hand.c and one_hit.c, and how much each hit does
    for start, stop in (off_hand.CODE, one_hit.CODE), (one_hit.CODE, one_hit.END):
        stop = min(stop, *(part + length for part, length, _ in _table(arm9)[2] if part == start))
        for old, new in (both, "match"), (LEARNED, "deadly"):
            at, = (at for at in range(start, stop, 4) if word(at) == old)
            patch_main(at, struct.pack("<I", old), struct.pack("<I", to[new] | 1))
    patch_main(last, asm(f"blx {share}", last), asm(f"blx {to['split']}", last))
    here = resident(f"push {{r3,lr}}; mov r1,r6; mov r2,r4; blx {to['often']}; pop {{r3,pc}}")
    patch(24, REACH, f"bl {step}", f"bl {here}")

    # The second claws in the left hand: turned around like the copy of the main ones, which isn't drawn then
    claw = f"sub r3,r3,#{CLAWS & 0xFF00}; sub r3,r3,#{CLAWS & 0xFF}; cmp r3,#100"
    here = resident(f"ldrsh r3,[r0,#2]; {claw}; bhs 0x02035a3c; push {{r0,r1,r3,lr}}; ldr r0,[pc,#8]; bl 0x02031244; "
                    f"pop {{r0,r1,r3,lr}}; b 0x02035a3c; .word 0x3244")
    patch(17, 0x0218EEDC, "bl 0x02035a3c", f"bl {here}")
    here = resident(f"ldr r0,[r5,#0x18c]; cmp r7,#0; bxeq lr; ldrsh r3,[r7,#2]; {claw}; biclo r0,r0,#0x20; bx lr")
    patch(17, 0x0218EEE0, "ldr r0,[r5,#0x18c]", f"bl {here}")
    # On the Equip screen shields have another place than claws, so there the second ones are drawn instead of the copy
    here = resident(f"add r3,r7,#0x600; ldrsh r3,[r3,#0xe]; {claw}; addlo r0,r0,#0xac; b 0x02035d54")
    patch(23, 0x021E5824, "bl 0x02035d54", f"bl {here}")
    here = resident(f"ldrsh r3,[r0,#2]; {claw}; bxlo lr; b 0x02035d54")
    patch(23, 0x021E58B4, "bl 0x02035d54", f"bl {here}")

    # The left whip: its size from left to right is negative, so the game draws it in a mirror
    here = resident(f"ldr r12,[pc,#24]; ldr r12,[r12]; cmp r12,#0; ldrne r12,[r1]; rsbne r12,r12,#0; strne r12,[r1]; "
                    f"b 0x020374d4; mov r0,r0; .word {to['left']}")
    patch(0, 0x02160C20, "bl 0x020374d4", f"bl {here}")
    at = COMMANDS + 4 * OTHER_HAND - show.ramAddress
    assert show.ramAddress <= struct.unpack_from("<I", tail, at)[0] < behind
    struct.pack_into("<I", tail, at, to["other_hand"] | 1)
    patch(25, 0x021E6414, "bl 0x02054010", f"blx {to['item']}")
    for places, old, rest, count in (
            ([0x021E6444], "bl 0x027c6b60", "cmp r12,#0; movne r2,#9; bne 0x02072ea4; b 0x027c6b60", 4),    # A Transmog look is the main one's
            ([0x021E659C], "mov r2,#0xc8", "add r2,r12,#0xc8; bx lr", 2),       # What to take away when the attack ends
            ([0x021E6888], "mov r0,#0xc8", "add r0,r12,#0xc8; bx lr", 2),
            ([0x021E695C, 0x021E74B4], "add r1,r1,#0x1c", "add r1,r1,#0x1c; add r1,r1,r12; bx lr", 3)):     # The one in the hand
        here = shown(f"ldr r12,[pc,#{4 * count}]; ldr r12,[r12]; {rest}; .word {to['left']}")
        for at in places:
            patch(25, at, old, f"bl {here}")
    here = shown(f"push {{r0,lr}}; blx {to['clean']}; pop {{r0,lr}}; mov r1,#0xc8; bx lr")
    patch(25, 0x021E96DC, "mov r1,#0xc8", f"bl {here}")

    assert len(code) <= END - CODE, len(code)
    show.ramSize = len(tail)
    assert show.ramAddress + len(tail) <= min(other.ramAddress for other in ovs.values() if other.ramAddress > show.ramAddress)
    for number, changed in data.items():
        ovs[number].data = bytes(changed)
        rom.files[ovs[number].fileID] = ovs[number].save(compress=ovs[number].compressed)
    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(ovs)
    expand(arm9, CODE, code, 0)
    rom.arm9 = bytes(arm9)
    rom.saveToFile(str(source))
    return len(code), END - CODE, len(tail) + show.ramAddress - behind
