"""Build 161: the Vocations page of the Modifiers menu, with two rows for the player's own game.

All Vocations is on Always to begin with, like the mod always had it. Story makes Gladiator, Armamentalist, Paladin,
Sage, Luminary and Ranger appear once their quest is done, like in the original game. That goes for the main vocation and
the second one, they use the same list. The game checks each quest when it makes the list. The mod's first build answered
yes for all six, see history/build_mod.py. Now it's the row's answer. A vocation that somebody already uses stays in the
list without its quest, so nobody is locked out.

Second Vocation is on Always to begin with: the Hero has Jack's Knack from the start, since Build 61, see
history/build_v61.py. With Story that starts when Jack changes vocations at Alltrades Abbey, see knack in
native/modifiers147.c.

In Build 162 both are on Story to begin with in Reimagined. Its menu has the two answers in other places."""
import modifiers
from quest_markers import connect, translator

FIELD, BASE = 3, 0x021536E0                 # The overlay with Alltrades Abbey and Jack's Knack
KNACK = 0x0209ACB4                          # Where the Hero has Jack's Knack, in the game's check for a skill
ASKS = 0x021560B0
START, END = 0x02183F2C, 0x02184030         # Nothing in the overlay uses this part

# r1 is someone's main vocation, r2 the second one, r3 the level in this one and r12 how many revocations it has had,
# which puts the level back to 1. r6 is how this one looks as a second vocation.
USES = """
    add r3,r3,r12
    cmp r1,r8
    cmpne r2,r6
    moveq r3,#2
    cmp r3,#1"""
# The game wants to know if a vocation (r8) is in the list
LISTED = f"""
    push {{r4-r6,lr}}
    bl 0x0206dfc0                 @ Is its quest done?
    cmp r0,#0
    bne done
    bl ALL_VOCATIONS              @ Does the player want them all?
    cmp r0,#0
    bne done
    add r6,r8,#0xd0
    bl 0x023d53e8                 @ Who's in the party, and how many
    mov r4,r0
    add r5,r0,r1
  party:
    cmp r4,r5
    beq inn
    bl 0x0200f398
    ldrb r1,[r4],#1
    bl 0x0200fe00
    cmp r0,#0
    beq party
    ldr r1,[r0,#0x1c4]            @ Not a visitor in multiplayer
    cmp r1,#0
    bne party
    ldr r0,[r0,#0x150]
    ldr r1,[r0,#0x950]
    ldrb r2,[r0,#0x193]
    add r0,r0,r8
    ldrb r12,[r0,#0x186]
    add r0,r0,r8
    ldrb r3,[r0,#0x16c]{USES}
    bls party
    b found
  inn:
    bl 0x0200f398
    bl 0x02010838
    add r1,r0,#0x2000
    ldrb r4,[r1,#0xc8c]           @ How many are waiting at Patty's
    add r0,r0,#0xf80
  waiting:
    subs r4,r4,#1
    movmi r0,#0
    bmi done
    ldr r1,[r0,#0x50]
    ldrh r2,[r0,#0x56]
    sub r2,r2,#0x7900
    add r5,r0,r8
    ldrb r12,[r5,#0xf]
    ldrb r3,[r5,#2]{USES}
    add r0,r0,#0x23c              @ The next one
    bls waiting
  found:
    mov r0,#1
  done:
    pop {{r4-r6,pc}}
"""


def apply(source, zig, work, mod, written, language):
    before = written
    written = modifiers.apply(source, zig, work, mod, 161, before, translator(before["texts"], language))
    written["texts"] = before["texts"]
    written = connect(source, mod, written, before)
    ask(source, mod, written)
    return written


def ask(source, mod, written, earlier=None):
    """The game's two questions go to the menu's answers. `earlier` is what the menu before this one wrote."""
    def listed(menu):
        return mod.asm(LISTED.replace("ALL_VOCATIONS", str(menu["vocations"][0])), START)

    def knack(menu):
        return mod.asm(f"bls {menu['vocations'][1]}", KNACK)

    rom = mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    arm9, ovs = bytearray(rom.arm9), rom.loadArm9Overlays()
    data, code = bytearray(ovs[FIELD].data), listed(written)
    assert ovs[FIELD].ramAddress == BASE and len(code) <= END - START
    mod._patch_buf142(data, BASE, START, listed(earlier) if earlier else bytes(len(code)), code, "vocation quests")
    if not earlier:
        mod._patch_buf142(data, BASE, ASKS, mod.asm("mov r0,#1", ASKS), mod.asm(f"bl {START}", ASKS), "list of vocations")
    mod._patch_buf142(arm9, 0x02000000, KNACK, knack(earlier) if earlier else mod.asm("movls r0,#1", KNACK), knack(written), "Jack's Knack")
    ovs[FIELD].data = bytes(data)
    rom.files[ovs[FIELD].fileID] = ovs[FIELD].save(compress=ovs[FIELD].compressed)
    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(ovs)
    rom.arm9 = bytes(arm9)
    rom.saveToFile(str(source))
