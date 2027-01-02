"""Build 173: Tactics fits into the menu's memory in every language.

The open windows of the menu share 0x8000 bytes of tiles, each behind the one before. Misc. has two more rows than in the base
game and the page is taller with five and six characters, so in French, Spanish and Italian it ran into the tiles of the frames.

If there isn't enough room, the page now starts early, in the part of Misc. that it covers, like the Modifiers page. Closing draws
Misc. again anyway. The game writes the new letters a moment before the layout that belongs to them. What still shows the shared
tiles is replaced by an empty one until then."""
CODE, END = 0x02181B3C, 0x02181BA8      # Empty, behind the code from menu_windows.py
CLEAR, CLEAR_END = 0x02182AF0, 0x02182B90   # Empty, the end of what modifiers.py has for its page
MISC, TACTICS = 0x15, 0x18
PEOPLE = 0x0216DFC8                     # How many the page shows, from party6_field_tactics.py
SMALL, ROOM, LARGE = 0x5A00, 0x5600, 0x4F00     # Everything without the page: 30x10 tiles, 30x11 with four, 30x13 with more
ADD, FIND = 0x0205D314, 0x0205D82C


def clear(asm):
    """r0: the menu's windows. Returns Misc. (or 0) and the size it may have. r4 to r6 are kept."""
    return asm(f"""
        push {{r4,r5,r6,lr}}
        mov r1,#{MISC}; bl {FIND}
        cmp r0,#0; popeq {{r4,r5,r6,pc}}
        ldr r1,people; ldrb r1,[r1]; cmp r1,#4
        mov r4,#{SMALL}; moveq r4,#{ROOM}; movhi r4,#{LARGE}        // Where the page starts at the latest
        ldr r2,[r0,#0xa0]; ldr r1,[r0,#0xa4]; add r5,r2,r1          // Where Misc. ends
        cmp r4,r5; popge {{r4,r5,r6,pc}}
        sub r1,r4,r2
        ldrsh r6,[r0,#0xa8]; sub r6,r6,#1; lsl r6,r6,#1; add r6,r6,r2,lsr #5    // Right of its title, always empty
        mov r2,#0x4000000; ldrh r2,[r2,#0xc]; and r2,r2,#0x1f00
        mov r3,#0x6000000; add r2,r3,r2,lsl #3                      // The layer's map
        mov r3,#0x600
    next:
        sub r3,r3,#2; ldrh r12,[r2,r3]
        lsl lr,r12,#22; cmp lr,r4,lsl #17; rsbshs lr,lr,r5,lsl #17
        lsrhi r12,r12,#12; orrhi r12,r6,r12,lsl #12; strhhi r12,[r2,r3]
        cmp r3,#0; bne next
        pop {{r4,r5,r6,pc}}
    people:
        .word {PEOPLE}""", CLEAR)


def code(asm):
    """Opening: r4, r5 and r7 are saved there and not used yet. Closing: r5 is the page, r6 the menu, r7 isn't used yet."""
    opening = asm(f"""
        mov r7,lr
        push {{r0,r1,r2,r3}}
        bl {CLEAR}
        movs r4,r0; ldrne r5,[r4,#0xa4]; strne r1,[r4,#0xa4]
        pop {{r0,r1,r2,r3}}
        bl {ADD}
        cmp r4,#0; strne r5,[r4,#0xa4]
        bx r7""", CODE)
    closing = CODE + len(opening)
    return opening + asm(f"""
        mov r7,lr
        ldrb r0,[r5,#0xc4]; cmp r0,#{TACTICS}
        add r0,r6,#0x2c8; add r0,r0,#0xc00
        bleq {CLEAR}
        mov r3,#0
        bx r7""", closing), closing


def apply(source, mod):
    rom = mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    ovs = rom.loadArm9Overlays()
    menu = bytearray(ovs[2].data)
    (new, closing), empty = code(mod.asm), clear(mod.asm)
    assert len(new) <= END - CODE and len(empty) <= CLEAR_END - CLEAR
    for at, old, step in ((CODE, bytes(END - CODE), new.ljust(END - CODE, b"\0")),
                          (CLEAR, bytes(CLEAR_END - CLEAR), empty.ljust(CLEAR_END - CLEAR, b"\0")),
                          (0x0215F828, mod.asm(f"bl {ADD}", 0x0215F828), mod.asm(f"bl {CODE}", 0x0215F828)),
                          (0x02156EB0, mod.asm("mov r3,#0", 0x02156EB0), mod.asm(f"bl {closing}", 0x02156EB0))):
        mod._patch_buf142(menu, ovs[2].ramAddress, at, old, step, "menu room")
    ovs[2].data = bytes(menu)
    rom.files[ovs[2].fileID] = ovs[2].save(compress=ovs[2].compressed)
    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(ovs)
    rom.saveToFile(str(source))
