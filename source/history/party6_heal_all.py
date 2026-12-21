# Historical Water’s Edition patch source. See README.md in this directory.
"""Six-source Heal All with owned caches indexed by native physical IDs.

The original algorithm indexes HP and status caches by physical ID, not menu
position. Byte-sized IDs therefore receive bounded 256-entry caches; its spell
ranking table stays at five spell types. Original parent caches stay untouched.
"""
from build_mod import ROOT,asm
from party6_object_probe import canonical
from party6_field_inventory import ORDER,COUNT,SELECT_BASE
from party6_field_effects import BASE as EFFECT_BASE,SIZE as EFFECT_SIZE

BASE=EFFECT_BASE+EFFECT_SIZE
SIZE=0x2000
MAXHP=BASE+0x1000
CURRENT=BASE+0x1210
CAPABLE=BASE+0x1420
POISON=BASE+0x1530
MISSING=BASE+0x1640
HEALERS=BASE+0x1850
RANK=BASE+0x1870
BUFFERS=((MAXHP,0x200),(CURRENT,0x200),(CAPABLE,0x100),(POISON,0x100),
         (MISSING,0x200),(HEALERS,12),(RANK,24))
GUARD=b'P6-HEALALL-END!'
BUFFER_GUARD=b'P6-HEAL-CACHE!!'


def build():
    code=[];patch=[];cursor=BASE
    def direct(at,old,new):
        a,b=asm(new,at),asm(old,at);assert len(a)==len(b)==4
        patch.append(('overlay2',at,a,b))
    def hook(at,old,body,condition=''):
        nonlocal cursor
        b=asm(body+f'; b {at+4}; .ltorg',cursor)
        code.append((cursor,b));direct(at,old,f'b{condition} {cursor}');cursor+=len(b)
    hook(0x21665b8,'mov r5,r0',f'''push {{r0-r12,lr}}; bl {SELECT_BASE+0x800}
        pop {{r0-r12,lr}}; mov r5,r0''')
    hook(0x21665d8,'ldr r4,[r2,#0xc50]',f'ldr r4,={COUNT}; ldrb r4,[r4]; add r4,r4,#1')
    for at,old,reg,dest in (
        (0x21665f4,'add r0,sb,#0x1c00','r0',MAXHP),
        (0x2166600,'add sb,r8,#0x1c00','sb',CAPABLE),
        (0x216660c,'add r7,r7,#0x1c00','r7',CURRENT),
        (0x2166610,'add r8,sl,#0x1c00','r8',POISON)):
        hook(at,old,f'ldr {reg},={dest}')
    clear='push {r0-r3,ip,lr};'
    for a,n in BUFFERS:
        clear+=f'ldr r0,={a}; mov r1,#{255 if a==HEALERS else 0}; mov r2,#{n}; bl 0x2001aac;'
    clear+=f'pop {{r0-r3,ip,lr}}; ldr sl,={MISSING}'
    hook(0x216664c,'add sl,sp,#0x60',clear)
    for at in (0x2166718,0x2166844):
        hook(at,'add r0,sp,#0x60',f'ldr r0,={MISSING}')
    direct(0x2166684,'cmp r2,#4','cmp r2,#6')

    # Native parent+1c54 is four words. The shared six-entry list keeps IDs
    # unsigned, and its index is derived before replacing the native pointer.
    for at,reg,ptr in (
        (0x21666bc,'sl','r0'),(0x2166808,'sl','r0'),(0x2166868,'r0','r0'),
        (0x21668d4,'fp','r0'),(0x2166a04,'r0','r0'),(0x2166cc8,'r1','r1'),
        (0x2166ec4,'fp','r0'),(0x2166ed8,'r1','r0'),(0x21672f0,'r0','r0'),
        (0x21673a4,'r2','r2'),(0x2167468,'r1','r0'),(0x21676b4,'r4','r0'),
        (0x2167938,'sb','r3')):
        hook(at,f'ldr {reg},[{ptr},#0xc54]',f'''push {{ip}}
            sub ip,{ptr},r5; sub ip,ip,#0x1000; lsr ip,ip,#2
            ldr {reg},={ORDER}; ldrb {reg},[{reg},ip]; pop {{ip}}''')

    # Six ranking rows, each retaining the native score and physical-ID shorts.
    for at,reg,offset in ((0x21669d4,'r0',0),(0x2166a0c,'r0',0),
        (0x2166bbc,'r6',2),(0x2166bc0,'sl',0),(0x2166c28,'r3',0),(0x2166c2c,'r2',2)):
        hook(at,f'add {reg},sp,#{0x78+offset}',f'ldr {reg},={RANK+offset}')
    direct(0x21669d8,'mov r1,#0x10','mov r1,#0x18')
    direct(0x2166bc4,'mov r0,#3','mov r0,#5')
    direct(0x2166c1c,'cmp r1,#4','cmp r1,#6')
    direct(0x2166c64,'cmp r4,#4','cmp r4,#6')
    # A retained Squelch may be the only known cure in a vocation whose native
    # base ranking is zero. Include that valid healer without changing existing
    # positive priorities. Otherwise Heal All detects poison but selects nobody.
    hook(0x2166bac,'add r8,r8,#1','''push {r0-r12,lr}
        mrs ip,cpsr; push {ip,lr}
        ldrh r0,[r7]; cmp r0,#0; bne ranked
        ldrh r1,[r7,#2]; mov r0,r6; bl 0x200ff2c
        cmp r0,#0; beq ranked; mov r4,r0
        ldr r1,[r4,#0x130]; ldr r1,[r1]; tst r1,#1; bne ranked
        bl 0x2053c7c; cmp r0,#0; beq ranked
        mov r1,#32; bl 0x2083bd0; cmp r0,#0; beq ranked
        add r0,r5,#0x2400; add r0,r0,#0x44
        mov r1,r4; mov r2,#32; bl 0x209ac38; cmp r0,#0; beq ranked
        bl 0x20797ec; mov r1,#35; bl 0x2079e3c
        cmp r0,#0; beq ranked; ldr r1,[r0,#8]; and r1,r1,#255
        mov r0,r4; bl 0x2048458; cmp r0,#0; beq ranked
        mov r0,#1; strh r0,[r7]
      ranked:
        pop {ip,lr}; msr cpsr_f,ip; pop {r0-r12,lr}; add r8,r8,#1''')

    # Ranked healer IDs and spell counts are pairs of bytes. FF remains the
    # absent-healer sentinel; only the two designated aliases are canonicalized.
    for at,reg in ((0x2166670,'r3'),(0x2166c4c,'r0')):
        hook(at,f'add {reg},{reg},#0x1000',f'''push {{ip}}
            sub {reg},{reg},r5; ldr ip,={HEALERS-0xcb2}
            add {reg},{reg},ip; pop {{ip}}''')
    for at,reg,ptr,off in (
        (0x2166cdc,'r1','r1',0xb2),(0x2166cf0,'r1','r1',0xb2),
        (0x2166f58,'r1','r1',0xb2),(0x2166f98,'r1','r1',0xb2),
        (0x2167014,'r1','r1',0xb2),(0x2167098,'r2','r2',0xb2),
        (0x2167110,'r2','r3',0xb2),(0x2167114,'sl','r3',0xb3),
        (0x21676bc,'r2','r2',0xb2)):
        body=f'''push {{ip,lr}}; mrs lr,cpsr
            sub ip,{ptr},r5; sub ip,ip,#0x1c00
            ldr {reg},={HEALERS+off-0xb2}; ldrsb {reg},[{reg},ip]'''
        if off==0xb2:body+='; '+canonical(reg)
        body+='; msr cpsr_f,lr; pop {ip,lr}'
        hook(at,f'ldrsb {reg},[{ptr},#{off}]',body)
    for at,reg in ((0x2166cf8,'r1'),(0x2166e58,'r3')):
        old=f'ldrsb {reg},[sp,#0x8a]'
        # Load before pushing; this address is relative to the native frame.
        hook(at,old,f'{old}; push {{ip}}; mrs ip,cpsr; {canonical(reg)}; msr cpsr_f,ip; pop {{ip}}')
    hook(0x2166cfc,'cmp r1,#0','cmp r1,#233; cmpne r1,#234; moveq r0,#1; beq 0x2166d0c; cmp r1,#0')
    direct(0x2166ee4,'asr sl,r1,#0x18','lsr sl,r1,#0x18')
    direct(0x21672f8,'asr r1,r0,#0x17','lsr r1,r0,#0x17')
    direct(0x21673ac,'asr ip,r2,#0x17','lsr ip,r2,#0x17')
    # The native Multiheal path forgets the cumulative "did cure" flag. Compare
    # actual HP before updating its cache, so a successful group heal cannot
    # finish with "nothing happens"; an ineffective cast does not claim success.
    hook(0x2167490,'strhne r1,[r7,r0]','''push {r2,r3,ip}; mrs ip,cpsr
        ldrh r2,[r7,r0]; cmp r1,r2
        addne r2,r5,#0x1000; movne r3,#1; strbne r3,[r2,#0xcb1]
        msr cpsr_f,ip; pop {r2,r3,ip}; strh r1,[r7,r0]''','ne')

    assert cursor<MAXHP-16,hex(cursor)
    assert len({a for _,a,_,_ in patch})==len(patch)
    for a,n in BUFFERS:
        code.extend(((a,bytes(n)),(a+n,BUFFER_GUARD)))
    code.append((BASE+SIZE-16,GUARD))
    return code,patch
