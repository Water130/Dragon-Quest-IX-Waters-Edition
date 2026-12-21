# Historical Water’s Edition patch source. See README.md in this directory.
"""Compact the single-player order before publishing the two vanilla lists.

The indexes at actor+0x2d2 are six-member formation ranks. Using them
directly as indexes into the original four-byte arrays can overwrite the
saved r4 and leave a hole (another copy of the hero) in the save order.
The extra IDs have their own records in the existing save extension.
"""
from build_mod import asm
from party6_order import original

OVERLAY = 17
START = 0x02191328
END = 0x02191394


def patches():
    # r9 == r10 == 0 on entry, r5 = GameState. The word at [sp] was a multiplayer
    # manager pointer used only on the separate multiplayer path. Reuse it
    # here for rank keys. The first key (hero) is zero, a lower bound for
    # all unsigned ranks. Insertion never shifts it and at most three
    # successful lookups can append a byte. Emit both lists identically.
    code = asm("""
        stmia sp,{r9,r10}
        mov r9,#1
        add r6,sp,#4
        mov r7,#3
    scan:
        mov r0,r5
        mov r1,r7
        bl 0x0200ff68
        cmp r0,#0
        beq advance
        ldrb r2,[r0,#0x2d2]
        mov r3,r9
    insert:
        sub r1,r3,#1
        ldrb r0,[sp,r1]
        cmp r0,r2
        strbhi r0,[sp,r3]
        ldrbhi r0,[r6,r1]
        strbhi r0,[r6,r3]
        movhi r3,r1
        bhi insert
        strb r2,[sp,r3]
        strb r7,[r6,r3]
        add r9,r9,#1
    advance:
        subs r7,r7,#1
        bne scan
        ldr r0,[sp,#4]
        str r0,[sp,#8]
        mov r10,r9
    """, START)
    assert len(code) == END - START
    return [(START, original(START, len(code)), code)]
