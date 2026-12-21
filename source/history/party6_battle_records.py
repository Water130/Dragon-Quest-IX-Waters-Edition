# Historical Water’s Edition patch source. See README.md in this directory.
"""Relocated combat records, with seven disjoint ally slots.

This foundation does not activate the extra battle participants. Entry masks,
commands, formations, rewards and the story-guest allocator are separate work.
Keep physical IDs stable: 0..3, 233, 234 and the dedicated guest CE.
"""
from build_mod import asm

BASE = 0x023d9000
RECORDS = BASE + 0xb00
STRIDE = 0x70
CAPACITY = 7
PHYSICAL = (0, 1, 2, 3, 233, 234, 206)
ENTRY = dict(slot=BASE, reset=BASE+0x80, base=BASE+0xc0,
             bind=BASE+0x100, guest_legacy=BASE+0x180)


def compiled():
    values = []
    def emit(name, source, limit):
        code = asm(source, ENTRY[name])
        assert len(code) <= limit, (name, len(code))
        values.append((ENTRY[name], code))
    emit('slot', '''
        cmp r0,#4
        bxlo lr
        cmp r0,#233
        moveq r0,#4
        bxeq lr
        cmp r0,#234
        moveq r0,#5
        bxeq lr
        cmp r0,#206
        moveq r0,#6
        mvnne r0,#0
        bx lr
    ''', 0x80)
    emit('reset', f'''
        ldr r0,={RECORDS}
        mov r2,#{STRIDE*CAPACITY}
        b 0x021602fc
        .ltorg
    ''', 0x40)
    emit('base', f'''
        ldr r0,={RECORDS}
        b 0x021650e0
        .ltorg
    ''', 0x40)
    emit('bind', f'''
        push {{r0,r2,r3,r12,lr}}
        mov r0,r7
        bl {ENTRY['slot']}
        cmp r0,#0
        movlt r1,#0
        blt done
        ldr r1,={RECORDS}
        mov r2,#{STRIDE}
        mla r1,r0,r2,r1
      done:
        pop {{r0,r2,r3,r12,pc}}
        .ltorg
    ''', 0x80)
    # Preserve the current special-encounter NPC behavior while relocating its
    # old slot-1 record too. Moving that NPC to CE is NOT implemented here.
    emit('guest_legacy', f'''
        ldr r1,={RECORDS+STRIDE}
        b 0x02166f58
        .ltorg
    ''', 0x40)
    values.append((RECORDS, bytes(STRIDE*CAPACITY)))
    return values


def patches():
    specs = [
        (0x021602f0, f'b {ENTRY["reset"]}', 'add r0,r10,#0x3c'),
        (0x021650d8, f'b {ENTRY["base"]}', 'add r0,r10,#0x3c'),
        (0x0216524c, f'bl {ENTRY["bind"]}', 'mla r1,r7,r2,r1'),
        (0x02166f50, f'b {ENTRY["guest_legacy"]}', 'add r0,r9,#0xac'),
    ]
    return [('overlay0', a, asm(new,a), asm(old,a)) for a,new,old in specs]
