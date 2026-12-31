"""Build 160: the discount in the reputation shop grows with the rank.

It was 10% from rank 11. The table below is the only place with the percentages. The price in the list, the total, the
brackets under "How many?" and what's paid all come from it, see native/reputation_discount160.c.

The six offers that the original shop keeps in the save get the same discount. The game only counts them, so nobody sees
their prices. The save also says if they had the 10%, and that stayed when the reputation went down. Now it says which
discount they have, and they're made again when it changes, in older saves too.
"""
import struct

from reputation_shop import BASE, DQVC, LIMIT, build

PERCENT = (0, 0, 5, 5, 10, 10, 15, 15, 20, 20, 25, 25)      # Ranks 1 to 12, in steps of 5 (capped at 25%)

LOOP = 0x02174E24       # Where the shop makes its list of 512 prices
TOTAL = 0x02159440

# The six offers in the save, from history/reputation58.c. r5 has the reputation, sp+0x4c is for the discount.
SAVE_FILE, SAVE_BASE, GOALS = "water/qmark.bin", 0x02780000, 0x02788544
SAVE = (
    # Which discount, in steps of 5. It was: 2,000 points, or an offer that already had one
    (0x02785008, "sub r0,r3,#0x32; sub r0,r0,#0xa800; clz r0,r0; lsr r0,r0,#5; orrs r0,r1,r0",
     "b 0x027850B8; mov r0,r0; mov r0,r0; mov r0,r0; mov r0,r0"),
    # What the save says about the offers: the day, the hour and now the discount in the minutes
    (0x027850A0, """cmp r3,sb; beq 0x027853D4; mov r0,#0x32; str r3,[sp,#0x44]; orr r0,r0,#0xb800; cmp r6,r0
        bne 0x027852DC; ldr r0,[sp,#0x4c]; eor r1,r3,sb; lsrs r1,r1,#0x10; movne r1,#1; eor r2,r0,#1; orrs r1,r2,r1
        bne 0x027852DC; ldr r0,[sp,#0x3c]; ldr ip,[pc,#0xf98]; mov r2,#0; add r1,r0,#0x274; add r1,r1,#0x5c00
        ldr r7,[r1,r2]; lsr r5,r7,#7; and r7,r7,#0x7f; add r5,r5,r5,lsl #3; umull r4,r3,r5,ip; orr r3,r7,r3,lsl #7
        str r3,[r1,r2]; add r2,r2,#0x28; cmp r2,#0xf0; bne 0x027850EC; b 0x027853C8""",
     """ldr r0,[sp,#0x4c]; orr r3,r3,r0,lsl #26; cmp r3,sb; beq 0x027853D4; str r3,[sp,#0x44]; b 0x027852DC
        ldr r1,[pc,#0xfc0]; mov r0,#0
      rank:
        ldrh r7,[r1],#2; cmp r5,r7; blo found; add r0,r0,#1; cmp r0,#11; bne rank
      found:
        add r1,pc,#8; ldrb r0,[r1,r0]; cmp r0,#0; b 0x0278501C"""),
    (0x02785390, "add r7,r2,r2,lsl #3; umull r5,r4,r7,r6; ldr r5,[sp,#0x4c]; cmp r5,#0; lsrne r2,r4,#3",
     "ldr r5,[sp,#0x4c]; rsb r5,r5,#20; mul r7,r2,r5; umull r5,r4,r7,r6; lsr r2,r4,#4"),
    # The Christmas cake of quest 155: 4,800 and one of it
    (0x0278540C, "ldr r1,[sp,#0x4c]; mov r0,#1; orr r0,r0,#0x87000; cmp r1,#0; addeq r0,r0,#0xf000",
     "ldr r1,[sp,#0x4c]; mov r0,#1; orr r0,r0,#0x96000; sub r0,r0,r1,lsl #15; add r0,r0,r1,lsl #11"),
)


def apply(source, zig, work, mod):
    assert len(PERCENT) == 12 and all(p % 5 == 0 and 0 <= p < 100 for p in PERCENT)
    asm, rom = mod.asm, mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    ovs = rom.loadArm9Overlays()
    shop = bytearray(ovs[DQVC].data)
    call, = struct.unpack_from("<I", shop, TOTAL - BASE)
    before = TOTAL + 8 + 4 * (call & 0xFFFFFF)
    assert call >> 24 == 0xEB and 0x0217C19C <= before < BASE + len(shop), "Build 158 comes first"
    start = BASE + len(shop)
    code, (price, total) = build(zig, work, mod.NATIVE / "reputation_discount160.c", start,
                                 struct.pack("<I12B", before, *PERCENT), 2)
    assert start + len(code) <= LIMIT, len(code)
    shop += code

    def patch(at, old, new):
        mod._patch_buf142(shop, BASE, at, asm(old, at), asm(new, at), "reputation discount")

    patch(LOOP, "cmp r11,#0x7c; ldr r0,[r8,#4]; bls 0x02174E3C; add r0,r0,r0,lsl #3; mov r1,#10; bl 0x02175790",
          f"ldr r0,[r8,#4]; bl {price}; b 0x02174E3C; mov r0,r0; mov r0,r0; mov r0,r0")
    patch(TOTAL, f"bl {before}", f"bl {total}")

    save = bytearray(rom.getFileByName(SAVE_FILE))
    for at, old, new in SAVE:
        old, new = asm(old, at), asm(new, at)
        if at == 0x027850A0:
            new += bytes(p // 5 for p in PERCENT)
        mod._patch_buf142(save, SAVE_BASE, at, old, new.ljust(len(old), b"\0"), "the six offers")
    assert struct.unpack_from("<I", save, 0x02786080 - SAVE_BASE)[0] == GOALS

    rom.setFileByName(SAVE_FILE, bytes(save))
    ovs[DQVC].data = bytes(shop)
    ovs[DQVC].ramSize = len(shop)
    rom.files[ovs[DQVC].fileID] = ovs[DQVC].save(compress=ovs[DQVC].compressed)
    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(ovs)
    rom.saveToFile(str(source))
    return len(code)
