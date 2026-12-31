"""Build 160: a visitor's save keeps characters 5 and 6, and loads properly.

Pavo leaves a visitor's companions at home. While visiting, the mod's list of up to six only has the visitor, with the
number they have in the other world (1 to 3). The mod's part of the save was written after that list, so saving at a church
in somebody else's world went wrong in two ways:

- Characters 5 and 6 were taken out of the save, and out of its second copy too.
- The number stayed in the save. At home number 1 to 3 is a companion and the leader is 0. After loading that save, the
  wrong character was in front and nobody could move.

Now the list in a visitor's save has the leader as 0, and characters 5 and 6 if they exist. The rest of the save follows
that list, as it does at home. When a save has one character and that one isn't 0, it's from such a visit, so loading
it makes that 0. That's for saves from before this build. Characters 5 and 6 can't be brought back there.
"""
from modifiers import _section

LIST_SAVED = 0x023DA044     # In the mod's save step (history/party6_save.py): r4 its part of the save, r5 the list of six
LIST_LOADED = 0x023DA41C    # And where that list comes back from the save: r1 the list in the save
COPY = 0x02001A40
MEMBERS = 0x023DFA60        # Characters 5 and 6 (233 and 234) in memory, 0 if there's nobody
ROOM, ROOM_END = 0x023DCD40, 0x023DCE00
LOAD = f"""
    ldrb r3,[r1,#6]
    cmp r3,#1
    moveq r3,#0
    strbeq r3,[r1]
    b {COPY}
"""
# After the copy, the save looks into its own list (r5). Nothing changes for whoever isn't visiting (0x0202c550).
SAVE = f"""
    push {{r6,lr}}
    bl {COPY}
    add r5,r4,#8
    bl 0x0202ae28
    bl 0x0202c550
    cmp r0,#0
    popeq {{r6,pc}}
    ldrb r6,[r5,#6]
    cmp r6,#1
    moveq r0,#0
    strbeq r0,[r5]
    ldr r2,={MEMBERS}
    mov r1,#233
  member:
    ldr r0,[r2],#4
    cmp r0,#0
    beq next
    mov r3,#0
  look:
    cmp r3,r6
    bhs add
    ldrb r0,[r5,r3]
    cmp r0,r1
    beq next
    add r3,r3,#1
    b look
  add:
    cmp r6,#6
    strblo r1,[r5,r6]
    addlo r6,r6,#1
  next:
    add r1,r1,#1
    cmp r1,#235
    blo member
    strb r6,[r5,#6]
    pop {{r6,pc}}
    .ltorg
"""


def apply(source, mod):
    rom = mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    arm9 = bytearray(rom.arm9)
    base = 0x023D6000 - _section(arm9, 0x023D6000)
    at = ROOM
    for place, text in ((LIST_SAVED, SAVE), (LIST_LOADED, LOAD)):
        code = mod.asm(text, at)
        assert at + len(code) <= ROOM_END, hex(at + len(code))
        mod._patch_buf142(arm9, base, at, bytes(len(code)), code, "guest save")
        mod._patch_buf142(arm9, base, place, mod.asm(f"bl {COPY}", place), mod.asm(f"bl {at}", place), "guest save")
        at += len(code)
    rom.arm9 = bytes(arm9)
    rom.saveToFile(str(source))
