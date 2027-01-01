"""Build 163: fixes for playing with friends.

1. When somebody goes through a door, the other consoles move that player and their companions. The list for it went from
four places on the stack to six elsewhere, but two places still read the old one, and nobody wrote the player into the
new one. A second character on the list froze the other consoles. The list is on the stack again, now with room for six.
A visitor's own characters 5 and 6 stay at home, but counted as the host's. Now a visitor's console leaves them out.

2. The game keeps two orders, the player's own characters and everyone who is connected. The mod's list of up to six only
has the player's own, but replaced both. So each console worked out the same battle in another order, with other damage.
While friends are connected, everything that asks for everyone gets the game's order again. Alone nothing changes.
Two passives also counted characters 5 and 6 who don't fight then, or who are at home in another world. together.py lets them
count those who are there.
The name bar also shows everyone again, for a visitor with characters 5 and 6 at home too. The same goes for the order
after somebody stays at Patty's, and for who is hidden in a scene or comes along on a ladder: with the host as the player,
a visitor's console took its own characters there.

3. In battle, each console waits until its own characters have their commands. The mod waited for all six rows, so a
visitor's console waited for the host's companions too. Those only get theirs when the visitor is done, so the battle
stood still. While friends are connected, the game's own check runs again.

4. The game sends everything about a character when somebody arrives, but it doesn't know the second vocation. So the
other consoles worked out that character's stats and passives without it. It now goes along with the other vocations, in
a byte that was always zero, and also when it changes at Alltrades or gets a new level.

5. Patty let the host have six characters while friends are connected, but the game's list of everyone only has room for
four. She stops at four together then, like in the original game, until together.py makes it six.

6. Every console works out the battle itself, so everybody needs the same version of the game. Consoles only find worlds
that have the same number as their own. For visits at Pavo's, each build now has its own, so it finds neither the original
game nor other versions. Canvassing for guests keeps the game's number and still works with all of them.

Each place is changed where it is. The instructions that were there have to match first.
"""
import struct

from modifiers import _section

RESIDENT = 0x023D6000       # The part of the mod that's always loaded
OVERLAYS = {"battle": 0, "menu": 2, "church": 3, "status": 4, "field": 17, "results": 23}
CONNECTED = 0x020FEFEC      # Zero without a connection. The game asks the same way (0x0202b7e8).
EVERYONE = 0x020114FC       # The game's own list of everyone: r0 the game, r1 where to, gives the count
MINE = 0x023D53E8           # The mod's list of the player's own characters: r0 the list, r1 the count
SIX = 0x023DBF00            # That list itself

# At a door: the list goes behind everything else on the stack, so what comes after it is 24 bytes further.
DOOR = (
    (0x021C48F4, "sub sp,sp,#0xac", "sub sp,sp,#0xc4"),
    (0x021C4970, "str r0,[sp,#0x90]", "str r0,[sp,#0xac]"),
    (0x021C49C0, "b 0x023d1804", "add r10,sp,#0xac"),
    (0x021C4A34, "b 0x023d1810", "add r0,sp,#0xac"),
    (0x021C4AF0, "add r0,sp,#0x90", "add r0,sp,#0xac"),
    (0x021C4B40, "add r0,sp,#0x90", "add r0,sp,#0xac"),
    (0x021C4BAC, "ldr r0,[sp,#0xd0]", "ldr r0,[sp,#0xe8]"),
    (0x021C4EF4, "ldr r0,[sp,#0xd0]", "ldr r0,[sp,#0xe8]"),
    (0x021C4F80, "add sp,sp,#0xac", "add sp,sp,#0xc4"),
    (0x021C49EC, "b 0x023d181c", "b {next}"),
)

# A host's number is a constant in two places. Now the second one takes what the first one has set, so `visit` can change it.
WORLDS = 0x785, 0x02101648
WORLDS_AT = 0x0202BC98
HOST = 0x0202BC74, "and r4,r4,#0xff; ldr r3,[pc,#0x18]", "ldr r3,[pc,#0x1c]; ldr r3,[r3]"

ROOM, ROOM_END = 0x027CCAA0, 0x027CCC00
CODE = (
    # The flags say "equal" if nobody is connected and the mod's list is there. Nothing else changes.
    ("alone", f"""push {{{{r0}}}}; ldr r0,={CONNECTED}; ldr r0,[r0]; cmp r0,#0; ldreq r0,={SIX}; ldrbeq r0,[r0,#7]
        cmpeq r0,#1; pop {{{{r0}}}}; bx lr; .ltorg"""),
    # The mod's four lists alone, the game's while connected
    ("list", f"push {{{{lr}}}}; bl {{alone}}; pop {{{{lr}}}}; bxeq r12; b {EVERYONE}"),
    ("battle", "ldr r12,=0x023d9880; b {list}; .ltorg"),
    ("spells", "ldr r12,=0x0217dbe0; b {list}; .ltorg"),
    ("divination", "ldr r12,=0x027cce20; b {list}; .ltorg"),
    ("status", "ldr r12,=0x02171060; b {list}; .ltorg"),
    # The same for those who want the list's place and its count
    ("line", f"""push {{{{lr}}}}; bl {{alone}}; pop {{{{lr}}}}; beq {MINE}
        push {{{{r2,lr}}}}; bl 0x0200f398; add r0,r0,#0x5700; add r0,r0,#0x1d; ldrb r1,[r0,#4]; pop {{{{r2,pc}}}}"""),
    # Who tries to find something next? r1 is the place in line.
    ("loot", f"""push {{{{lr}}}}; bl {{alone}}; pop {{{{lr}}}}; ldreq r0,={SIX}; ldrbeq r0,[r0,r1]; bxeq lr
        ldr r0,[sp,#0x28]; b 0x02011528; .ltorg"""),
    # Divination at the church. Alone it uses the list in the church's window.
    ("church", f"push {{{{lr}}}}; bl {{alone}}; pop {{{{lr}}}}; ldrbeq r0,[r10,#0x590]; bxeq lr; b {EVERYONE}"),
    ("church_who", """push {{lr}}; bl {alone}; pop {{lr}}; ldrbne r1,[sp,r8]; addeq r0,r10,r8; ldrbeq r1,[r0,#0x591]
        bx lr"""),
    # At a door: 0 to 3, then 5 and 6 (233 and 234), but not on a visitor's console. The host is player 0.
    ("next", """cmp r4,#3; addne r4,r4,#1; bne 0x021c49f0; ldr r0,[sp,#0x1c]; bl 0x020100b8; cmp r0,#0
        moveq r4,#233; movne r4,#235; b 0x021c49f0"""),
    # Is a command still open? The mod's check alone, the game's while connected (its first instruction, then the rest).
    ("open", "push {{lr}}; bl {alone}; pop {{lr}}; beq 0x023d6e80; push {{r4-r8,lr}}; b 0x0217fb9c"),
    ("open_shown", "push {{lr}}; bl {alone}; pop {{lr}}; beq 0x023d6e00; push {{r3-r11,lr}}; b 0x0217fe34"),
    # Are there characters 5 and 6? Then the mod draws the name bars, with its own list. Not while friends are connected.
    ("extra", "push {{lr}}; bl {alone}; pop {{lr}}; bxne lr; ldr r0,=0x023dfa60; b 0x023d6adc; .ltorg"),
)
# Behind the name bar's code
VOCATION_ROOM, VOCATION_END = 0x027CCD40, 0x027CCDFC
VERSION, WATER = 0x027CCDFC, 0x44510000     # Where version() puts the build's number, and what it adds to it
VOCATION = (
    # Before a character's vocation and level are sent: the second vocation, and the levels of all twelve
    ("vocations", """push {{r0-r4,lr}}; mov r4,r0; bl 0x021cc97c; mov r0,r4; mov r1,#0; bl 0x021cca5c; mov r0,r4
        mov r1,#1; bl 0x021cca5c; pop {{r0-r4,lr}}; push {{r3-r8,lr}}; b 0x021cc734"""),
    # A second vocation was taken (70) or given up (71) at Alltrades. r0 is the window, with the character's ID.
    ("alltrades", """push {{r4,r5,r6,lr}}; mov r4,r0; bl 0x027b6230; mov r5,r0; bl {alone}; beq done; sub r0,r5,#70
        cmp r0,#1; bhi done; ldrb r0,[r4,#0x1f7]; mov r1,#1; mov r2,#1; mov r3,#1; bl 0x021cc730
        done: mov r0,r5; pop {{r4,r5,r6,pc}}"""),
    # Is the party full? r0 is how many there are, with friends. Up to six alone, and four while connected.
    ("full", """push {{lr}}; bl {alone}; pop {{lr}}; ldreq r12,=0x023dbf00; beq 0x023dfba4; cmp r0,#4; bx lr; .ltorg"""),
    # Pavo starts the connection, for a host and for a guest. The build's number goes where the game's has just been set.
    ("visit", f"""push {{{{r4,lr}}}}; bl 0x0202b010; mov r4,r0; ldr r0,={VERSION}; ldr r0,[r0]; bl 0x0202d698; mov r0,r4
        pop {{{{r4,pc}}}}; .ltorg"""),
)
ALLTRADES = 0x027C80D4, "bl 0x027b6230", "bl {alltrades}"
PATTY = 0x023DFBA0, "ldr r12,[pc,#0x20]", "b {full}"
PLACES = (
    # The message with the other vocations, r4 is the character and r5 the ID: the second vocation is in the ID's other
    # half. Then the same on the console that gets it.
    ("field", 0x021CC9B4, """strh r5,[sp,#4]; add r1,r4,#0x900; ldrh r1,[r1,#0x54]; mov ip,#0; strh r1,[sp,#6]
        add r1,sp,#8; b 0x021cc9e4; add r3,ip,#1; add r2,r4,r3; ldrb r2,[r2,#0x186]; strb r2,[r1,ip]; mov ip,r3
        cmp ip,#12; blt 0x021cc9d0""", """ldrb r1,[r4,#0x193]; orr r1,r5,r1,lsl #8; strh r1,[sp,#4]; add r1,r4,#0x900
        ldrh r1,[r1,#0x54]; strh r1,[sp,#6]; mov ip,#12; more: add r2,r4,ip; ldrb r2,[r2,#0x186]; add r1,sp,ip
        strb r2,[r1,#7]; subs ip,ip,#1; bne more; mov r0,r0"""),
    ("field", 0x021CCA08, "ldrh r1,[r1,#4]", "ldrb r1,[r1,#4]"),
    ("field", 0x021CCA28, """ldrh r2,[r4,#2]; add r1,r0,#0x900; mov r3,#0; strh r2,[r1,#0x54]; b 0x021cca50
        add r1,r4,r3; ldrb r2,[r1,#4]; add r3,r3,#1; add r1,r0,r3; strb r2,[r1,#0x186]; cmp r3,#12; blt 0x021cca3c""",
        """ldrb r2,[r4,#1]; strb r2,[r0,#0x193]; ldrh r2,[r4,#2]; add r1,r0,#0x900; strh r2,[r1,#0x54]; mov r3,#12
        more: add r1,r4,r3; ldrb r2,[r1,#3]; add r1,r0,r3; strb r2,[r1,#0x186]; subs r3,r3,#1; bne more"""),
    ("field", 0x021CC730, "push {{r3-r8,lr}}", "b {vocations}"),
    ("field", 0x021C35E4, "bl 0x0202b010", "bl {visit}"),       # Pavo invites friends
    ("field", 0x021C36E8, "bl 0x0202b010", "bl {visit}"),       # Pavo looks for other worlds
    ("battle", 0x0215EA20, "bl 0x023d9880", "bl {battle}"),     # The order of the fighters
    ("battle", 0x0217FB98, "b 0x023d6e80", "b {open}"),         # Commands that are still open
    ("battle", 0x0217FE30, "b 0x023d6e00", "b {open_shown}"),
    # Spells and items in the menu, then Divination there and at the church
    ("menu", 0x02157B10, "bl 0x0217dbe0", "bl {spells}"),
    ("menu", 0x02158050, "bl 0x0217dbe0", "bl {spells}"),
    ("menu", 0x021595B0, "bl 0x0217dbe0", "bl {spells}"),
    ("menu", 0x02158708, "bl 0x027cce20", "bl {divination}"),
    ("church", 0x0215A630, "ldrb r7,[r10,#0x590]; ldr r4,[r10,#0x7c]; mov r8,#0; b 0x0215a6d0" + "; mov r0,r0" * 4,
        "ldr r4,[r10,#0x7c]; mov r0,r6; add r1,sp,#0; bl {church}; mov r7,r0" + "; mov r0,r0" * 3),
    ("church", 0x0215A658, "add r0,r10,r8; ldrb r1,[r0,#0x591]", "bl {church_who}; mov r0,r0"),
    # Attributes: who's there, then the same list again on the other pages
    ("menu", 0x021743D0, "ldrb r0,[r6,#7]; cmp r0,#1", "bl {alone}; mov r0,r0"),
    ("status", 0x0215F7B8, "bl 0x02171060", "bl {status}"),
    ("status", 0x0215FA74, "bl 0x02171060", "bl {status}"),
    ("status", 0x0215FE2C, "bl 0x02171060", "bl {status}"),
    ("status", 0x02162BAC, "bl 0x02171060", "bl {status}"),
    ("status", 0x02162E0C, "bl 0x02171060", "bl {status}"),
    # A spell or an item for a friend's character: the menu waits for the answer of their console. The mod keeps the six
    # targets in a bigger list (0x0217e9e0), but the answer still went to the game's own one: "But nothing happens."
    ("menu", 0x0217DCB4, ".word 0x0217e9e0", ".word 0x0217e9e0"),
    ("menu", 0x0216C2E4, """add r0,r4,#0xcd0; add r6,r4,#0xe8; add r5,r0,#0x1000; add r0,r4,#0x1000
        add lr,r6,#0x1c00""", "add r0,pc,#0x12400; add r0,r0,#0x2f4; add r5,r0,#0xc; add lr,r0,#0x30; mov r0,r0"),
    ("menu", 0x0216C328, "add r0,r4,r7; add r0,r0,#0x1c00; ldrsb r9,[r0,#0xcc]", "ldr r0,[sp,#8]; add r0,r0,r7; ldrsb r9,[r0,#4]"),
    ("menu", 0x0216C390, "ldrb r0,[r0,#0xccb]", "ldrb r0,[r0,#3]"),
    ("menu", 0x0216C3B0, "add r0,r4,#0x1000", "ldr r0,[sp,#8]"),
    ("menu", 0x0216C3CC, "ldrb r2,[r0,#0xccb]", "ldrb r2,[r0,#3]"),
    # After a battle: who fought and who's still standing, who picks up the loot, and who tries to find something
    ("results", 0x021F26E4, f"bl {MINE}", "bl {line}"),
    ("results", 0x021F4E98, f"bl {MINE}", "bl {line}"),
    ("results", 0x021F2AE4, f"bl {MINE}", "bl {line}"),
    ("results", 0x021F462C, "mov r0,#0x2300000; add r0,r0,#0xdb000; add r0,r0,#0xf00; ldrb r5,[r0,r1]",
        "bl {loot}; mov r5,r0; mov r0,r0; mov r0,r0"),
)
EXTRA = 0x023D6AD8, "ldr r0,[pc,#0x14]", "b {extra}"
# The mod's own code asks whether its list is there, and otherwise does what the game did. That's also right while connected.
LEAVES = 0x023DAB84, "ldrb r1,[r0,#7]; cmp r1,#1", "bl {alone}; mov r0,r0"      # The order after somebody stays at Patty's
SCENE = 0x023D51A8, "ldrb r0,[r5,#7]; cmp r0,#1", "bl {alone}; mov r0,r0"       # A player and their companions, hidden or shown
LADDERS = tuple((at, f"ldrb r0,[{r},#7]; cmp r0,#1", "bl {alone}; mov r0,r0")   # They come along on a ladder
    for at, r in ((0x023D5938, "r1"), (0x023D5B24, "r7")))
SCENES = 0x023D5000         # The part of the mod with those three
# Two of the passives look through all six: who gets a Priest's second heal, and if there's a Paladin. Characters 5 and 6
# don't fight while friends are connected, and a visitor's own ones aren't even there.
PASSIVES = ((0x027B17E4, "sub r0,r6,#0xe9; cmp r0,#1; bhi 0x027b1818", "bl {alone}; bne 0x027b1818; mov r0,r0"),
            (0x027B4480, "sub r0,r4,#0xe9; cmp r0,#1; bhi 0x027b4500", "bl {alone}; bne 0x027b4500; mov r0,r0"))


def apply(source, mod):
    asm, rom = mod.asm, mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    ovs, arm9 = rom.loadArm9Overlays(), bytearray(rom.arm9)
    names, base = {}, mod.AUTOLOAD7_BASE142 - mod._al7_file_off(arm9)[0]
    for room, end, texts in ((ROOM, ROOM_END, CODE), (VOCATION_ROOM, VOCATION_END, VOCATION)):
        code = b""
        for name, text in texts:
            names[name] = room + len(code)
            code += asm(text.format(**names), names[name])
        assert room + len(code) <= end, hex(room + len(code))
        mod._patch_buf142(arm9, base, room, bytes(len(code)), code, "multiplayer")
    resident, scenes = (start - _section(arm9, start) for start in (RESIDENT, SCENES))
    for start, (at, old, new) in ((resident, EXTRA), (resident, PATTY), (resident, LEAVES), (scenes, SCENE),
                                  *((scenes, edit) for edit in LADDERS), *((base, edit) for edit in PASSIVES),
                                  (base, ALLTRADES)):
        mod._patch_buf142(arm9, start, at, asm(old, at), asm(new.format(**names), at), "multiplayer")
    at, old, new = HOST
    mod._patch_buf142(arm9, 0x02000000, at, asm(old, at), asm(new, at), "multiplayer")
    mod._patch_buf142(arm9, 0x02000000, WORLDS_AT, *(struct.pack("<I", number) for number in WORLDS), "multiplayer")
    rom.arm9 = bytes(arm9)

    parts = {name: bytearray(ovs[number].data) for name, number in OVERLAYS.items()}
    for where, at, old, new in [("field", *edit) for edit in DOOR] + list(PLACES):
        old, new = asm(old.format(), at), asm(new.format(**names), at)
        assert len(old) == len(new), hex(at)
        mod._patch_buf142(parts[where], ovs[OVERLAYS[where]].ramAddress, at, old, new, f"multiplayer {where}")
    for name, number in OVERLAYS.items():
        ovs[number].data = bytes(parts[name])
        rom.files[ovs[number].fileID] = ovs[number].save(compress=ovs[number].compressed)
    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(ovs)
    rom.saveToFile(str(source))
    return names["line"]        # The list of everyone, for rebalance.py and boss_brain.py


def version(source, mod, number=None):
    """The number of this build's worlds. Only consoles with the same one find each other at Pavo's."""
    rom = mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    arm9 = bytearray(rom.arm9)
    at = mod._al7_file_off(arm9)[0] + VERSION - mod.AUTOLOAD7_BASE142
    if number is not None:
        struct.pack_into("<I", arm9, at, WATER + number & 0xFFFFFFFF)
        rom.arm9 = bytes(arm9)
        rom.saveToFile(str(source))
    return struct.unpack_from("<I", arm9, at)[0] - WATER & 0xFFFFFFFF
