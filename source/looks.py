"""Fifteen hair colours and fifteen skin tones in the character creator, up from ten and eight.

A hairstyle's ten colours are ten copies of the same picture with another palette, and in the grey one
the hair is pure grey. The five new colours load that one and change its greys while it's in memory, so
nothing of the game is added here, and every hairstyle has them.

The skin tones are rows of three tables the game reads at the start. The tables move to a longer copy
with seven more rows. A character's look has 3 bits for the skin and 4 for the eyes, which only need 3,
so the last eye bit is the skin's fourth. Old saves have it at 0.

The creator shows both in an order of its own, so older characters keep their numbers and their colours."""
import struct

import modifiers

CODE, CODE_END = 0x027CFD70, 0x027CFFC0     # What Build 147 left of the last free part
TABLE, TABLE_END = 0x027C92C0, 0x027C9500   # Free between Build 103's code and Build 104's state
PLACE, PLACE_END = 0x027C8D28, 0x027C8F00   # Free after Build 101's code
SECTION = 0x027B0000
NAMES = "data/bin/menu/str_cm.gp2"
HAIR_TYPE, SKIN_TYPE = 16000, 14000         # The names of the first hair colour and the first skin tone
OVERLAYS = {"creator": 9, "menu figure": 15, "figure": 23}

# (brightness of 32, what's added) for the red, green and blue of the hair's greys, the eyebrows, the square
# on the page. No result is a grey, so a colour that's done isn't changed again.
COLOURS = (
    ((13, 0), (13, 0), (13, 1), 0x0842, 0x0842),        # 10 black
    ((17, 14), (17, 14), (17, 15), 0x5294, 0x77BD),     # 11 white
    ((28, 2), (22, 0), (12, 1), 0x112D, 0x19B3),        # 12 light brown
    ((20, 11), (19, 1), (6, 0), 0x0912, 0x0DBA),        # 13 ginger
    ((16, 15), (18, 9), (16, 3), 0x2214, 0x3F1C),      # 14 light blonde
)
LIPS = 0x359D                               # The second eyebrow colour, the same for all
# The order on the page: the natural colours from dark to light, then the others
HAIR_ORDER = (10, 0, 1, 12, 13, 4, 14, 11, 9, 5, 8, 6, 7, 3, 2)

def _rgb(*colours):
    return struct.pack(f"<{len(colours)}H", *(r | g << 5 | b << 10 for r, g, b in colours))


# The new skins: 2 colours for hands and legs, 4 for the body, 8 for the face
SKINS = (
    (_rgb((31, 27, 23), (28, 21, 16)), _rgb((31, 27, 23), (31, 25, 20), (30, 22, 17), (28, 19, 14)),
     _rgb((31, 28, 25), (31, 27, 23), (31, 25, 21), (30, 23, 19), (29, 21, 16), (27, 19, 14), (25, 16, 12), (21, 13, 9))),
    (_rgb((20, 14, 8), (15, 10, 6)), _rgb((20, 14, 8), (18, 12, 7), (16, 10, 6), (14, 8, 4)),
     _rgb((21, 14, 10), (20, 13, 8), (19, 12, 7), (17, 11, 6), (15, 10, 6), (13, 8, 5), (11, 7, 4), (10, 6, 2))),
    (_rgb((18, 12, 7), (13, 8, 5)), _rgb((18, 12, 7), (16, 10, 6), (14, 9, 5), (12, 7, 4)),
     _rgb((19, 12, 8), (18, 11, 7), (17, 10, 6), (15, 9, 5), (13, 8, 5), (12, 7, 4), (10, 6, 3), (9, 5, 2))),
    (_rgb((16, 10, 6), (11, 7, 4)), _rgb((16, 10, 6), (14, 9, 5), (12, 7, 4), (10, 6, 3)),
     _rgb((16, 10, 7), (15, 9, 6), (14, 8, 5), (13, 7, 4), (11, 7, 4), (10, 6, 3), (9, 5, 3), (8, 4, 2))),
    (_rgb((14, 8, 5), (10, 6, 4)), _rgb((14, 8, 5), (12, 7, 5), (11, 6, 4), (9, 5, 3)),
     _rgb((14, 9, 6), (13, 8, 5), (12, 7, 5), (11, 6, 4), (10, 6, 4), (9, 5, 3), (8, 4, 3), (7, 4, 2))),
    (_rgb((12, 7, 4), (8, 5, 3)), _rgb((12, 7, 4), (10, 6, 4), (9, 5, 3), (8, 4, 3)),
     _rgb((12, 8, 5), (11, 7, 4), (10, 6, 4), (9, 5, 3), (8, 5, 3), (8, 4, 3), (7, 3, 2), (6, 3, 2))),
    (_rgb((10, 6, 4), (7, 4, 3)), _rgb((10, 6, 4), (8, 5, 3), (8, 4, 3), (6, 4, 2)),
     _rgb((10, 6, 4), (9, 6, 4), (8, 5, 3), (8, 4, 3), (7, 4, 3), (6, 4, 2), (5, 3, 2), (5, 3, 1))),
)
# The page goes from light to dark. The game's are 0 to 7, only the first of the new ones is lighter.
SKIN_ORDER = (8, 0, 1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14)
SKIN_SQUARES = _rgb((31, 28, 25), (30, 25, 20), (29, 23, 17), (28, 20, 14), (27, 18, 12), (25, 16, 9), (23, 14, 8),
                    (21, 12, 7), (19, 11, 6), (16, 10, 6), (14, 8, 5), (12, 7, 4), (10, 6, 4), (8, 5, 3), (7, 4, 2))
# Hair colours 10 x 4 bytes, skins 8 x 4, 8 x 8 and 8 x 16, eyes 8 x 4, and one more colour
OLD, OLD2, OLD4, OLD8, OLD_EYES, OLD_ONE = (0x02109928 + n for n in (0, 0x28, 0x48, 0x88, 0x108, 0x128))
NEW, NEW2, NEW4, NEW8, NEW_ONE, NEW_EYES = (TABLE + n for n in (0, 0x3C, 0x78, 0xF0, 0x1E0, 0x1E4))
HAIRS, TONES = TABLE + 0x204, TABLE + 0x213     # What each square of the pages stands for

ROUTINES = (
    # r0 = texture, r1 = hair colour: change the greys of its palette
    ("recolour", """subs r1,r1,#10; bxlo lr; push {{r4,r5,r6,r7,r8,lr}}; ldr r2,={levels}; add r1,r1,r1,lsl #1; add r2,r2,r1,lsl #1
        ldrh r3,[r0,#0x30]; lsl r3,r3,#2; ldr r4,[r0,#0x38]; add r0,r0,r4
        next: ldrh r4,[r0]; and r5,r4,#31; orr r6,r5,r5,lsl #5; orr r6,r6,r5,lsl #10; cmp r4,r6; bne skip
        cmp r5,#0; beq skip; mov r6,#0; mov r7,#4
        part: add r8,r2,r7; ldrb r1,[r8]; ldrb r8,[r8,#1]; mul r1,r5,r1; add r8,r8,r1,lsr #5; orr r6,r8,r6,lsl #5
        subs r7,r7,#2; bge part; strh r6,[r0]
        skip: add r0,r0,#2; subs r3,r3,#1; bgt next; pop {{r4,r5,r6,r7,r8,pc}}; .ltorg"""),
    ("levels", None),
    # The number in the file name: the new ones use the grey one's
    ("number", "ldrb r0,[r4,#0x15]; and r0,r0,#15; cmp r0,#9; movhi r0,#9; bx lr"),
    ("number_menu", "ldrb r0,[r9,#0x3c]; cmp r0,#9; movhi r0,#9; bx lr"),
    # In the field and in battle: r0 = the hair, r5 = the look
    ("field", """ldrb r12,[r5,#0x15]; and r12,r12,#15
        both: push {{r0,r1,r2,r3,r12,lr}}; bl 0x0207ecd4; cmp r0,#0; ldrne r1,[sp,#16]; blne {recolour}
        pop {{r0,r1,r2,r3,r12,lr}}; b 0x02099d44"""),
    # The menus have two kinds of figure. This one gets its colours like in the field, r9 = the figure
    ("menu", "ldrb r12,[r9,#0x3c]; b {field} + 8"),
    # And this one has them in video memory already. r0, r2 and r4 are needed after
    ("menu_loaded", """cmp r6,#4; bne no; ldrb r1,[r9,#0x3c]; cmp r1,#10; blo no; push {{r0,r2,r4,r5,r6,lr}}
        ldr r0,[r4,#0x68]; lsl r0,r0,#16; lsr r5,r0,#13; ldr r0,[r9,#0x24]; ldr r0,[r0,#0x2b8]; bl 0x0207ecd4
        cmp r0,#0; cmpne r5,#0; beq done; mov r4,r0; ldrb r1,[r9,#0x3c]; bl {recolour}
        ldr r0,[r4,#0x38]; add r4,r4,r0; bl 0x020dc08c; mov r0,r4; mov r1,#32; bl 0x020c8300; bl 0x020c6698
        mov r0,r4; add r1,r5,#32; mov r2,#32; bl 0x020c66cc; bl 0x020c6738; bl 0x020dc0a8
        done: pop {{r0,r2,r4,r5,r6,lr}}; no: mov r1,#0; bx lr"""),
    # The creator's figure: r5 = the figure, r6 + 0x400 = the look
    ("figure", """ldrb r1,[r6,#0x415]; and r1,r1,#15; cmp r1,#10; blo no; push {{r1,r2,r3,r4,r5,lr}}
        ldr r0,[r5,#0x2b8]; cmp r0,#0; beq done; bl 0x0207ecd4; cmp r0,#0; beq done; mov r4,r0; ldr r1,[sp]; bl {recolour}
        ldr r1,[r4,#0x38]; add r1,r4,r1; add r2,r5,#0x9c0; ldr r2,[r2,#-4]; lsl r2,r2,#16; lsrs r2,r2,#13; beq done; add r2,r2,#32
        mov r3,#1; str r3,[sp,#4]; mov r0,#0; str r0,[sp]; mov r3,#32; bl 0x020dc0f0
        done: pop {{r1,r2,r3,r4,r5,lr}}; no: add r0,r5,#0x394; bx lr"""),
)
PLACES = (
    # The skin's number is bits 1 to 3 of the look, and 8 more with bit 7
    ("tone", "tst r2,#0x80; and r2,r2,#14; lsr r2,r2,#1; orrne r2,r2,#8; bx lr"),
    # The menu figure gets the eyes and the skin in two messages: r0 = the figure, r1 = 0 to 15 and 0 to 7
    ("menu_eyes", """ldrb r2,[r0,#0x3d]; ldrb r3,[r0,#0x3e]; and r12,r3,#8; orr r2,r2,r12; cmp r2,r1; bxeq lr
        and r2,r1,#7; strb r2,[r0,#0x3d]; and r3,r3,#7; and r1,r1,#8; orr r3,r3,r1; strb r3,[r0,#0x3e]
        mov r1,#1; strb r1,[r0,#0x2c]; bx lr"""),
    ("menu_skin", "ldrb r2,[r0,#0x3e]; and r3,r2,#8; orr r1,r1,r3; cmp r2,r1; b 0x02190010"),
    # In the creator: from a square's place to the look, and back
    ("hair_first", "ldr r0,={hairs}; ldrb r0,[r0,r8]; bx lr"),
    ("hair_picked", "ldr r0,={hairs}; ldrb r0,[r0,r2]; bx lr"),
    ("hair_all", "ldr r2,={hairs}; ldrb r2,[r2,r9]; bx lr; .ltorg"),
    ("tone_first", "push {{r1}}; ldr r1,={tones}; ldrb r8,[r1,r8]; pop {{r1}}; bx lr"),
    ("tone_picked", "ldr r0,={tones}; ldrb r2,[r0,r2]; bx lr"),
    ("tone_all", "push {{r0}}; ldr r0,={tones}; ldrb r1,[r0,r1]; pop {{r0}}; bx lr; .ltorg"),
    ("hair_place", """push {{r0,r1,r2,r12,lr}}; ldr r0,={hairs}; mov r2,r7; bl {place}; mov r7,r1; pop {{r0,r1,r2,r12,pc}}"""),
    ("tone_place", """push {{r0,r2,r12,lr}}; ldr r0,={tones}; and r2,r10,#0x8e; bl {place}; pop {{r0,r2,r12,pc}}"""),
    ("place", "mov r1,#14; next: ldrb r12,[r0,r1]; cmp r12,r2; bxeq lr; subs r1,r1,#1; bne next; bx lr; .ltorg"),
    # The colours a new male and a new female character start with, the same as in the original
    ("start", """mov r0,#%d; strb r0,[r9,#0xdaa]; strb r0,[r9,#0xdab]; strb r1,[r9,#0xdac]; strb r1,[r9,#0xdad]
        mov r0,#%d; strb r0,[r9,#0xdae]; mov r0,#%d; strb r0,[r9,#0xdaf]; bx lr""" % (SKIN_ORDER.index(3), HAIR_ORDER.index(0), HAIR_ORDER.index(3))),
)
assert HAIR_ORDER.index(0) == 1             # A companion of either kind starts with it, and r0 is 1 there
# {where: (overlay, what was there, what it is now)}
EDITS = {
    0x02072F6C: ("arm9", "ldrb r0,[r4,#0x15]; lsl r0,r0,#0x1c; add r5,r5,r0,lsr #28", "bl {number}; add r5,r5,r0; mov r0,r0"),
    0x02073218: ("arm9", "bl 0x02099d44", "bl {field}"),
    0x0218C11C: ("menu figure", "ldrb r0,[r9,#0x3c]", "bl {number_menu}"),
    0x0218C3FC: ("menu figure", "mov r1,#0", "bl {menu_loaded}"),
    0x0218C524: ("menu figure", "bl 0x02099d44", "bl {menu}"),
    0x021E54C8: ("figure", "add r0,r5,#0x394", "bl {figure}"),
    0x021E5BC4: ("figure", "ldrb r0,[r4,#0x15]; lsl r0,r0,#0x1c; add r7,r7,r0,lsr #28", "bl {number}; add r7,r7,r0; mov r0,r0"),
    # Three rows of five in the creator, for the hair and the skin
    0x02188CC8: ("creator", "mov r5,#2", "mov r5,#3"),
    0x02188CD4: ("creator", "mov r6,#10", "mov r6,#15"),
    0x02188D04: ("creator", "mov r4,#4; mov r5,#2", "mov r4,#5; mov r5,#3"),
    0x02188D14: ("creator", "mov r6,#8", "mov r6,#15"),
    # A square's place becomes a number for the look, and the other way round for Build 139's makeover
    0x021859F0: ("creator", "and r0,r8,#0xff", "bl {hair_first}"),
    0x02188A8C: ("creator", "and r0,r2,#0xff", "bl {hair_picked}"),
    0x02189784: ("creator", "and r2,r9,#15", "bl {hair_all}"),
    0x0218AE7C: ("creator", "cmp r7,#9; movhi r7,#0", "bl {hair_place}; mov r0,r0"),
    0x02185900: ("creator", """mov r0,#3; strb r0,[r9,#0xdaa]; strb r0,[r9,#0xdab]; strb r1,[r9,#0xdac]; strb r1,[r9,#0xdad]
        strb r1,[r9,#0xdae]; strb r0,[r9,#0xdaf]""", "bl {start}; mov r0,r0; mov r0,r0; mov r0,r0; mov r0,r0; mov r0,r0; mov r0,r0"),
    0x0218593C: ("creator", "strb r1,[r9,#0xdaf]", "strb r0,[r9,#0xdaf]"),
    # The tables' new place, and how far apart they are
    0x02099CDC: ("arm9", "bl 0x02001aac", "mov r0,r0"),         # Would clear the new rows
    0x02099D54: ("arm9", "cmp r6,#8", "cmp r6,#14"),
    0x02099D90: ("arm9", "addeq r0,r0,#0x88", "addeq r0,r0,#0xf0"),
    0x02099DA0: ("arm9", "add r0,r0,#0x28", "add r0,r0,#0x3c"),
    0x0218C490: ("menu figure", "add r0,r0,#0x28", "add r0,r0,#0x3c"),
    0x021E55C0: ("figure", "add r0,r0,#0x28", "add r0,r0,#0x3c"),
    0x02099DB0: ("arm9", "add r0,r0,#0x48", "add r0,r0,#0x78"),
    0x0218C480: ("menu figure", "addeq r0,r0,#0x88", "addeq r0,r0,#0xf0"),
    0x0218C4A0: ("menu figure", "add r0,r0,#0x48", "add r0,r0,#0x78"),
    0x0218DAE8: ("menu figure", "add r2,r4,#0x108", "add r2,r4,#0x1e4"),
    0x0218DAFC: ("menu figure", "add r2,r4,#0x88", "add r2,r4,#0xf0"),
    0x0218DB2C: ("menu figure", "add r3,r4,#0x108", "add r3,r4,#0x1e4"),
    0x0218DB44: ("menu figure", "add r3,r4,#0x88", "add r3,r4,#0xf0"),
    0x0218EB18: ("menu figure", "ldrh r1,[r0,#0x28]", "ldrh r1,[r0,#0xe0]"),
    0x021E5480: ("figure", "add r1,r4,#0x108", "add r1,r4,#0x1e4"),
    0x021E5494: ("figure", "add r0,r4,#0x88", "add r0,r4,#0xf0"),
    0x021E55B4: ("figure", "addeq r0,r0,#0x88", "addeq r0,r0,#0xf0"),
    0x021E55CC: ("figure", "add r0,r0,#0x48", "add r0,r0,#0x78"),
    0x021E5660: ("figure", "ldrh r1,[r0,#0x28]", "ldrh r1,[r0,#0xe0]"),
    # Read the skin from the look
    0x020731EC: ("arm9", "lsl r2,r2,#0x1c; lsr r2,r2,#0x1d", "bl {tone}; mov r0,r0"),
    0x0207320C: ("arm9", "lsl r2,r2,#0x1c; lsr r2,r2,#0x1d", "bl {tone}; mov r0,r0"),
    0x02073220: ("arm9", """ldrb r3,[r5,#0x14]; ldrb r1,[r5,#0x15]; ldr r0,[r0,#8]; lsl r4,r3,#0x1c; lsl r2,r1,#0x1c
        lsl r3,r3,#0x18; lsr r1,r4,#0x1d; lsr r2,r2,#0x1c; lsr r3,r3,#0x1c""", """ldr r0,[r0,#8]; ldrb r2,[r5,#0x14]
        and r3,r2,#0x70; lsr r3,r3,#4; bl {tone}; mov r1,r2; ldrb r2,[r5,#0x15]; and r2,r2,#15; mov r0,r0"""),
    0x0218FFE0: ("menu figure", "ldrb r2,[r0,#0x3d]", "b {menu_eyes}"),
    0x02190008: ("menu figure", "ldrb r2,[r0,#0x3e]", "b {menu_skin}"),
    0x021E543C: ("figure", "lsl r3,r2,#0x18; lsl r7,r2,#0x1c; lsr r8,r3,#0x1c", "and r8,r2,#0x70; bl {tone}; mov r7,r2"),
    0x021E5468: ("figure", "lsr r7,r7,#0x1d", "lsr r8,r8,#4"),
    # Write them in the creator
    0x02185970: ("creator", "bic r0,r0,#0xe", "bic r0,r0,#0x8e"),
    0x02185984: ("creator", "lsl r8,r8,#0x1d; orr r0,r0,r8,lsr #28", "bl {tone_first}; orr r0,r0,r8"),
    0x021859B8: ("creator", "bic r1,r1,#0xf0", "bic r1,r1,#0x70"),
    0x02188AC8: ("creator", "and r0,r2,#0xff; lsl r0,r0,#0x1d; bic r1,r1,#0xe; orr r1,r1,r0,lsr #28",
                 "bl {tone_picked}; bic r1,r1,#0x8e; orr r1,r1,r2; mov r0,r0"),
    0x02188AFC: ("creator", "bic r1,r1,#0xf0", "bic r1,r1,#0x70"),
    0x0218973C: ("creator", "lsl r1,r1,#0x1d; bic r2,r2,#0xe; orr r1,r2,r1,lsr #28; strb r1,[r8,#0x14]",
                 "bl {tone_all}; bic r2,r2,#0x8e; orr r1,r2,r1; mov r0,r0"),
    0x02189754: ("creator", "bic r3,r1,#0xf0", "bic r3,r1,#0x70"),
    0x0218AEA4: ("creator", "and r1,r1,r10,lsr #1", "bl {tone_place}"),
    0x0218AEBC: ("creator", "bic r1,r10,r10,asr #31", "and r1,r10,#0x70"),
}
# {where: (what was there, what it is now)}, addresses in the ARM9 code
WORDS = {
    0x02099B2C: (OLD, NEW), 0x02099CC4: (OLD, NEW), 0x02099E24: (OLD, NEW), 0x02099EF0: (OLD, NEW),
    0x02099B88: (OLD2, NEW2), 0x02099BE4: (OLD4, NEW4), 0x02099C40: (OLD8, NEW8), 0x02099EF4: (OLD8, NEW8),
    0x02099C9C: (OLD_EYES, NEW_EYES), 0x02099EF8: (OLD_EYES, NEW_EYES), 0x02099CB8: (OLD_ONE - 0x28, NEW_ONE - 0x28),
}
TILES = 0x240
# The pages: file, place in the creator's list, (tab, x, y, width, height, distance across and down, columns, rows)
# as it was and as it is now. The skin page gets the hair page's five columns.
HAIR_PAGE, SKIN_PAGE, PAPER = "data/ani/bg_cm_hc.gp2", "data/ani/bg_cm_sc.gp2", "data/ani/bg_cm_sx.gp2"
PAGES = {
    HAIR_PAGE: (0x0218AC04 + 3 * 18, (4, 32, 40, 32, 32, 40, 40, 5, 2), (4, 32, 40, 32, 32, 40, 40, 5, 3)),
    SKIN_PAGE: (0x0218AC04 + 6 * 18, (6, 40, 40, 32, 32, 48, 40, 4, 2), (6, 32, 40, 32, 32, 40, 40, 5, 3)),
}


def _lz(data):
    """The game's LZ77, as in the file it goes back into."""
    out, pos, seen = bytearray(), 0, {}
    while pos < len(data):
        flags, chunk = 0, bytearray()
        for bit in range(7, -1, -1):
            if pos >= len(data):
                break
            best, dist = 0, 0
            for old in reversed(seen.get(data[pos:pos + 3], [])[-64:]):
                if pos - old > 4096:
                    break
                size = 3
                while size < 18 and pos + size < len(data) and data[old + size] == data[pos + size]:
                    size += 1
                if size > best:
                    best, dist = size, pos - old
            size = best or 1
            if best:
                flags |= 1 << bit
                chunk += struct.pack(">H", best - 3 << 12 | dist - 1)
            else:
                chunk.append(data[pos])
            for at in range(pos, pos + size):
                seen.setdefault(data[at:at + 3], []).append(at)
            pos += size
        out.append(flags)
        out += chunk
    return bytes(out)


class _Page:
    """A page of the creator: 32 x 24 cells of 8 x 8 pixels, each with one of 16 palettes. There are two sets of
    palettes, the first for a companion and the other for a new game, so a colour here has six parts."""

    def __init__(self, raw, archive, member=0):
        self.name, data = archive(raw)[1][member]
        self.data = data = bytearray(data)
        self.tiles, self.screens = data.index(b"CHAR") + 16, []
        self.sets = data.index(b"PALT") + 12, data.rindex(b"PALT") + 12
        at = data.find(b"SCRN")
        while at >= 0:
            size, = struct.unpack_from("<I", data, at + 12)
            self.screens.append((at + 16, size // 2))
            at = data.find(b"SCRN", at + 4)

    def cells(self, screen=0):              # 0 is the page, the others are its title in each language
        at, count = self.screens[screen]
        return struct.unpack_from(f"<{count}H", self.data, at)

    def palette(self, n, which=0):
        return struct.unpack_from("<16H", self.data, self.sets[which] + 32 * n)

    def colours(self, n):
        return [tuple(colour >> by & 31 for colour in pair for by in (0, 5, 10)) for pair in zip(self.palette(n), self.palette(n, 1))]

    def set_colour(self, palette, n, colour):
        for at in self.sets:
            struct.pack_into("<H", self.data, at + 32 * palette + 2 * n, colour)

    def tile(self, cell):
        raw = self.data[self.tiles + (cell & 1023) * 32:][:32]
        rows = [[raw[y * 4 + x // 2] >> x % 2 * 4 & 15 for x in range(8)] for y in range(8)]
        if cell & 0x400:
            rows = [row[::-1] for row in rows]
        return tuple(map(tuple, rows[::-1] if cell & 0x800 else rows))

    def picture(self):
        rows = [[None] * 256 for _ in range(192)]
        for place, cell in enumerate(self.cells()):
            colours = self.colours(cell >> 12)
            for y, row in enumerate(self.tile(cell)):
                rows[place // 32 * 8 + y][place % 32 * 8:place % 32 * 8 + 8] = [colours[n] for n in row]
        return rows

    def change(self, places):
        """places = {place: (palette, tile)}. Tiles nothing uses any more are free, and so are the blank ones at the end."""
        kept = {cell & 1023 for place, cell in enumerate(self.cells()) if place not in places}
        for screen in range(1, len(self.screens)):
            kept |= {cell & 1023 for cell in self.cells(screen)}
        was = {cell & 1023 for cell in self.cells()}
        spare = [n for n in range(1, TILES) if n not in kept]
        assert not any(any(map(any, self.tile(n))) for n in spare if n not in was)
        known = {}
        for n in sorted(kept):
            known.setdefault(self.tile(n), n)
        for place, (palette, want) in sorted(places.items()):
            for flip in range(4):
                view = [row[::-1] for row in want] if flip & 1 else list(want)
                view = tuple(view[::-1] if flip & 2 else view)
                if view in known:
                    break
            else:
                flip, view, n = 0, want, spare.pop(0)
                known[view] = n
                self.data[self.tiles + n * 32:self.tiles + n * 32 + 32] = bytes(
                    row[x] | row[x + 1] << 4 for row in view for x in range(0, 8, 2))
            struct.pack_into("<H", self.data, self.screens[0][0] + 2 * place, palette << 12 | flip << 10 | known[view])


def _taller(page, paper):
    """The page's picture with its box 40 pixels taller. The gender page has the same paper without a box."""
    was, bare = page.picture(), paper.picture()
    new = [list(row) for row in was]
    grey = lambda colour: max(colour[:3]) - min(colour[:3]) < 6     # The box is grey and the paper isn't
    # How dark the shadow is, from where the gender page shows the paper: the left and the right quarter
    shadow = {y: [sum(was[y][x][n] for x in range(24, 56)) / sum(bare[y][x][n] for x in range(24, 56)) for n in range(6)]
              for y in range(121, 128)}
    side = {x: [sum(was[y][x][n] for y in range(48, 104)) / sum(bare[y][x][n] for y in range(48, 104)) for n in range(6)]
            for x in range(243, 248)}
    dark = lambda colour, by: tuple(min(31, round(part * f)) for part, f in zip(colour, by))
    for y in range(112, 168):
        for x in range(8, 248):
            if y < 152:                     # Row 76 is between two rows of squares
                new[y][x] = was[76][x] if 13 <= x <= 242 else dark(bare[y][x], side[x]) if x > 242 else bare[y][x]
            elif grey(was[y - 40][x]):
                new[y][x] = was[y - 40][x]
            elif 56 <= x < 200:
                new[y][x] = dark(bare[y][x], shadow[y - 40])
            else:
                new[y][x] = dark(bare[y][x], [a / max(b, 1) for a, b in zip(was[y - 40][x], bare[y - 40][x])])
    return new


def _pages(raws, archive):
    """The two pages with three rows of five squares. The paper, the box and the squares are the game's."""
    hair, skin, paper = (_Page(raws[name], archive) for name in (HAIR_PAGE, SKIN_PAGE, PAPER))
    grid = {(x, y): hair.tile(hair.cells()[y * 32 + x]) for y in range(5, 14) for x in range(2, 30)}
    first, squares = 3, struct.unpack("<15H", SKIN_SQUARES)     # The number of the first square's colour
    assert [grid[6 + 5 * (n % 5), 6 + 5 * (n // 5)][4][4] for n in range(10)] == list(range(first, first + 10))
    colours = list(hair.palette(1)[first:first + 10]) + [square for *_, square in COLOURS]
    for page, order in (hair, [colours[n] for n in HAIR_ORDER]), (skin, squares):
        assert not any(cell >> 12 == 2 for n in range(len(page.screens)) for cell in page.cells(n))
        places, picture = {}, _taller(page, paper)
        for (x, y), tile in grid.items():
            places[y * 32 + x] = 1, tile
            if y == 9:
                places[(y + 5) * 32 + x] = 1, tile
            elif y < 9:                     # The third row is the first one with another palette
                places[(y + 10) * 32 + x] = 2, tile
        old = page.cells()
        for x in range(2, 29):
            places[19 * 32 + x] = old[14 * 32 + x] >> 12, page.tile(old[14 * 32 + x])
        for place in range(14 * 32, 21 * 32):
            if place in places or not 1 <= place % 32 <= 30:
                continue
            want = [picture[place // 32 * 8 + y][place % 32 * 8:place % 32 * 8 + 8] for y in range(8)]
            best = None
            for n in range(3, 16):          # The palette that fits best, without its see-through colour
                palette = page.colours(n)
                pick = {colour: min(range(1, 16), key=lambda c: sum((a - b) ** 2 for a, b in zip(palette[c], colour)))
                        for row in want for colour in row}
                off = sum(sum((a - b) ** 2 for a, b in zip(palette[pick[colour]], colour)) for row in want for colour in row)
                if best is None or off < best[0]:
                    best = off, n, tuple(tuple(pick[colour] for colour in row) for row in want)
            places[place] = best[1:]
        page.change(places)
        assert page.palette(1) == page.palette(1, 1)
        for n in 1, 2:                      # The squares' edge and the box
            page.set_colour(2, n, page.palette(1)[n])
        for n, colour in enumerate(order):
            page.set_colour(1 + n // 10, first + n % 10, colour)
    return {HAIR_PAGE: {hair.name: bytes(hair.data)}, SKIN_PAGE: {skin.name: bytes(skin.data)}}


def _pack(raw, members, archive):
    """The same archive with other contents. The names and their order stay."""
    codec, old = archive(raw)
    assert codec == 0 and [name for name, _ in old] == list(members)
    start = struct.unpack_from("<H", raw, 10)[0] * 4
    head, body = bytearray(raw[:start]), b""
    for n, data in enumerate(members.values()):
        packed = struct.pack("<I", len(data) << 3 | 1) + _lz(data)
        at = 24 + 12 * n + 4
        place, size = struct.unpack_from("<II", head, at)
        struct.pack_into("<II", head, at, place & 0xFF000000 | len(body) // 4, size & 0xFF000000 | len(packed))
        body += packed + bytes(-len(packed) % 4)
    word, = struct.unpack_from("<I", head, 16)
    struct.pack_into("<I", head, 16, word & 0xF0000000 | len(body) // 4)
    new = bytes(head) + body
    assert archive(new) == (0, list(members.items()))
    return new


def _types(raw, archive):
    """The page calls the hair colours "Type 1" to "Type 10". Up to 15 for both, in the words of each language."""
    members = {}
    for name, data in archive(raw)[1]:
        head, = struct.unpack_from("<I", data)
        count = head & 0xFFF
        index = [struct.unpack_from("<2I", data, 4 + 8 * n) for n in range(count)]
        text = data[4 + 8 * count:]
        assert head == len(text) << 12 | count
        tenth = text[dict(index)[HAIR_TYPE + 9]:].split(b"\0")[0]
        assert tenth.count(b"10") == 1
        for new, number in [(HAIR_TYPE + n, n + 1) for n in range(10, 15)] + [(SKIN_TYPE + n, n + 1) for n in range(8, 15)]:
            assert new not in dict(index)
            index.append((new, len(text)))
            text += tenth.replace(b"10", b"%d" % number) + b"\0"
        text += bytes(-len(text) % 4)
        members[name] = struct.pack("<I", len(text) << 12 | len(index)) + b"".join(struct.pack("<2I", *entry) for entry in sorted(index)) + text
    return members


def _code(asm, routines, data, start, end, known={}):
    names = dict.fromkeys((name for name, _ in routines), start) | known
    for _ in range(3):                      # Until every routine knows where the others are
        code = b""
        for name, text in routines:
            names[name] = start + len(code)
            code += data[name] if text is None else asm(text.format(**{n: hex(at) for n, at in names.items()}), names[name])
    assert len(code) <= end - start, hex(len(code))
    return names, code


def apply(source, mod):
    asm, rom = mod.asm, mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    ovs = rom.loadArm9Overlays()
    parts = {"arm9": (bytearray(rom.arm9), 0x02000000)}
    for name, number in OVERLAYS.items():
        parts[name] = bytearray(ovs[number].data), ovs[number].ramAddress
    for *levels, _, _ in COLOURS:
        for grey in range(1, 32):
            red, green, blue = (add + (grey * by >> 5) for by, add in levels)
            assert max(red, green, blue) < 32 and not red == green == blue
    levels = b"".join(bytes(part) for *levels, _, _ in COLOURS for part in levels)
    names, code = _code(asm, ROUTINES, {"levels": levels + bytes(-len(levels) % 4)}, CODE, CODE_END)
    table = bytearray(TABLE_END - TABLE)    # The game fills in its own rows
    for n, (*_, brow, _) in enumerate(COLOURS):
        struct.pack_into("<2H", table, NEW + 4 * (10 + n) - TABLE, brow, LIPS)
    for n, skin in enumerate(SKINS):
        for at, row in zip((NEW2, NEW4, NEW8), skin):
            at += (8 + n) * len(row) - TABLE
            table[at:at + len(row)] = row
    table[HAIRS - TABLE:HAIRS - TABLE + 15] = bytes(HAIR_ORDER)
    table[TONES - TABLE:TONES - TABLE + 15] = bytes((n & 7) << 1 | (n & 8) << 4 for n in SKIN_ORDER)
    more, places = _code(asm, PLACES, {}, PLACE, PLACE_END, {"hairs": HAIRS, "tones": TONES})
    names = {name: hex(at) for name, at in (names | more).items()}
    arm9 = parts["arm9"][0]
    section = SECTION - modifiers._section(arm9, SECTION)
    for at, new in (CODE, code), (TABLE, bytes(table)), (PLACE, places):
        mod._patch_buf142(arm9, section, at, bytes(len(new)), new, "looks")
    for at, (old, new) in WORDS.items():
        mod._patch_buf142(arm9, 0x02000000, at, struct.pack("<I", old), struct.pack("<I", new), "skin tables")
    for at, (where, old, new) in EDITS.items():
        data, base = parts[where]
        old, new = asm(old, at), asm(new.format(**names), at)
        assert len(old) == len(new), hex(at)
        mod._patch_buf142(data, base, at, old, new, f"{where} looks")
    data, base = parts["creator"]
    raws = {name: rom.getFileByName(name) for name in (HAIR_PAGE, SKIN_PAGE, PAPER)}
    for name, page in _pages(raws, mod.archive).items():
        at, old, new = PAGES[name]
        mod._patch_buf142(data, base, at, struct.pack("<9h", *old), struct.pack("<9h", *new), "creator page")
        rom.setFileByName(name, _pack(raws[name], page, mod.archive))
    for name, number in OVERLAYS.items():
        ovs[number].data = bytes(parts[name][0])
        rom.files[ovs[number].fileID] = ovs[number].save(compress=ovs[number].compressed)
    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(ovs)
    rom.arm9 = bytes(arm9)
    raw = rom.getFileByName(NAMES)
    rom.setFileByName(NAMES, _pack(raw, _types(raw, mod.archive), mod.archive))
    rom.saveToFile(str(source))
