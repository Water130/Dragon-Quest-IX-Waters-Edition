# Historical Water’s Edition patch source. See README.md in this directory.
"""Defer RAM for unused actors, with their VRAM reserved before map setup.

Overlay 17 tests game-state byte +4 == 2 at 0218C018 before choosing the
opening ev21500 scene. Its 0x40400 event heap cannot coexist with the extra
0x116B0 actor arenas. This gate runs before both RAM and VRAM reservations;
the normal initializer materializes RAM on first access to extra slots.
"""
from build_mod import asm

ADDRESS = 0x023dc800
LIMIT = 0x40


def compiled():
    code = asm('''
        ldr r0,=0x0200f3a0
        ldr r0,[r0]
        ldrb r0,[r0,#4]
        cmp r0,#2
        mov r0,r10
        beq deferred
        bl 0x023dc000
        b resume
      deferred:
        bl 0x023dc008
      resume:
        add r0,r10,#0x2a8
        b 0x021a03e8
        .ltorg
    ''', ADDRESS)
    assert len(code) <= LIMIT
    return code


def original():
    return asm('''
        mov r0,r10
        bl 0x023dc000
        add r0,r10,#0x2a8
        b 0x021a03e8
    ''', ADDRESS)
