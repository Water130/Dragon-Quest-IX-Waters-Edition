# Historical Water’s Edition patch source. See README.md in this directory.
"""v124 resident guest heap fix. Exposes checked byte pairs for the builder.

The eight field NPC backings belong to the game. Keep them allocated while
their frame heaps are offline, then re-initialise them at the same addresses.
The three temporary model pools use the existing optional 8 MiB model heap.
POOLS already checks all three results and rolls back a partial construction.
No new autoload region, ROM file access for writing or save data changes.
"""
import struct

from build_mod import asm
import party6_battle_guest as guest
from party6_campaign_memory import MODEL_ALLOC

CHECK = 0x023DBEAC       # tail of guest.POOLS, before SIDE at 023DBF00
HELD = 0x023DC8D0        # eight words within guest.REBUILD, before 023DC900
POOL_CALLS = (0x023DBE0C, 0x023DBE44, 0x023DBE6C)


def patches():
    """Return (resident VA, expected v123 bytes, replacement) triples."""
    src = dict(guest.compiled())
    assert guest.POOLS + len(src[guest.POOLS]) == CHECK
    assert guest.REBUILD + len(src[guest.REBUILD]) == HELD

    # Check every field frame heap before touching NPCs. Refuse an incomplete
    # layout via ACTIVATE's existing early return. CLEANUP releases the capture.
    # After the first four descriptors, skip 0x27C - (0xD8 + 4*20) bytes.
    check = asm(f'''
        ldr r0,[r4,#8]; add r0,r0,#0xd8; mov r1,#8;
      loop:
        ldr r2,[r0],#20;
        cmp r2,#0x02000000; blo 0x023dc9d8;
        cmp r2,#0x02700000; bhs 0x023dc9d8;
        ldr r3,[r2,#0x1c]; sub r3,r3,r2;
        cmp r1,#4; movhi r12,#0x2c80; movls r12,#0x400;
        cmp r3,r12; bne 0x023dc9d8;
        subs r1,r1,#1; beq {guest.EVICT};
        cmp r1,#4; addeq r0,r0,#0x154; b loop
    ''', CHECK)
    assert CHECK + len(check) <= guest.POOLS + guest.SLOTS[guest.POOLS]

    # EVICT still detaches the eight frame heaps from the native heap registry.
    # Instead of freeing the backings, save them in groups of four in field
    # order. r6 counts 4..1, r7 is 0 then 1. The original LDR stays in place.
    save_at = 0x023DA4F8
    save = asm('sub r1,r6,r7,lsl #2; str r4,[r0,-r1,lsl #2]', save_at)
    assert len(save) == 8
    assert src[guest.EVICT][-4:] == struct.pack('<I', guest.ROOT)

    # Both CLEANUP and ROLLBACK call REBUILD. No further allocation is needed.
    # Clear each temporary pointer as ownership returns to the game.
    rebuild = asm(f'''
        push {{r4-r8,lr}}; ldr r8,={guest.STATE}; ldr r8,[r8,#8];
        add r4,r8,#0xd8; mov r5,#8; mov r6,#0x2c80; ldr r7,={HELD};
      loop:
        ldr r1,[r7]; mov r0,#0; str r0,[r7],#4;
        mov r0,r4; mov r2,r6; bl 0x02032500;
        add r4,r4,#20; subs r5,r5,#1; beq done;
        cmp r5,#4; addeq r4,r8,#0x27c; moveq r6,#0x400; b loop;
      done:
        bl 0x02027cb4; add r1,r8,#0xd8; add r2,r8,#0x27c; bl 0x020288a4;
        pop {{r4-r8,pc}}; .ltorg
    ''', guest.REBUILD)
    assert len(rebuild) <= HELD - guest.REBUILD
    assert HELD + 32 <= guest.REBUILD + guest.SLOTS[guest.REBUILD]
    changes = [
        (save_at, asm('mov r1,r4; bl 0x02012db4', save_at), save),
        (0x023DA52C, struct.pack('<I', guest.ROOT), struct.pack('<I', HELD + 16)),
        (CHECK, bytes(len(check)), check),
        (guest.REBUILD, src[guest.REBUILD] + bytes(32),
         rebuild.ljust(HELD - guest.REBUILD + 32, b'\0')),
        (0x023DC9A8, asm(f'bl {guest.EVICT}', 0x023DC9A8), asm(f'bl {CHECK}', 0x023DC9A8)),
    ]
    for pc in POOL_CALLS:
        changes.append((pc, asm('bl 0x02012d98', pc), asm(f'bl {MODEL_ALLOC}', pc)))
    for pc, before, after in changes:
        assert len(before) == len(after) and 0x023D6000 <= pc < pc+len(before) <= 0x023E0000
        start = max(a for a in src if a <= pc)
        expected = src[start].ljust(guest.SLOTS[start], b'\0')
        assert expected[pc-start:pc-start+len(before)] == before, hex(pc)
    return sorted(changes)
