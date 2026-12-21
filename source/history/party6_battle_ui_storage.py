# Historical Water’s Edition patch source. See README.md in this directory.
"""Seven isolated command-menu records; native navigation stays at four.

The 0x448-byte records used to live inside U+0x958. Move the complete array,
including the three inlined lookups, before extending navigation or drawing.
U+0x6c and U+0x70 are still FOUR-entry orders, not safe to grow in place.
Trampolines use B, not BL: several consumers are leaf routines using LR.
"""
from build_mod import asm

BASE = 0x023d6000
RECORDS = 0x023d7000
STRIDE = 0x448
CAPACITY = 7
GUARD_BEFORE = RECORDS - 16
GUARD_AFTER = RECORDS + STRIDE * CAPACITY
ENTRY = dict(lookup=BASE, reset=BASE+0x100, inline_status=BASE+0x180,
             inline_command=BASE+0x1c0, inline_tactics=BASE+0x200,
             inline17=BASE+0x280,inline24=BASE+0x2c0,
             inline25_mp=BASE+0x300,inline25_cancel=BASE+0x340)
LOOKUP_COPIES=[('overlay24',0x021f69b4),('overlay25',0x021dafd0),
               ('overlay26',0x021dae60)]

# Reviewed U+0x158 producers, each followed by an unchanged +0x800.
# Other +0x158 expressions in overlay0 belong to unrelated structures.
PRODUCERS = [
    (0x02172660,'r0','r10'), (0x021727f4,'r0','r4'),
    (0x02173abc,'r0','r10'), (0x0217458c,'r0','r5'),
    (0x021745cc,'r0','r5'), (0x02174660,'r0','r7'),
    (0x021746d4,'r0','r7'), (0x02174764,'r0','r5'),
    (0x0217496c,'r0','r5'), (0x02174a78,'r0','r4'),
    (0x02174b2c,'r2','r4'), (0x02174b94,'r0','r4'),
    (0x02174c64,'r0','r7'), (0x0217502c,'r0','r10'),
    (0x021750ec,'r0','r10'), (0x021751bc,'r1','r5'),
    (0x02175260,'r0','r6'), (0x021752a0,'r0','r6'),
    (0x02177850,'r0','r10'), (0x021786b0,'r0','r10'),
    (0x02179ac8,'r0','r10'), (0x0217d534,'r0','r4'),
    (0x0217f060,'r1','r6'), (0x0217f6cc,'r0','r4'),
    (0x0217f7e8,'r0','r10'), (0x0217f8c4,'r1','r0'),
    (0x0217f918,'r3','r0'), (0x0217fa70,'r0','r9'),
    (0x0217faac,'r1','r9'), (0x0217faec,'r0','r9'),
    (0x0217fc00,'r1','r0'), (0x0217fc78,'r2','r0'),
    (0x0217fcd0,'r1','r0'), (0x0217fd14,'r2','r0'),
    (0x0217fd70,'r3','r0'), (0x0217fdd8,'r3','r0'),
    (0x0217febc,'r2','r0'), (0x0217fef0,'r3','r0'),
    (0x021803a0,'r0','r7'), (0x02180410,'r0','r7'),
    (0x021804b8,'r0','r4'), (0x0218052c,'r1','r0'),
    (0x021809a4,'r0','r5'), (0x02180a70,'r0','r9'),
    (0x021814cc,'r0','r7'),
]


def compiled():
    out=[]
    def emit(name,source,limit):
        code=asm(source,ENTRY[name]);assert len(code)<=limit,(name,len(code))
        out.append((ENTRY[name],code))
    emit('lookup',f'''
        push {{r1,r3,r4,lr}}
        mov r4,r1
        cmn r4,#23
        cmnne r4,#22
        cmnne r4,#50
        andeq r4,r4,#255
        cmp r4,#4
        blo search
        cmp r4,#233
        cmpne r4,#234
        cmpne r4,#206
        bne absent
      search:
        ldr r0,={RECORDS}
        ldr r2,={STRIDE}
        mov r3,#{CAPACITY}
      loop:
        ldr r1,[r0,#0x4c]
        cmp r1,r4
        popeq {{r1,r3,r4,pc}}
        add r0,r0,r2
        subs r3,r3,#1
        bne loop
      absent:
        mov r0,#0
        pop {{r1,r3,r4,pc}}
        .ltorg
    ''',0x100)
    emit('reset',f'''
        push {{r0-r3,r12,lr}}
        ldr r0,={RECORDS}
        mov r1,#0
        ldr r2,={STRIDE*CAPACITY}
        bl 0x02001aac
        ldr r0,={RECORDS}
        mvn r1,#0
        ldr r2,={STRIDE}
        mov r3,#{CAPACITY}
      loop:
        str r1,[r0,#0x4c]
        add r0,r0,r2
        subs r3,r3,#1
        bne loop
        pop {{r0-r3,r12,lr}}
        push {{r3-r11,lr}}
        b 0x021723ac
        .ltorg
    ''',0x80)
    emit('inline_status',f'''
        push {{r0-r3,r7,lr}}
        mov r1,r6
        bl {ENTRY['lookup']}
        mov r6,r0
        pop {{r0-r3,r7,lr}}
        b 0x02153968
    ''',0x40)
    emit('inline_command',f'''
        push {{r0-r3,r12,lr}}
        mov r1,r6
        bl {ENTRY['lookup']}
        mov r10,r0
        pop {{r0-r3,r12,lr}}
        b 0x02169900
    ''',0x40)
    emit('inline_tactics',f'''
        push {{r12}}
        cmp r2,#{CAPACITY}
        mvnhs r1,#0
        bhs done
        ldr r12,={RECORDS}
        mla r1,r2,r1,r12
        ldr r1,[r1,#0x4c]
      done:
        pop {{r12}}
        b 0x0217dd80
        .ltorg
    ''',0x80)
    emit('inline17',f'''
        push {{r1-r3,r5,r12,lr}}
        mov r1,r4
        bl {ENTRY['lookup']}
        pop {{r1-r3,r5,r12,lr}}
        b 0x021b11a4
    ''',0x40)
    emit('inline24',f'''
        push {{r0,r1,r3,r5,r12,lr}}
        mov r1,r4
        bl {ENTRY['lookup']}
        mov r2,r0
        pop {{r0,r1,r3,r5,r12,lr}}
        b 0x021ed7d0
    ''',0x40)
    emit('inline25_mp',f'''
        push {{r0-r3,r12,lr}}
        bl {ENTRY['lookup']}
        mov r6,r0
        pop {{r0-r3,r12,lr}}
        b 0x021e4580
    ''',0x40)
    emit('inline25_cancel',f'''
        push {{r0,r1,r3,r4,r12,lr}}
        mov r1,r3
        bl {ENTRY['lookup']}
        mov r2,r0
        pop {{r0,r1,r3,r4,r12,lr}}
        b 0x021dc660
    ''',0x40)
    for i,(a,dst,src) in enumerate(PRODUCERS):
        at=BASE+0x400+i*0x10
        code=asm(f'ldr {dst},={RECORDS-0x800}; b {a+4}; .ltorg',at)
        assert len(code)<=0x10
        out.append((at,code))
    data=bytearray(CAPACITY*STRIDE)
    for i in range(CAPACITY):data[i*STRIDE+0x4c:i*STRIDE+0x50]=b'\xff'*4
    out += [(RECORDS,bytes(data)),(GUARD_BEFORE,b'PARTY6-UI-BEGIN!'),
            (GUARD_AFTER,b'PARTY6-UI-END!!!')]
    assert len(out[-2][1])==len(out[-1][1])==16
    return out


def patches():
    specs=[(0x02161318,f'b {ENTRY["lookup"]}','push {r3,lr}'),
           (0x021723a8,f'b {ENTRY["reset"]}','push {r3-r11,lr}'),
           (0x0215390c,f'b {ENTRY["inline_status"]}','cmp r6,#0'),
           (0x021698a0,f'b {ENTRY["inline_command"]}','cmp r6,#0'),
           (0x0217dd78,f'b {ENTRY["inline_tactics"]}','mla r1,r2,r1,r7')]
    specs += [(a,f'b {BASE+0x400+i*0x10}',f'add {dst},{src},#0x158')
              for i,(a,dst,src) in enumerate(PRODUCERS)]
    out=[('overlay0',a,asm(new,a),asm(old,a)) for a,new,old in specs]
    out += [(module,a,asm(f'b {ENTRY["lookup"]}',a),asm('push {r3,lr}',a))
            for module,a in LOOKUP_COPIES]
    for module,a,name,old in [
        ('overlay17',0x021b1148,'inline17','cmp r4,#0'),
        ('overlay24',0x021ed774,'inline24','cmp r4,#0'),
        ('overlay25',0x021e4524,'inline25_mp','cmp r1,#0'),
        ('overlay25',0x021dc5e0,'inline25_cancel','cmp r3,#0')]:
        out.append((module,a,asm(f'b {ENTRY[name]}',a),asm(old,a)))
    return out
