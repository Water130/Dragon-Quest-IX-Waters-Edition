# Historical Water’s Edition patch source. See README.md in this directory.
"""Allow the native command-record HP/MP binder to recognize seven ally IDs.

Not integrated into the builder yet. This does not allocate or expose an
extra menu row, change navigation, or enrol a combatant.
"""
from build_mod import asm
from party6_battle_ui_storage import ENTRY as UI_ENTRY
from party6_battle_records import PHYSICAL

ENTRY=0x023d6800
COMPACT_LOOKUP=0x023d6a00
IDS=0x023d6a80

def compiled():
    code=asm('''
        cmp r5,#4
        movlo r0,#1
        blo done
        cmp r5,#233
        cmpne r5,#234
        cmpne r5,#206
        moveq r0,#1
        movne r0,#0
      done:
        b 0x021710e8
    ''',ENTRY)
    assert len(code)<=0x80
    compact=asm(f'''
        cmp r1,#7
        movhs r0,#0
        bxhs lr
        push {{r1,lr}}
        ldr r2,={IDS}
        ldrb r1,[r2,r1]
        bl {UI_ENTRY['lookup']}
        pop {{r1,pc}}
        .ltorg
    ''',COMPACT_LOOKUP)
    assert len(compact)<=0x80
    return [(ENTRY,code),(COMPACT_LOOKUP,compact),(IDS,bytes(PHYSICAL))]

def patches():
    a=0x021710d0
    out=[('overlay0',a,asm(f'b {ENTRY}',a),asm('cmp r5,#0',a))]
    # These two callers take their identity directly from U+6c. That array
    # contains record indices, unlike the physical IDs consumed by the public
    # lookup. Indices 0..3 happened to equal physical IDs in the original game.
    out += [('overlay0',a,asm(f'bl {COMPACT_LOOKUP}',a),asm('bl 0x02161318',a))
            for a in (0x02174fe4,0x0217551c)]
    return out
