# Historical Water’s Edition patch source. See README.md in this directory.
"""Recognize the two extra identities in the native skill-description panel."""
from build_mod import ROOT,asm
from party6_object_probe import canonical
BASE=0x2187ee0
SIZE=0x800
GUARD=b'P6-SKILL-DETAIL!'
BACKUP=BASE+0x500
OWNED=BASE+0x580
PALETTE_GUARD=BASE+0x590
COLOURS=(232//8 | (96//8)<<5 | (48//8)<<10,80//8 | (184//8)<<5 | (80//8)<<10)
ENTRY={}

def build():
    code=[];patch=[];cursor=BASE
    def emit(source):
        nonlocal cursor
        at=cursor;data=asm(source+'; .ltorg',at);code.append((at,data));cursor+=len(data)
        return at
    def hook(at,old,body):
        nonlocal cursor
        data=asm(body+f'; b {at+4}; .ltorg',cursor)
        code.append((cursor,data));patch.append(('overlay13',at,asm(f'b {cursor}',at),asm(old,at)))
        cursor+=len(data)
    for at,reg,ptr in ((0x2187420,'r1','sl'),(0x21876e8,'r1','sl'),
                       (0x2187834,'r0','r4'),(0x2187a04,'r1','r6'),(0x2187a70,'r1','sl')):
        old=f'ldrsb {reg},[{ptr},#0x67]'
        hook(at,old,f'''{old}; push {{ip}}; mrs ip,cpsr
            {canonical(reg)}; {canonical('r1') if at==0x2187834 else ''}
            msr cpsr_f,ip; pop {{ip}}''')
    hook(0x2187848,'cmp r1,#0',f'''{canonical('r1')}; cmp r1,#233; cmpne r1,#234
        moveq r0,#1; beq 0x2187860; cmp r1,#0''')
    # Native tile maps use identity & 15 as their palette. Banks 9/10 are
    # empty on this screen, making the two extra panels completely black.
    # Borrow them per engine, preserving the original palettes for teardown.
    install=emit(f'''push {{r4-r8,lr}}; ldrb r6,[r0,#0x64]; and r6,r6,#1
        ldr r4,=0x5000000; add r4,r4,r6,lsl#10
        ldr r5,={BACKUP}; add r5,r5,r6,lsl#6
        ldr r8,={OWNED}; ldrb r0,[r8,r6]; cmp r0,#0; bne clone
        add r0,r4,#0x120; mov r1,#32; mov r2,r5
      backup: ldrh r3,[r0],#2; strh r3,[r2],#2; subs r1,r1,#1; bne backup
        mov r0,#1; strb r0,[r8,r6]
      clone: mov r7,#0; add r5,r4,#0x120
      palette: mov r0,r4; mov r1,#16; mov r2,r5
      colour: ldrh r3,[r0],#2; strh r3,[r2],#2; subs r1,r1,#1; bne colour
        cmp r7,#0; ldreq r0,={COLOURS[0]}; ldrne r0,={COLOURS[1]}; strh r0,[r5,#26]
        add r5,r5,#32; add r7,r7,#1; cmp r7,#2; blo palette
        cmp r6,#0; bne install_done
        ldr r0,=0x04000000; ldr r1,[r0]; bic r1,r1,#0x2000; str r1,[r0]
        ldr r0,=0x0210781c; ldr r0,[r0]; cmp r0,#0; beq install_done
        add r0,r0,#0x1000; mov r1,#0; strb r1,[r0,#0x962]; strb r1,[r0,#0x964]
      install_done:
        pop {{r4-r8,pc}}''')
    restore=emit(f'''push {{r0-r4,lr}}; ldrb r3,[r0,#0x64]; and r3,r3,#1
        ldr r4,={OWNED}; ldrb r0,[r4,r3]; cmp r0,#0; beq restore_win0
        ldr r0,={BACKUP}; add r0,r0,r3,lsl#6
        ldr r1,=0x5000120; add r1,r1,r3,lsl#10; mov r2,#32
      colour: ldrh ip,[r0],#2; strh ip,[r1],#2; subs r2,r2,#1; bne colour
        mov r0,#0; strb r0,[r4,r3]
      restore_win0:
        cmp r3,#0; bne restored
        ldr r0,=0x04000000; ldr r1,[r0]; bic r1,r1,#0x2000; str r1,[r0]
        ldr r0,=0x0210781c; ldr r0,[r0]; cmp r0,#0; beq restored
        add r0,r0,#0x1000; mov r1,#0; strb r1,[r0,#0x962]; strb r1,[r0,#0x964]
      restored: pop {{r0-r4,pc}}''')
    ENTRY.update(install=install,restore=restore)
    for at,ctl in ((0x21876ec,'sl'),(0x2187a08,'r6')):
        hook(at,'bl 0x204ae54',f'''push {{r0-r3,ip,lr}}; mov r0,{ctl}; bl {install}
            pop {{r0-r3,ip,lr}}; bl 0x204ae54''')
    hook(0x2186fa0,'push {r4,r5,r6,lr}',f'''push {{r0-r3,ip,lr}}; bl {restore}
        pop {{r0-r3,ip,lr}}; push {{r4,r5,r6,lr}}''')
    assert cursor<=BACKUP
    code.append((PALETTE_GUARD,b'P6-SKILL-COLOUR!'))
    code.append((BASE+SIZE-16,GUARD))
    return code,patch
