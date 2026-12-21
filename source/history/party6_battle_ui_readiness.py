# Historical Water’s Edition patch source. See README.md in this directory.
"""Experimental full-record pending-command flags for the six-row UI.

No changes to the legacy four-byte party arrays. The existing setters keep
their HP/death behavior and now visit the independent seven-record order.
The engine's controlled-party pending check visits the six permanent records;
the seventh record remains reserved for an automatic guest, not a player slot.
Requires UI storage and selection modules. Not included in the ROM builder.
"""
from build_mod import asm
from party6_battle_ui_storage import RECORDS, STRIDE
from party6_battle_ui_selection import BASE as SELECTION, ORDER_OFFSET

BASE = 0x023d6d00
SIZE = 0x2f0
ORDER = SELECTION + ORDER_OFFSET

# Native operations still add 0x6c when fetching a compact record index.
SCANS = (
    (0x0217fc18, 'r2', 'r3', 'r0', 0x0217fc6c, 'r3'),
    (0x0217fc8c, 'r3', 'r4', 'r0', 0x0217fcb4, 'r4'),
    (0x0217fce4, 'r2', 'lr', 'r0', 0x0217fd08, 'lr'),
    (0x0217fd28, 'r3', 'r4', 'r0', 0x0217fd50, 'r4'),
    (0x0217fd94, 'r6', 'r1', 'r0', 0x0217fdcc, 'r1'),
    (0x0217fdec, 'ip', 'r5', 'r0', 0x0217fe1c, 'r5'),
    (0x0217fed0, 'r3', 'lr', 'r0', 0x0217fee4, 'lr'),
    (0x0217ff04, 'ip', 'r5', 'r0', 0x0217ff24, 'r5'),
    # Dispatch the selected character's input to its stable record as well.
    (0x0217f074, 'r2', 'r8', 'r6', 0x0217f2e4, 'r8'),
    (0x021745a0, 'r0', 'r4', 'r5', 0x021745c0, 'r4'),
    (0x021745e0, 'r0', 'r6', 'r5', 0x02174604, 'r6'),
    (0x02174670, 'r0', 'r6', 'r7', 0x021746c8, 'r6'),
    (0x021746e8, 'r2', 'r4', 'r7', 0x02174728, 'r4'),
)


def compiled(base=BASE):
    out = []
    for i, (at, dst, index, parent, bound, counter) in enumerate(SCANS):
        code = asm(f'ldr {dst},={ORDER-0x6c}; add {dst},{dst},{index}; b {at+4}; .ltorg', base+i*16)
        assert len(code) == 16
        out.append((base+i*16, code))
    out.append((base+0x100, asm(f'''
        push {{r4-r6,lr}}
        ldr r4,={RECORDS}
        ldr r5,={STRIDE}
        mov r6,#6
        mov r0,#0
      row:
        ldr r1,[r4,#0x4c]
        cmp r1,#0
        blt next
        ldrb r1,[r4,#0x24]
        tst r1,#1
        movne r0,#1
      next:
        add r4,r4,r5
        subs r6,r6,#1
        bne row
        pop {{r4-r6,pc}}
        .ltorg
    ''', base+0x100)))
    # 217fb98 is the engine readiness gate. 217fe30 above is its separate
    # visual pending-flag query, not the turn-start decision.
    out.append((base+0x180, asm(f'''
        push {{r4-r8,lr}}
        ldr r4,={RECORDS}
        ldr r5,={STRIDE}
        mov r6,#6
        mov r7,#0
      row:
        ldr r0,[r4,#0x4c]
        cmp r0,#0
        blt next
        mov r0,r4
        bl 0x0217f464
        orr r7,r7,r0
      next:
        add r4,r4,r5
        subs r6,r6,#1
        bne row
        mov r0,r7
        pop {{r4-r8,pc}}
        .ltorg
    ''', base+0x180)))
    assert max(a+len(b) for a,b in out) <= base+SIZE
    return out


def patches(base=BASE):
    specs = []
    for i, (at, dst, index, parent, bound, counter) in enumerate(SCANS):
        specs.extend(((at, f'b {base+i*16}', f'add {dst},{parent},{index}'),
                      (bound, f'cmp {counter},#7', f'cmp {counter},#4')))
    specs.append((0x0217fe30, f'b {base+0x100}', 'push {r3-r11,lr}'))
    specs.append((0x0217fb98, f'b {base+0x180}', 'push {r4-r8,lr}'))
    result=[('overlay0', at, asm(new,at), asm(old,at)) for at,new,old in specs]
    return result
