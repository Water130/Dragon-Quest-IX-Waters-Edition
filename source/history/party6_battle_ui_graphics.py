# Historical Water’s Edition patch source. See README.md in this directory.
"""Map sparse ally identities onto the four native graphical resource banks.

Experimental: not installed by build_party6. U+6c still has four visible
record indices. The stable seven command records retain real actor IDs.
Code may be relocated into a private SDK allocation for isolated tests.
"""
from build_mod import asm
from party6_battle_ui_storage import RECORDS, STRIDE

BASE = 0x023d5000
SIZE = 0x1000

# Instruction, destination, physical-ID register, UI register, resource offset.
SITES = [
    (0x02173d38, 1, 8, 10, 2),
    (0x02174084, 0, 8, 10, 2),
    (0x02174388, 1, 6, 7, 0x5c),
    (0x021743cc, 0, 6, 7, 0x5c),  # conditional ADDNE
    (0x021747c4, 0, 4, 5, 0x20),
    (0x02174860, 0, 4, 5, 0x24),
    (0x02180d5c, 1, 1, 10, 0x44),
    (0x02181200, 12, 1, 5, 0x24),
    (0x0218121c, 2, 1, 5, 0x48),
    (0x021812c8, 12, 6, 7, 2),
    (0x02181320, 2, 6, 7, 0x20),
    (0x02181334, 0, 6, 7, 0x5c),
    (0x02180dc4, 1, 9, 10, 0),  # load record ID, then select its OAM bank
]


def compiled(base=BASE):
    out = []
    def emit(offset, source, size):
        code = asm(source, base+offset)
        assert len(code) <= size, (hex(offset), len(code), size)
        out.append((base+offset, code))

    # Native IDs retain their banks, even during initial resource construction.
    # A visible extra takes the nth unoccupied bank, in visible extra order.
    # Unknown, invisible and oversized identities return -1, never bank zero.
    emit(0, f'''
        push {{r1-r8,lr}}
        cmn r1,#23
        cmnne r1,#22
        cmnne r1,#50
        andeq r1,r1,#255
        cmp r1,#4
        movlo r0,r1
        blo done
        cmp r1,#233
        cmpne r1,#234
        cmpne r1,#206
        bne absent
        add r2,r0,#0x6c
        mov r3,#0
        mov r4,#0
        mov r5,#0
        mvn r6,#0
        ldr r7,={RECORDS}
        ldr r8,={STRIDE}
      scan:
        ldrb r0,[r2,r3]
        cmp r0,#7
        bhs next
        mla r0,r8,r0,r7
        ldr r0,[r0,#0x4c]
        cmp r0,#4
        movlo ip,#1
        orrlo r4,r4,ip,lsl r0
        blo next
        cmp r0,#233
        cmpne r0,#234
        cmpne r0,#206
        bne next
        cmp r0,r1
        moveq r6,r5
        add r5,r5,#1
      next:
        add r3,r3,#1
        cmp r3,#4
        blo scan
        cmp r6,#0
        blt absent
        mov r0,#0
        mov r2,#1
      bank:
        tst r4,r2,lsl r0
        bne occupied
        cmp r6,#0
        beq done
        sub r6,r6,#1
      occupied:
        add r0,r0,#1
        cmp r0,#4
        blo bank
      absent:
        mvn r0,#0
      done:
        pop {{r1-r8,pc}}
        .ltorg
    ''', 0x180)

    for i, (at,dst,physical,ui,offset) in enumerate(SITES):
        dereference='ldr r1,[r1,#0x4c]' if at==0x02180dc4 else ''
        emit(0x200+i*0x60, f'''
            push {{r0-r12,lr}}
            mrs ip,cpsr
            push {{ip,lr}}
            ldr r0,[sp,#{8+ui*4}]
            ldr r1,[sp,#{8+physical*4}]
            {dereference}
            bl {base}
            add r0,r0,#{offset}
            str r0,[sp,#{8+dst*4}]
            pop {{ip,lr}}
            msr cpsr_f,ip
            pop {{r0-r12,lr}}
            b {at+4}
        ''', 0x60)

    # Guard drawing routines before any resource arithmetic. Their original
    # entry has no flags contract; all argument/callee registers are preserved.
    for i,(at,original) in enumerate(GUARDED):
        emit(0x700+i*0x60, f'''
            push {{r0-r3,ip,lr}}
            bl {base}
            cmp r0,#0
            pop {{r0-r3,ip,lr}}
            movlt r0,#0
            bxlt lr
            {original}
            b {at+4}
        ''',0x60)

    # Private resource refresh: reuse the native class/level bitmap uploader,
    # with its exact stack frame. Skip the native early visible-row shortcut.
    emit(0x880, f'''
        push {{r0-r3,ip,lr}}
        bl {base}
        cmp r0,#0
        pop {{r0-r3,ip,lr}}
        bxlt lr
        push {{r3-r9,lr}}
        sub sp,sp,#0x28
        mov r4,r1
        mov r5,r0
        b 0x021747ac
    ''',0x80)
    return out


GUARDED = [
    (0x02174324, 'push {r3-r9,lr}'),
    (0x021811f4, 'push {r3-r5,lr}'),
    (0x0218124c, 'push {r3-r8,lr}'),
]


def patches(base=BASE):
    out=[]
    for i,(at,dst,physical,ui,offset) in enumerate(SITES):
        cond='ne' if at==0x021743cc else ''
        old=asm(f'add{cond} r{dst},r{physical},#{offset}',at)
        if at==0x02180dc4:old=asm('ldr r1,[r9,#0x4c]',at)
        out.append(('overlay0',at,asm(f'b{cond} {base+0x200+i*0x60}',at),old))
    for i,(at,original) in enumerate(GUARDED):
        out.append(('overlay0',at,asm(f'b {base+0x700+i*0x60}',at),asm(original,at)))
    # This status-icon call passed a compact record index, whereas the other
    # branch and the native public callee expect a physical actor identity.
    at=0x02173d94
    out.append(('overlay0',at,asm('mov r1,r8',at),asm('ldrsb r1,[r0,r7]',at)))
    return out
