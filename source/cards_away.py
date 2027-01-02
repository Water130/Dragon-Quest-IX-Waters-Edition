"""Build 172: the effect icons leave together with the battle cards.

After a victory the game turns the cards' layers off, and for each page after that it turns all the layers of the battle on
again for a moment. The icons are on a layer of their own, and it still had them, so they showed up without their cards.

Now the routine that takes the cards away empties that layer too. It gave each of the four layers its priority one by one. A
loop does the same and leaves enough room."""
AT = 0x021D8ECC
MAP, BLANK, PRIORITIES = 0x0620B800, 422, (1, 2, 0, 3)      # The icons' layer and its empty tile, see battle_icons149.c
SET = "ldrh r1,[r3{0}]; bic r1,r1,#3; {1}strh r1,[r3{0}]; "
OLD = "ldrh r1,[r3]; sub r2,r3,#8; mov r0,#0xff; bic r1,r1,#3; orr r1,r1,#1; strh r1,[r3]; " + "".join(
    SET.format(f",#{2 * layer}", f"orr r1,r1,#{priority}; " if priority else "")
    for layer, priority in enumerate(PRIORITIES) if layer) + """
    ldr r1,[r2]; bic r1,r1,#0x1f00; orr r1,r1,#0x700; str r1,[r2]
    strb r0,[r4,#0x11b]"""
NEW = f"""
        mov r0,#{sum(priority << 2 * layer for layer, priority in enumerate(PRIORITIES))}   // Two bits for each layer
    layer:
        ldrh r1,[r3]; bic r1,r1,#3; and r2,r0,#3; orr r1,r1,r2; strh r1,[r3],#2
        lsrs r0,r0,#2; bne layer
        ldr r1,[r3,#-0x10]; bic r1,r1,#0x1f00; orr r1,r1,#0x700; str r1,[r3,#-0x10]
        mov r1,#{MAP & ~0xFFFF:#x}; add r1,r1,#{MAP & 0xFFFF:#x}
        mov r0,#{BLANK & 0xFF0}; orr r0,r0,#{BLANK & 15}; orr r0,r0,r0,lsl #16
        mov r3,#0x180
    empty:
        str r0,[r1],#4; subs r3,r3,#1; bpl empty
        strb r3,[r4,#0x11b]                                 // 255, the cards are gone
"""


def apply(source, mod):
    rom = mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    ovs = rom.loadArm9Overlays()
    page = bytearray(ovs[23].data)
    old, new = mod.asm(OLD, AT), mod.asm(NEW, AT)
    assert len(new) <= len(old), (len(new), len(old))
    mod._patch_buf142(page, ovs[23].ramAddress, AT, old, new, "cards away")
    ovs[23].data = bytes(page)
    rom.files[ovs[23].fileID] = ovs[23].save(compress=ovs[23].compressed)
    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(ovs)
    rom.saveToFile(str(source))
