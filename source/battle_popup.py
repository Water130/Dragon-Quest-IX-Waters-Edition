"""Build 146: the SELECT page in battle, see native/effects146.c for the page itself.

The two routines that open and draw the old popup in water/btl*.bin now call the new code. What
they called before (the old popup's text, tables and font) isn't used any more and stays where it
is."""
import struct

BASE = 0x023B0000
UPDATE, RENDER, DRAW_ICONS = 0x21A8, 0x2304, 0x2388
STATE, ORDER = 0x22D8, 0x23AC    # Where they find the popup's state and the order of the cards

# The battle files are loaded into the 8 MB heap. The loader asks for 45,056 bytes, and now for
# 72 KB more: two pages, and what was in video memory before.
FILE_LIMIT, BUFFERS = 0xB000, 3 * 0x6000
LOADER_SIZE = 0x023D5A3C
EXTRA = 0x1000    # Build 151: and 4 KB for the icons and lines on the page

# The code goes behind Build 142's memory. nds-bootstrap uses what comes after 0x027D8000.
CODE, GROW = 0x027D5000, 0x3000
API = ("update", "render")


def _literal(data, at, register, asm):
    """The word that "ldr register,[pc,#x]" at this place loads."""
    word = struct.unpack_from("<I", data, at)[0]
    offset = word & 0xFFF
    assert data[at:at + 4] == asm(f"ldr {register},[pc,#{offset}]", BASE + at)
    return struct.unpack_from("<I", data, at + 8 + offset)[0]


def hook(data, party, french, syms, asm):
    data = bytearray(data)
    size = len(data)
    list_at, count, length = struct.unpack_from("<III", data, 40)
    entries = struct.unpack_from(f"<{count}I", data, list_at)
    end = data[list_at + 4 * count:]
    assert end == b"P6-BUNDLE-END!!\0" and length == size <= FILE_LIMIT
    state, = struct.unpack_from("<I", data, STATE)
    order = _literal(data, ORDER, "r0", asm)
    assert _literal(data, UPDATE + 12, "r6", asm) == state
    assert data[UPDATE:UPDATE + 12] == asm("push {r4-r7,lr}; mov r4,r0; mov r5,r1", BASE + UPDATE)
    assert data[RENDER:RENDER + 4] == asm("push {r0-r4,lr}", BASE + RENDER)

    code = asm(f"""
        push {{r4-r7,lr}}
        sub sp,sp,#4
        mov r4,r0
        mov r5,r1
        adr r1,page
        ldr r12,update
        blx r12
        cmp r0,#0
        add sp,sp,#4
        popne {{r4-r7,pc}}
        mov r0,r4
        mov r1,r5
        pop {{r4-r7,lr}}
        push {{r3-r11,lr}}
        b 0x021735D4
    page:
        .word {state}, {BASE + DRAW_ICONS}, {order}, {BASE + FILE_LIMIT}, {party}, {int(french)}
    update:
        .word {syms["update"]}
    """, BASE + UPDATE)
    page = code.index(struct.pack("<II", state, BASE + DRAW_ICONS)) + UPDATE
    assert len(code) <= RENDER - UPDATE
    code += bytes(RENDER - UPDATE - len(code))
    code += asm(f"""
        push {{r0-r4,lr}}
        mov r0,sl
        ldr r1,page
        ldr r12,render
        blx r12
        pop {{r0-r4,lr}}
        add sp,sp,#0xbc
        b 0x021741B4
    page:
        .word {BASE + page}
    render:
        .word {syms["render"]}
    """, BASE + RENDER)
    assert len(code) <= DRAW_ICONS - UPDATE
    code += bytes(DRAW_ICONS - UPDATE - len(code))
    data[UPDATE:DRAW_ICONS] = code

    # The relocation list ends the file: 0 is a pointer into it, 1 a branch out of it.
    branches = [UPDATE + 14 * 4, RENDER + 7 * 4]
    for at, target in zip(branches, (0x021735D4, 0x021741B4)):
        assert data[at:at + 4] == asm(f"b {target}", BASE + at)
    pointers = [*range(page, page + 16, 4), RENDER + 8 * 4]
    assert struct.unpack_from("<I", data, pointers[-1])[0] == BASE + page
    entries = [e for e in entries if not UPDATE <= e & 0x3FFFFFFF < DRAW_ICONS]
    entries = sorted(entries + pointers + [1 << 30 | at for at in branches], key=lambda e: e & 0x3FFFFFFF)
    data[list_at:] = struct.pack(f"<{len(entries)}I", *entries) + end
    struct.pack_into("<II", data, 44, len(entries), len(data))
    assert len(data) <= FILE_LIMIT
    return bytes(data)


def _loader(arm9, table, blocks):
    """Where the loader's size is in the ARM9 file. The blocks are right before their table."""
    at = table
    for block, length, _ in reversed(blocks):
        at -= length
        if block <= LOADER_SIZE < block + length:
            return at + LOADER_SIZE - block
    raise AssertionError("loader")


def _table(arm9):
    """Where the addresses of the table are, the table, and the blocks the game copies at startup."""
    params = bytes(arm9).index(struct.pack("<I", 0xDEC00621)) - 0x1C
    start, stop = struct.unpack_from("<II", arm9, params)
    table = start - 0x02000000
    return params, table, [struct.unpack_from("<3I", arm9, table + i) for i in range(0, stop - start, 12)]


def resident(arm9, code, asm):
    """Adds the code to the last block the game copies into the extra memory at startup."""
    arm9 = bytearray(arm9)
    params, table, blocks = _table(arm9)
    start, where = table + 0x02000000, 12 * len(blocks)
    stop = start + where
    assert len(arm9) == stop - 0x02000000
    base, size, bss = blocks[-1]
    assert base + size == CODE and not bss and len(code) <= GROW
    loader = _loader(arm9, table, blocks)
    assert arm9[loader:loader + 4] == asm(f"mov r1,#{FILE_LIMIT}", LOADER_SIZE)
    arm9[loader:loader + 4] = asm(f"mov r1,#{FILE_LIMIT + BUFFERS}", LOADER_SIZE)
    struct.pack_into("<I", arm9, table + where - 8, size + GROW)
    struct.pack_into("<II", arm9, params, start + GROW, stop + GROW)
    arm9[table:table] = code + bytes(GROW - len(code))
    return bytes(arm9)


def more_room(arm9, asm):
    """Build 151"""
    arm9 = bytearray(arm9)
    _, table, blocks = _table(arm9)
    loader = _loader(arm9, table, blocks)
    assert arm9[loader:loader + 4] == asm(f"mov r1,#{FILE_LIMIT + BUFFERS}", LOADER_SIZE)
    arm9[loader:loader + 4] = asm(f"mov r1,#{FILE_LIMIT + BUFFERS + EXTRA}", LOADER_SIZE)
    return bytes(arm9)


def connect(data, before, after):
    """Build 151: the battle files call the page's new code."""
    data = bytearray(data)
    page = struct.unpack_from("<I", data, RENDER + 8 * 4)[0] - BASE
    for at, name in zip((page + 6 * 4, RENDER + 9 * 4), API):
        assert struct.unpack_from("<I", data, at)[0] == before[name]
        struct.pack_into("<I", data, at, after[name])
    return bytes(data)
