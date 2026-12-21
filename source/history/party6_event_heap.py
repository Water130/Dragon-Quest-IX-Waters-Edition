# Historical Water’s Edition patch source. See README.md in this directory.
"""Measured budget for the native Patty arrival event, private candidate.

The engine reloads overlay1/evluida.stb after the recruitment service closes.
Its generic 0x40400 reservation cannot fit alongside six models and guest CE.
The measured scene uses about 79 KiB; 0x20400 leaves over 50 KiB. Only this
exact script and unmodified default request are adjusted. Other events retain
their original budgets. Full-language/menu validation remains mandatory.
"""
import json
from build_mod import ROOT,asm

BASE=0x023dfd00
NAME=BASE+0x100
HEAP_SIZE=0x20400
ADDRESS=0x02155084
meta=json.loads((ROOT/'analysis/rom_inventory.json').read_text())
ovbase=next(o['ramAddress'] for o in meta['overlays'] if o['id']==1)
raw=(ROOT/'analysis/overlay_001.bin').read_bytes()

def compiled():
    code=asm(f'''
        ldr r12,=0x40400
        cmp r7,r12
        bne original
        push {{r4,lr}}
        add r0,r10,#0x3e
        ldr r1,={NAME}
        mov r2,#12
        bl 0x02001aec
        cmp r0,#0
        bne restore
        ldr r7,={HEAP_SIZE}
        mov r0,r7
        bl 0x020a0cd4
      restore:
        pop {{r4,lr}}
      original:
        ldr r0,=0x02114e20
        b {ADDRESS+4}
        .ltorg
    ''',BASE)
    assert len(code)<=0x100
    return [(BASE,code),(NAME,b'evluida.stb\0\0')]

def patches():
    old=raw[ADDRESS-ovbase:ADDRESS-ovbase+4]
    assert old==asm('ldr r0,[pc,#0x1f4]',ADDRESS)
    return [('overlay1',ADDRESS,asm(f'b {BASE}',ADDRESS),old)]
