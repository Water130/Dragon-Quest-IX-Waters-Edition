# Historical Water’s Edition patch source. See README.md in this directory.
"""Extend the filtered ally-list scratch buffer, retaining output capacity.

Native filters still decide encounter membership, death, special events and
guest exclusion. Existing callers with four-short buffers remain bounded.
"""
from build_mod import asm
from party6_battle_records import BASE
from party6_order import SIDE

ENTRY=dict(start=BASE+0x840,order=BASE+0x880)

def compiled():
    code=asm('''
        cmp r2,#0
        movle r0,#0
        bxle lr
        push {r4-r11,lr}
        b 0x0215ea00
    ''',ENTRY['start'])
    order=asm(f'''
        push {{r2-r4,lr}}
        ldr r4,={SIDE}
        ldrb r2,[r4,#7]
        cmp r2,#1
        bne native
        ldrb r2,[r4,#6]
        cmp r2,#6
        bhi native
        mov r0,#0
      loop:
        cmp r0,r2
        bhs guest
        ldrb r3,[r4,r0]
        strb r3,[r1,r0]
        add r0,r0,#1
        b loop
      guest:
        mov r3,#206
        strb r3,[r1,r0]
        add r0,r0,#1
        pop {{r2-r4,pc}}
      native:
        pop {{r2-r4,lr}}
        b 0x020114fc
        .ltorg
    ''',ENTRY['order'])
    assert len(code)<=0x40 and len(order)<=0x100
    return [(ENTRY['start'],code),(ENTRY['order'],order)]

def patches():
    specs=[(0x0215e9fc,f'b {ENTRY["start"]}','push {r4-r11,lr}'),
           (0x0215ea00,'sub sp,sp,#0x1c','sub sp,sp,#0x14'),
           (0x0215ea20,f'bl {ENTRY["order"]}','bl 0x020114fc'),
           (0x0215eb14,'add sp,sp,#0x1c','add sp,sp,#0x14')]
    return [('overlay0',a,asm(new,a),asm(old,a)) for a,new,old in specs]
