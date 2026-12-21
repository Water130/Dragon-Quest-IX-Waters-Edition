# Historical Water’s Edition patch source. See README.md in this directory.
"""Expand identified native map-transfer walks to the six-entry field order."""
from party6_order import CODE_BASE,SIDE,original
from build_mod import asm

READS=[
    # address, target register, formation index, original load
    (0x0219d6b0,'r1','r4','ldrb r1,[r5,r4]'),
    (0x0219d70c,'r0','r4','ldrb r0,[r5,r4]'),
    (0x0219f7c8,'r1','r8','ldrb r1,[r1,#0xf78]')]
COUNTS=[0x0219d724,0x0219f87c]
ADVANCES=[(0x0219db84,'r8'),(0x0219dc20,'r8'),(0x021c22d0,'r7')]

def compiled():
    result=[]
    for i,(a,reg,index,old) in enumerate(READS):
        entry=CODE_BASE+0xc40+0x40*i
        code=asm(f'''
            ldr r12,={SIDE}
            ldrb r3,[r12,#7]
            cmp r3,#1
            ldrbeq {reg},[r12,{index}]
            {old.replace('ldrb ','ldrbne ')}
            b {a+4}
            .ltorg
        ''',entry)
        assert len(code)<=0x40
        result.append((entry,code))
    for i,a in enumerate(COUNTS):
        entry=CODE_BASE+0xd00+0x40*i
        code=asm(f'''
            ldr r12,={SIDE}
            ldrb r3,[r12,#7]
            cmp r3,#1
            ldrbeq r0,[r12,#6]
            ldrbne r0,[r0,#0xf7c]
            b {a+4}
            .ltorg
        ''',entry)
        assert len(code)<=0x40
        result.append((entry,code))
    for i,(a,reg) in enumerate(ADVANCES):
        entry=CODE_BASE+0xd80+0x20*i
        result.append((entry,asm(f'''
            cmp {reg},#3
            moveq {reg},#233
            addne {reg},{reg},#1
            b {a+4}
        ''',entry)))
    return result

def patches():
    result=[]
    for i,(a,_,_,_) in enumerate(READS):result.append((a,asm(f'b {CODE_BASE+0xc40+0x40*i}',a),original(a)))
    for i,a in enumerate(COUNTS):result.append((a,asm(f'b {CODE_BASE+0xd00+0x40*i}',a),original(a)))
    for i,(a,reg) in enumerate(ADVANCES):
        result.append((a,asm(f'b {CODE_BASE+0xd80+0x20*i}',a),original(a)))
        result.append((a+4,asm(f'cmp {reg},#235',a+4),asm(f'cmp {reg},#4',a+4)))
    return result
