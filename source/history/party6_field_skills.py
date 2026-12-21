# Historical Water’s Edition patch source. See README.md in this directory.
"""Six actors in the native unspent skill-point selector (field state 31)."""
from build_mod import ROOT,asm
from party6_object_probe import canonical
from party6_field_inventory import ORDER,COUNT,SELECT_BASE

BASE=0x2181be0
SIZE=0x1000
GUARD=b'P6-SKILLS-END!!!'

def build():
    code=[];patch=[];cursor=BASE
    def direct(at,old,new):patch.append(('overlay2',at,asm(new,at),asm(old,at)))
    def hook(at,old,body):
        nonlocal cursor
        data=asm(body+f'; b {at+4}; .ltorg',cursor)
        code.append((cursor,data));direct(at,old,f'b {cursor}');cursor+=len(data)
    hook(0x2169520,'push {r3,r4,r5,lr}',f'''push {{r0-r12,lr}}; bl {SELECT_BASE+0x800}
        pop {{r0-r12,lr}}; push {{r3,r4,r5,lr}}''')
    # Native discovery flag 0x119c normally appears after the first skill gain.
    # Condensed level-2 gains may precede it. Offer the same native menu when
    # a present local actor actually has unspent points; no story flags change.
    hook(0x2156108,'cmp r0,#0','''cmp r0,#0; bne available
        push {r1-r8,ip,lr}; bl 0x200f398; mov r4,r0; mov r5,#0; mov r6,#0
      points_next: mov r0,r4; mov r1,r5; bl 0x200ff2c; cmp r0,#0; beq advance
        ldr r1,[r0,#0x1c4]; cmp r1,#0; bne advance
        ldr r0,[r0,#0x150]; add r0,r0,#0x500; ldrh r0,[r0,#0x64]
        cmp r0,#0; movne r6,#1; bne found
      advance: cmp r5,#3; moveq r5,#233; addne r5,r5,#1; cmp r5,#235; blo points_next
      found: mov r0,r6; pop {r1-r8,ip,lr}
      available: cmp r0,#0''')
    # Keep each native 16-byte stack list untouched: these three consumers
    # now read the owned six-byte order directly, without calling the writer.
    for at in (0x2160290,0x21604cc,0x2160600):direct(at,'bl 0x2157480','mov r0,r0')
    for at,reg,index,old in ((0x21602ac,'r1','sl','ldr r1,[r7,sl,lsl#2]'),
                              (0x216052c,'r7','r8','ldr r7,[fp,r8,lsl#2]'),
                              (0x2160608,'r1','r7','ldr r1,[r0,r7,lsl#2]')):
        hook(at,old,f'ldr {reg},={ORDER}; ldrb {reg},[{reg},{index}]')
    for at,identity,result,end in ((0x21602b0,'r1','r0',0x21602c8),
                                   (0x2160530,'r7','r0',0x2160548),
                                   (0x216060c,'r1','r0',0x2160624)):
        hook(at,f'cmp {identity},#0',f'''cmp {identity},#233; cmpne {identity},#234
            moveq {result},#1; beq {end}; cmp {identity},#0''')
    for at,index in ((0x21602e4,'sl'),(0x21605c0,'r8')):
        hook(at,f'cmp {index},#4',f'''push {{ip}}; ldr ip,={COUNT}; ldrb ip,[ip]
            cmp {index},ip; pop {{ip}}''')
    hook(0x2162194,'ldrsb r5,[r0,#0x73]',f'ldr r5,={COUNT}; ldrb r5,[r5]')
    # Native rows remain full height. Move the six-name popup and its points
    # box up together, keeping a one-tile gap and both inside the DS screen.
    hook(0x2160300,'asr r3,r1,#0x10','asr r3,r1,#0x10; cmp sb,#4; subhi r3,r3,#7')
    hook(0x2160390,'mov r3,#8',f'''push {{ip}}; ldr ip,={COUNT}; ldrb ip,[ip]
        cmp ip,#4; movhi r3,#1; movls r3,#8; pop {{ip}}''')
    # This helper is used only by the skill selector/allocation workflow.
    # Bound it explicitly: the original four-word temporary was unbounded.
    helper=asm(f'''ldr ip,={COUNT}; ldrb ip,[ip]; cmp r1,ip
        ldrlo r0,={ORDER}; ldrblo r0,[r0,r1]; mvnhs r0,#0; bx lr; .ltorg''',cursor)
    code.append((cursor,helper));direct(0x21574d4,'push {r4,lr}',f'b {cursor}');cursor+=len(helper)
    hook(0x2169644,'ldrsb r2,[r0,#0x20]',f'''ldrsb r2,[r0,#0x20]
        push {{ip}}; mrs ip,cpsr; {canonical('r2')}; msr cpsr_f,ip; pop {{ip}}''')
    hook(0x2169648,'cmp r2,#0','''cmp r2,#233; cmpne r2,#234
        moveq r1,#1; beq 0x2169658; cmp r2,#0''')
    hook(0x2168fb0,'asr r1,r2,#0x18',f'''asr r1,r2,#0x18
        push {{ip}}; mrs ip,cpsr; {canonical("r1")}; msr cpsr_f,ip; pop {{ip}}''')
    # The individual allocator reuses OBJ textures. Force the six-card atlas
    # and every row to be uploaded after returning to the field selector.
    from party6_field_hud_rom import INIT
    hook(0x21694c4,'bl 0x215a938',f'''bl 0x215a938; push {{r0,r1}}
        ldr r0,={INIT}; mov r1,#0; str r1,[r0]; pop {{r0,r1}}''')
    assert cursor<=BASE+SIZE-16
    code.append((BASE+SIZE-16,GUARD))
    return code,patch
