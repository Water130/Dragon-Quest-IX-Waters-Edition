# Historical Water’s Edition patch source. See README.md in this directory.
"""Bounds checks for Water's two ARM9 3D palette upload paths.

Run with Python -B and an optional v123/v124 .nds path for the isolated tests.
Import patches() to obtain (autoload VA, expected bytes, replacement) triples.
"""
import struct
from pathlib import Path

from build_mod import ROOT, asm
import party6_minimap_dots as dots
from party6_palette_pool import UPLOAD, TABLE

QUEUE = 0x027CB5E0           # v114's three TexPltt requests only
PHYSICAL = UPLOAD + 0x44     # after v8 logical-to-physical translation
CHECK = 0x023D55D0           # after the final world-map dot stub, before RELEASE
BANK = 0x02111268            # GX_BeginLoadTexPltt saves the mask here until End
SIZE = 0x4000


def patches():
    # These three callers use the mod's fixed 16 KiB physical lease pool.
    # Keep the v115 invalid transfer ID (-1), even for a failed PlttKey.
    # Test length against remaining capacity to avoid 32-bit wraparound.
    before = asm('cmp r2,#0x4000; blo 0x020dc0f0; mvn r0,#0; bx lr', QUEUE)
    queued = asm('''
        cmp r2,#0x4000; bhs blocked;
        rsb r12,r2,#0x4000; cmp r3,r12; bls 0x020dc0f0;
      blocked:
        mvn r0,#0; bx lr
    ''', QUEUE)
    assert len(before) <= len(queued) <= 0x20
    # The native upload is shared by other scenes. Only enforce 16 KiB when
    # F or G alone is selected. E and combined banks can legitimately be larger.
    # Test after REMAP_RANGE so logical character-creation offsets still work.
    # Unmatched translations already return to LR with the source in r0.
    direct = asm(f'''
        rsbs r12,r1,#0x4000; cmphs r12,r2; bhs native;
        ldr r12,={BANK}; ldr r12,[r12];
        cmp r12,#0x20; cmpne r12,#0x40; bxeq lr;
      native:
        push {{r4-r6,lr}}; b 0x020c66d0; .ltorg
    ''', CHECK)
    assert CHECK + len(direct) <= dots.GAP_A_LIMIT
    for pc, code in dots.sec4_compiled():
        assert pc + len(code) <= CHECK or pc >= CHECK + len(direct)
    return [
        (CHECK, bytes(len(direct)), direct),
        (PHYSICAL, asm('push {r4-r6,lr}', PHYSICAL), asm(f'b {CHECK}', PHYSICAL)),
        (QUEUE, before.ljust(len(queued), b'\0'), queued),
    ]
