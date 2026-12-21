# Historical Water’s Edition patch source. See README.md in this directory.
"""Keep the automatic guest in ordinary battles with any permanent count.

The opening's scripted actor 1 retains its separate native constructor. This
path captures only an existing field guest 206 with a native fighter flag.
The already-authored 1..6 member UI bundles initialize the isolated guest.
"""
from build_mod import asm
from party6_battle_loader import LOAD,compiled as loader
from party6_campaign_memory import MODEL_ALLOC
from party6_palette_pool import BASE
EXTENDED_LOAD=BASE+0xa00

def compiled():
    return loader(load_address=EXTENDED_LOAD,all_guest_sizes=True,allocator=MODEL_ALLOC)[:1]

def patches():
    return [(LOAD,asm(f'b {EXTENDED_LOAD}',LOAD),asm('push {r4-r8,lr}',LOAD)),
        (0x23d6ee8,asm('tst r0,#0x3f00',0x23d6ee8),asm('tst r0,#0x3000',0x23d6ee8))]
