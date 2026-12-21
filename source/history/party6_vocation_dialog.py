# Historical Water’s Edition patch source. See README.md in this directory.
"""Six actors in the native vocation/revocation dialogue in overlay 3.

Keep the four-ID parent projection and its four animation caches unchanged.
The unused two-person labels supply rows five/six while the six-person group
is shown. Its native 16-byte child allocation holds six 16-bit references.
"""
import struct
from build_mod import ROOT,asm
from party6_object_probe import canonical
from capstone import Cs,CS_ARCH_ARM,CS_MODE_ARM

BASE=0x2183440
SIZE=0xe00
ORDER=BASE+0xc00
POINTERS=BASE+0xc20
LABELS=BASE+0xc40
GUARD=b'P6-VOCATION-END!'
SIDE=0x23dbf00

def build():
    code=[];patch=[];cursor=BASE
    def direct(at,old,new):patch.append(('overlay3',at,asm(new,at),asm(old,at)))
    def emit(source):
        nonlocal cursor
        at=cursor;data=asm(source+'; .ltorg',at);code.append((at,data));cursor+=len(data)
        return at
    def hook(at,old,body):
        dest=emit(body+f'; b {at+4}');direct(at,old,f'b {dest}')
    collect=emit(f'''push {{r4-r10,lr}}; mov r4,r0; bl 0x200f398; mov r5,r0
        ldr r6,={SIDE}; ldrb r0,[r6,#7]; cmp r0,#1; bne native
        ldrb r7,[r6,#6]; cmp r7,#6; bls ready
      native: mov r0,r5; bl 0x2010838; ldrb r7,[r0,#0xf7c]; cmp r7,#4; movhi r7,#4
        add r6,r0,#0xf00; add r6,r6,#0x78
      ready: ldr r8,={ORDER}; mvn r0,#0; str r0,[r8]; str r0,[r8,#4]
        mov r9,#0; mov r10,#0
      next: cmp r9,r7; bhs done
        mov r0,r5; ldrb r1,[r6,r9]; bl 0x200ff2c; cmp r0,#0; beq advance
        ldr r0,[r0,#0x1c4]; cmp r0,#0; bne advance
        ldrb r0,[r6,r9]; strb r0,[r8,r10]; cmp r10,#4
        addlo r1,r4,r10; strblo r0,[r1,#0x1f2]; add r10,r10,#1
      advance: add r9,r9,#1; b next
      done: strb r10,[r4,#0x1f6]; pop {{r4-r10,pc}}''')
    hook(0x2154894,'add r1,r5,#0xf2',f'''push {{r0-r12,lr}}; mov r0,r5; bl {collect}
        pop {{r0-r12,lr}}; b 0x2154978''')
    for at,reg,parent in ((0x2156a24,'r2','sl'),(0x2156c28,'r2','sl'),(0x2156e28,'r2','r5')):
        hook(at,f'ldrb {reg},[{parent},#0x1f2]',f'ldr {reg},={ORDER}; ldrb {reg},[{reg}]')
    for at,reg,ptr,parent in ((0x2156f6c,'r2','r0','r5'),(0x2157704,'r1','r0','sl')):
        hook(at,f'ldrb {reg},[{ptr},#0x1f2]',f'''push {{ip}}; sub ip,{ptr},{parent}
            ldr {reg},={ORDER}; ldrb {reg},[{reg},ip]; pop {{ip}}''')
    for at,parent in ((0x2156e80,'r5'),(0x2157618,'sl')):
        direct(at,'ldrb r0,[r0,#0xf7c]',f'ldrb r0,[{parent},#0x1f6]')
        direct(at+16,'moveq r0,#5','movhs r0,#5')
        direct(at+20,'strheq r0,[r1,#0xe6]','strhhs r0,[r1,#0xe6]')
    direct(0x2158360,'moveq r4,#5','movhs r4,#5')
    direct(0x2158364,'moveq r5,#0xf','movhs r5,#0xf')
    for at,selected,parent in ((0x2156f60,'r2','r5'),(0x21576f8,'r1','sl')):
        hook(at,f'sub r0,{selected},r0',f'''push {{ip}}; ldrb ip,[{parent},#0x1f6]
            cmp ip,#4; bls original; cmp {selected},#10; moveq r0,#4; beq done
            cmp {selected},#11; moveq r0,#5; beq done
          original: sub r0,{selected},r0
          done: pop {{ip}}''')
    # Resolve six existing native label objects. Rows 10/11 belong only to the
    # unused two-person panel while >4 actors are present. Reuse its resources,
    # with a six-item neighbour chain, instead of enlarging the heap allocation.
    setup=emit(f'''push {{r4-r10,lr}}; mov r4,r0; ldrb r8,[r4,#0x1f6]
        cmp r8,#4; bls finish; cmp r8,#6; bhi finish
        ldr r5,[r4,#0x18]; ldr r7,={POINTERS}; mov r6,#0
      lookup: ldr r1,={LABELS}; ldrb r1,[r1,r6]; add r0,r5,#4; bl 0x207f6bc
        str r0,[r7,r6,lsl#2]; cmp r0,#0; beq finish
        add r6,r6,#1; cmp r6,#6; blo lookup
        add r0,r5,#0xc; mov r1,#5; bl 0x207f0bc; cmp r0,#0; beq finish
        ldr r1,[r0]; mov r2,#12; strh r2,[r0,#16]; strb r8,[r0,#19]
        mov r6,#0; ldr r9,={LABELS}
      children: ldrb r2,[r9,r6]; strh r2,[r1],#2
        add r6,r6,#1; cmp r6,r8; blo children
        mov r6,#4
      clone: ldr r0,[r7]; ldr r1,[r7,r6,lsl#2]; mov r2,#12
      copy: ldr r3,[r0],#4; str r3,[r1],#4; subs r2,r2,#1; bne copy
        ldr r0,[r7,r6,lsl#2]; ldrb r1,[r9,r6]; strh r1,[r0,#4]
        add r6,r6,#1; cmp r6,#6; blo clone
        mov r6,#0
      chain: ldr r0,[r7,r6,lsl#2]; mov r1,#14; mul r1,r6,r1; add r1,r1,#6; strh r1,[r0,#8]
        mov r1,#0; cmp r6,#0; subne r2,r6,#1; ldrne r1,[r7,r2,lsl#2]; str r1,[r0,#24]
        mov r1,#0; add r2,r6,#1; cmp r2,r8; ldrlo r1,[r7,r2,lsl#2]; str r1,[r0,#28]
        mov r1,#0; str r1,[r0,#32]; str r1,[r0,#36]
        add r6,r6,#1; cmp r6,r8; blo chain
      finish: pop {{r4-r10,pc}}''')
    hook(0x2158334,'push {r3,r4,r5,r6,r7,r8,sb,sl,fp,lr}',f'''push {{r0-r12,lr}}
        bl {setup}; pop {{r0-r12,lr}}; push {{r3,r4,r5,r6,r7,r8,sb,sl,fp,lr}}''')
    hook(0x2158384,'ldrb r1,[r1,#0x1f2]',f'''ldr r1,={ORDER}; ldrb r1,[r1,r7]
        push {{ip}}; ldrb ip,[sl,#0x1f6]; cmp ip,#4; ldrhi ip,={LABELS}
        ldrbhi r5,[ip,r7]; pop {{ip}}''')
    # Preview resource loading, transition and cleanup also classify the
    # physical identity. Merely extending the selector leaves the predicted
    # stats zero; the native change then copies those zeroes into the actor.
    # Keep the original signed 0..3 test, admitting only our two extra IDs.
    for at,identity,result in ((0x2153910,'r0','r1'),
                               (0x21541e0,'r0','r1'),
                               (0x21581a0,'r1','r2')):
        hook(at,f'mov {result},#0',f'''mov {result},#0
            cmp {identity},#233; cmpne {identity},#234; moveq {result},#1''')
    raw=(ROOT/'analysis/overlay_003.bin').read_bytes();cs=Cs(CS_ARCH_ARM,CS_MODE_ARM)
    for a in range(0x21536e0,0x215873c,4):
        ins=list(cs.disasm(raw[a-0x21536e0:a-0x21536e0+4],a))
        if not ins:continue
        i=ins[0]
        if i.mnemonic!='ldrsb' or not any(s in i.op_str for s in ('#0xf7]','#0x59]')):continue
        reg=i.op_str.split(',')[0];old=i.mnemonic+' '+i.op_str
        hook(a,old,f'''{old}; push {{ip}}; mrs ip,cpsr; {canonical(reg)}
            msr cpsr_f,ip; pop {{ip}}''')
    assert cursor<=ORDER-16,(hex(cursor),hex(ORDER-16))
    code.extend(((ORDER-16,b'P6-VOCATION-ID!!'),(ORDER,b'\xff'*8),
                 (LABELS,bytes((15,16,17,18,10,11))),(BASE+SIZE-16,GUARD)))
    return code,patch
