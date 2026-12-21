# Historical Water’s Edition patch source. See README.md in this directory.
"""Sparse battle-entry walks; included by the --battle candidate builder.

Visits the separate guest and two extra permanents. Other modules own model
loading, commands, turns and exit. ENROLL adds only the permanent members;
the guest lifecycle enrolls a combat-capable guest after loading its model.
Scratch 23DAD00 is mutually exclusive with the tutorial probe_battle RPC.
"""
from build_mod import asm
from party6_battle_records import BASE
from party6_order import SIDE
from party6_object_probe import ACTORS

STEPS={r:BASE+0xa20+i*0x20 for i,r in enumerate(('r5','r10','r7','r8','r6'))}
ENROLL=0x023dad00
FULL_PARTY=0x023d6064  # audited 156-byte tail before UI_STORAGE+0x100
BATTLE_PARTY=0x023d6aa4  # count, participation mask; owned by battle loader STATE

def compiled():
    out=[(a,asm(f'cmp {r},#3; moveq {r},#206; bxeq lr; cmp {r},#206; moveq {r},#233; addne {r},{r},#1; bx lr',a)) for r,a in STEPS.items()]
    # Compare against the actual native subset, not an unconditional 0b1111.
    # A scripted solo/subset encounter must not acquire the absent companions.
    full=asm(f'''
        push {{r4,r5,lr}}; ldr r12,={SIDE}; ldrh r2,[r12,#6];
        sub r2,r2,#0x100; sub r2,r2,#1; cmp r2,#5; bhi invalid;
        mov r3,#0; mov r4,#1;
      loop: ldrb r0,[r12],#1;
        cmp r0,#233; moveq r0,#4; cmp r0,#234; moveq r0,#5;
        cmp r0,#4; blo include; cmp r0,#6; bhs next;
        ldr r5,={ACTORS-16}; ldr r5,[r5,r0,lsl #2]; cmp r5,#0; beq next;
        ldrb r5,[r5,#0x2d0]; cmp r5,#0; bne next;
      include: orr r3,r3,r4,lsl r0;
      next:
        subs r2,r2,#1; bpl loop;
        and r0,r1,#15; and r2,r3,#15; cmp r0,r2;
        orreq r1,r1,r3; moveq r2,#1; movne r2,#0;
        pop {{r4,r5,pc}};
      invalid: mov r2,#0; pop {{r4,r5,pc}}; .ltorg
    ''',FULL_PARTY)
    assert len(full)<=0x9c,len(full)
    out.append((FULL_PARTY,full))
    code=asm(f'''
        push {{r0-r3,r12,lr}}
        ldr r12,={BATTLE_PARTY}
        mov r0,#0
        str r0,[r12]
        bl 0x0202ae28
        bl 0x0202b7e8
        cmp r0,#0
        bne done
        add r0,r8,#0x1c
        ldrb r1,[r0,#0x34]
        bl {FULL_PARTY}
        cmp r2,#0
        beq done
      store:
        add r0,r8,#0x1c
        strb r1,[r0,#0x34]
        ldr r0,={BATTLE_PARTY}
        and r3,r1,#63; mov r2,#0;
      count: sub r12,r3,#1; ands r3,r3,r12; add r2,r2,#1; bne count;
        strb r2,[r0]; strb r1,[r0,#1];
      done:
        pop {{r0-r3,r12,lr}}
        add r0,r8,#0x1c
        b 0x021b8628
        .ltorg
    ''',ENROLL)
    assert len(code)<=0x90,len(code)
    out.append((ENROLL,code));return out

def patches():
    out=[]
    for advance,reg in [(0x021645d4,'r5'),(0x02164b18,'r10'),
                        (0x02164eec,'r8'),(0x021653d0,'r7'),
                        (0x02167e1c,'r5'),(0x02167eb8,'r6'),(0x02167f5c,'r6')]:
        out.append(('overlay0',advance,asm(f'bl {STEPS[reg]}',advance),asm(f'add {reg},{reg},#1',advance)))
        out.append(('overlay0',advance+4,asm(f'cmp {reg},#235',advance+4),asm(f'cmp {reg},#4',advance+4)))
    out.append(('overlay17',0x021b8624,asm(f'b {ENROLL}',0x021b8624),asm('add r0,r8,#0x1c',0x021b8624)))
    return out
