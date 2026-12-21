# Historical Water’s Edition patch source. See README.md in this directory.
from preimages import expected_hex
"""Keep a matching extended party during the native battle order lock.

Run python -B tools/locked_order126.py [v125-or-v126.nds] for an ARM-only
regression test. No native save, ROM or emulator profile is written.
"""
import hashlib
import itertools
import json
import struct
import sys
from pathlib import Path


ORDER, COPY, EXIT = 0x023DB000, 0x023DB060, 0x023DB86C
CHECK, PUBLISH, MORE = 0x023DB890, 0x023DBA40, 0x023DBAC8
SIDE, ACTORS, FLAGS = 0x023DBF00, 0x023DFA60, 0x02114E04
ORIGINAL = bytes.fromhex(expected_hex(44, "1f31a94c412ad00deb984115c9134f8cbcd94531990212b6478110ba7c7e723f"))
ORDER_SHA = '26236de060650e81a757bf9dbed2ab36c956cf061682f6a86eef13c382a1cca3'


def patches():
    """Return ARM9 autoload replacements as (virtual address, before, after)."""
    from build_mod import asm
    # 0x023db040 sends all unlocked calls past this block to 0x023db078.
    # The unmodified BL at +48 gives r0=GameState+0x2a04. Preserve it.
    # The caller provides six u32s at r9 and a separate count at r8.
    # r4-r11 are saved on entry and restored at EXIT. No added calls, pushes
    # or global writes. r1-r3 and ip are volatile, ignored by both callers.
    copy = asm(f"""
        add r10,r0,#0xf00
        add r10,r10,#0x78
        ldrb r1,[r10,#4]
        cmp r1,#4
        bhs {CHECK}
        str r1,[r8]
      loop:
        subs r1,r1,#1
        ldrbpl r2,[r10,r1]
        strpl r2,[r9,r1,lsl #2]
        bpl loop
        b {EXIT}
    """, ORDER+0x4C)
    # Free tail between the relocated order literals and the writer.
    # Native length >4 is malformed: limit reads to its four physical slots.
    # SIDE holds a count byte followed by a validity byte (little endian).
    # Match the four-byte projection, including any extras in the middle.
    # Do not require actors to be visible on the field during a battle.
    scan = CHECK + 16*4
    check = asm(f"""
        movhi r1,#4
        bhi {COPY}
        ldr r2,={SIDE}
        ldrh r3,[r2,#6]
        sub r3,r3,#0x100
        sub r5,r3,#5
        cmp r5,#1
        bhi {COPY}
        ldr r5,[r2]
        ldr r6,[r10]
        cmp r5,r6
        bne {COPY}
        mov r5,#0
        mov r6,#0
        add r4,r4,#8
        ldr r11,={ACTORS-16}
        ldrb ip,[r2,r5]
        cmp ip,#3
        ldrls r7,[r4,ip,lsl #2]
        bls {MORE}
        sub ip,ip,#233
        cmp ip,#1
        bhi {COPY}
        add ip,ip,#4
        ldr r7,[r11,ip,lsl #2]
        b {MORE}
        .ltorg
    """, CHECK)
    # A pointer must be aligned inside the 8 MiB DS address range.
    # Only IDs 0..3,233,234 are legal, and none can occur twice.
    more = asm(f"""
        tst r7,#3
        lsreq r7,r7,#23
        cmpeq r7,#4
        bne {COPY}
        mov r7,#1
        tst r6,r7,lsl ip
        bne {COPY}
        orr r6,r6,r7,lsl ip
        add r5,r5,#1
        cmp r5,r3
        blo {scan}
        mov r10,r2
        mov r1,r3
        b {COPY}
    """, MORE)
    if (len(copy) != len(ORIGINAL) or CHECK+len(check) > ORDER+0x900 or
            MORE+len(more) > ORDER+0xB00):
        raise ValueError('Order patch exceeds its reserved ARM9 routine')
    return [(ORDER+0x4C, ORIGINAL, copy), (CHECK, bytes(len(check)), check),
            (MORE, bytes(len(more)), more)]
