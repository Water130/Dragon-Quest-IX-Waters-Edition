# Historical Water’s Edition patch source. See README.md in this directory.
"""Private object-creation prototype using an external object namespace.

Applied only by the private build_party6 candidate. Native identity isolation
and field following are tested; recruitment, battle and saves remain separate.
"""
import struct,json
from party6_runtime import BASE,STATE,asm

IDS=(233,234)
LIVES=(BASE+0x2400,BASE+0x2e00)
PIECES=BASE+0x3a00
ACTORS=PIECES+0x60
START=IDS[0]*12+19
ENTRY=dict(live_by_id=BASE+0xe00,free_live=BASE+0xf00,live_by_slot=BASE+0x1000,
           set_object=BASE+0x1080,get_object=BASE+0x1100,clear_object=BASE+0x1180,
           resource_state=BASE+0x1200,draw_advance=BASE+0x200,
           child_byte=BASE+0x240,clear_all=BASE+0x300,factory=BASE+0x350)
HOOKS={0x02010900:('live_by_id','08402de9'),0x02010964:('free_live','00c0a0e3'),
       0x020108e8:('live_by_slot','740080e2'),0x0200fd48:('set_object','010180e0'),
       0x0200fd80:('get_object','000051e3'),0x0200fd58:('clear_object','010180e0'),
       0x0219219c:('resource_state','000051e3'),
       0x0218eaa4:('draw_advance',asm('add r5,r5,#1',0x0218eaa4).hex()),
       0x0218ed60:('child_byte',asm('ldrb r1,[r1,r7]',0x0218ed60).hex()),
       0x0200fd68:('clear_all','0cc09fe5'),
       0x0218f064:('factory','f84f2de9')}

def canonical(reg):
    # Only the two designated actor bytes have a signed alias. In particular,
    # FF / -1 remains absent and no other negative value becomes a valid ID.
    return f'cmn {reg},#23; moveq {reg},#233; cmn {reg},#22; moveq {reg},#234;'

def object_pointer_address(gs, physical):
    if physical in IDS:return ACTORS+4*IDS.index(physical)
    assert 0<=physical<233
    return gs+8+physical*4

def compiled():
    result=[]
    def emit(n,s,maxlen):
        code=asm(s,ENTRY[n]);assert len(code)<=maxlen,(n,len(code))
        result.append((ENTRY[n],code))
    emit('live_by_id',f'''
        {canonical('r1')}
        cmp r1,#4
        blo native
        cmp r1,#{IDS[0]}
        beq extra0
        cmp r1,#{IDS[1]}
        bne absent
        ldr r0,={LIVES[1]}
        b check
      extra0:
        ldr r0,={LIVES[0]}
      check:
        add r2,r0,#0x500
        ldrsh r2,[r2,#0x68]
        cmp r1,r2
        bx eq,lr
      absent:
        mov r0,#0
        bx lr
      native:
        push {{r3,lr}}
        b 0x02010904
        .ltorg
    '''.replace('bx eq,lr','bxeq lr'),0x100)
    emit('free_live',f'''
        push {{r4,lr}}
        mov r12,#0
        bl 0x02010968
        cmp r0,#0
        popne {{r4,pc}}
        ldr r0,={LIVES[0]}
        add r1,r0,#0x500
        ldrsh r1,[r1,#0x68]
        cmp r1,#0
        poplt {{r4,pc}}
        ldr r0,={LIVES[1]}
        add r1,r0,#0x500
        ldrsh r1,[r1,#0x68]
        cmp r1,#0
        movge r0,#0
        pop {{r4,pc}}
        .ltorg
    ''',0x100)
    emit('live_by_slot',f'''
        cmp r1,#4
        ldreq r0,={LIVES[0]}
        bxeq lr
        cmp r1,#5
        ldreq r0,={LIVES[1]}
        bxeq lr
        add r0,r0,#0x74
        b 0x020108ec
        .ltorg
    ''',0x80)
    emit('set_object',f'''
        push {{r3,r12}}
        {canonical('r1')}
        sub r3,r1,#{IDS[0]}
        cmp r3,#2
        ldrlo r0,={ACTORS}
        blo store
        ldr r12,={START}
        sub r3,r1,r12
        cmp r3,#24
        bhs native
        ldr r0,={PIECES}
      store:
        str r2,[r0,r3,lsl #2]
        strh r1,[r2,#4]
        pop {{r3,r12}}
        bx lr
      native:
        pop {{r3,r12}}
        add r0,r0,r1,lsl #2
        b 0x0200fd4c
        .ltorg
    ''',0x80)
    emit('get_object',f'''
        push {{r3,r12}}
        {canonical('r1')}
        sub r3,r1,#{IDS[0]}
        cmp r3,#2
        ldrlo r0,={ACTORS}
        blo read
        ldr r12,={START}
        sub r3,r1,r12
        cmp r3,#24
        bhs native
      extra:
        ldr r0,={PIECES}
      read:
        ldr r0,[r0,r3,lsl #2]
        pop {{r3,r12}}
        bx lr
      native:
        pop {{r3,r12}}
        cmp r1,#0
        b 0x0200fd84
        .ltorg
    ''',0x80)
    emit('clear_object',f'''
        push {{r2,r3,r12}}
        {canonical('r1')}
        sub r3,r1,#{IDS[0]}
        cmp r3,#2
        ldrlo r0,={ACTORS}
        blo clear
        ldr r12,={START}
        sub r3,r1,r12
        cmp r3,#24
        bhs native
        ldr r0,={PIECES}
      clear:
        mov r2,#0
        str r2,[r0,r3,lsl #2]
        pop {{r2,r3,r12}}
        mov r1,#0
        bx lr
      native:
        pop {{r2,r3,r12}}
        add r0,r0,r1,lsl #2
        b 0x0200fd5c
        .ltorg
    ''',0x80)
    emit('resource_state',f'''
        cmp r1,#{IDS[0]}
        ldreq r0,={STATE+0xe0}
        bxeq lr
        cmp r1,#{IDS[1]}
        ldreq r0,={STATE+0xe1}
        bxeq lr
        cmp r1,#0
        b 0x021921a0
        .ltorg
    ''',0x100)
    emit('draw_advance',f'''
        cmp r5,#3
        moveq r5,#{IDS[0]}
        addne r5,r5,#1
        b 0x0218eaa8
    ''',0x40)
    # Native renderer stores six child IDs in bytes. Recover the full ID from
    # the actor and the modulo-256 offset instead of aliasing native objects.
    # r0 is overwritten by the next original instruction; ip is call-clobbered.
    emit('child_byte','''
        ldrb r1,[r1,r7]
        mov r12,#12
        mul r12,r9,r12
        and r0,r12,#255
        sub r1,r1,r0
        and r1,r1,#255
        add r1,r1,r12
        b 0x0218ed64
    ''',0x40)
    emit('clear_all',f'''
        push {{r4,lr}}
        mov r4,r0
        ldr r0,={PIECES}
        mov r1,#0
        mov r2,#0x68
        bl 0x02001aac
        ldr r0,=0x023dbf00
        mov r1,#0
        mov r2,#16
        bl 0x02001aac
        mov r0,r4
        pop {{r4,lr}}
        ldr r12,=0x02001aac
        b 0x0200fd6c
        .ltorg
    ''',0x50)
    emit('factory',f'''
        {canonical('r1')}
        push {{r3-r11,lr}}
        b 0x0218f068
    ''',0x40)
    return result

def patches():
    result=[(a,asm(f'b {ENTRY[n]}',a),bytes.fromhex(old)) for a,(n,old) in HOOKS.items()]+[
        (0x0218eaa8,asm(f'cmp r5,#{IDS[-1]+1}',0x0218eaa8),asm('cmp r5,#4',0x0218eaa8))]
    # These typed accessors inline the native pointer table. Route each through
    # the generic getter and preserve exactly its own flag test.
    for a,flag in [(0x0200fda0,2),(0x0200fe00,0x800),(0x0200fe3c,0x20),
                   (0x0200fe78,0x80),(0x0200feb4,0x400),(0x0200fef0,0x200),
                   (0x0200ff2c,0x100),(0x0200ff68,0x1000)]:
        new=asm(f'''push {{r3,lr}}; bl 0x0200fd80; pop {{r3,lr}}
            cmp r0,#0; bxeq lr; ldrh r1,[r0]; tst r1,#{flag}
            moveq r0,#0; bx lr''',a)
        old=asm('''cmp r1,#0; movlt r0,#0; bxlt lr; cmp r1,#233
            movge r0,#0; bxge lr; add r0,r0,r1,lsl #2; ldr r0,[r0,#8]
            cmp r0,#0''',a)
        result.append((a,new,old))
    result.append((0x0200ffa4,asm('b 0x0200fd80',0x0200ffa4),asm('cmp r1,#0',0x0200ffa4)))
    return result
