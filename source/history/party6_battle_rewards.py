# Historical Water’s Edition patch source. See README.md in this directory.
"""Native six-PC experience calculation, snapshots and reward list.

Includes the level-up and spell-learning state machines. Native replay,
including skill allocation and field return, remains required for delivery.
"""
import struct
from build_mod import ROOT,asm
from party6_order import SIDE

XP=0x3000
LEVELS=0x3400
SPELLS=LEVELS+6*0x54
SPELL_COUNTS=SPELLS+6*0x14
STORAGE_END=SPELLS+0x80
GLOBAL=0x21ffefc
RAW=(ROOT/'analysis/overlay_023.bin').read_bytes()
ORIGIN=0x21d8a40

def build(base,exp_gauges=False,exp_bonus=False):
    code=[];patch=[];cursor=0
    def replace(at,source,old=None):
        new=asm(source,at) if isinstance(source,str) else source
        before=RAW[at-ORIGIN:at-ORIGIN+len(new)]
        if old is not None:assert before==asm(old,at),(hex(at),before.hex(),old)
        patch.append((at,new,before))
    def hook(at,source,old=None):
        nonlocal cursor
        where=base+cursor
        data=asm(source+f'; b {at+4}; .ltorg',where)
        code.append((where,data));cursor+=(len(data)+3)&~3
        replace(at,f'b {where}',old)
    # Private 256-entry XP bank preserves the physical-ID indexing used by
    # native award and formatting code. No native four-word array is widened.
    hook(0x21edcf8,f'''push {{r1-r3,lr}}; bl 0x02032698;
        ldr r0,={base+XP}; mov r1,#0; ldr r2,={STORAGE_END-XP}; bl 0x02001aac;
        pop {{r1-r3,lr}}''','bl 0x2032698')
    for at,reg,index,old in (
        (0x21ee144,'r1','r5','add r1,r7,r5,lsl #2'),
        (0x21ee624,'r1','r5','add r1,r7,r5,lsl #2'),
        (0x21f01f8,'r0','r7','add r0,r8,r7,lsl #2'),
        (0x21f032c,'r0','r5','addne r0,r8,r5,lsl #2'),
        (0x21f06a4,'r0','r4','add r0,r10,r4,lsl #2'),
        (0x21f0764,'r0','r1','add r0,r10,r1,lsl #2')):
        cond='ne' if at==0x21f032c else ''
        hook(at,f'ldr{cond} {reg},={base+XP-0x5758}; add{cond} {reg},{reg},{index},lsl #2',old)
    for at,reg,old in (
        (0x21eea14,'r2','add r2,r7,#0x358'),
        (0x21f02d8,'r2','add r2,r8,#0x358'),
        (0x21f0664,'r1','add r1,r10,#0x358')):
        hook(at,f'ldr {reg},={base+XP-0x5400}',old)

    # Compact loop indices are used only inside the weighting routine. Map
    # actor calls to sparse IDs, keeping its float scratch arrays contiguous.
    def physical(dst,src):
        return f'mov {dst},{src}; cmp {dst},#4; moveq {dst},#233; cmp {dst},#5; moveq {dst},#234'
    hook(0x21f412c,'cmp r5,#233; moveq r5,#4; cmp r5,#234; moveq r5,#5; mov r10,#0','mov r10,#0')
    hook(0x21f4138,physical('r1','r10'),'and r1,r10,#0xff')
    hook(0x21f414c,physical('r1','r10'),'mov r1,r10')
    for at,new,old in (
        (0x21f409c,'sub sp,sp,#0x3c','sub sp,sp,#0x2c'),
        (0x21f4424,'add sp,sp,#0x3c','add sp,sp,#0x2c'),
        (0x21f4114,'add r0,sp,#0x24','add r0,sp,#0x1c'),
        (0x21f4118,'mov r1,#0x18','mov r1,#0x10'),
        (0x21f4124,'mov r1,#0x18','mov r1,#0x10'),
        (0x21f4188,'add r1,sp,#0x24','add r1,sp,#0x1c'),
        (0x21f4194,'cmp r10,#6','cmp r10,#4'),
        (0x21f4358,'add r1,sp,#0x24','add r1,sp,#0x1c')):
        replace(at,new,old)
    # Replace the four unrolled sum terms with the same float operations in
    # the same order, now including terms four and five. Native ceil, bonuses,
    # death filtering and the original weight lookup remain unchanged.
    where=base+cursor
    data=asm('''mov r10,r0; push {r4-r7,lr}; sub sp,sp,#4;
        add r4,sp,#0x24; add r6,sp,#0x3c; mov r5,#0; mov r7,#6;
      sum:
        mov r0,r10; bl 0x0200c670; mov r1,r0;
        ldr r0,[r6],#4; bl 0x0200b9bc;
        ldr r1,[r4],#4; bl 0x0200c7d4;
        mov r1,r0; mov r0,r5; bl 0x0200b9bc; mov r5,r0;
        subs r7,r7,#1; bne sum; mov r11,r5;
        add sp,sp,#4; pop {r4-r7,lr}; b 0x021f4310; .ltorg''',where)
    code.append((where,data));cursor+=len(data)
    replace(0x21f425c,f'b {where}','mov r10,r0')

    # Six complete pre-level records fit in the existing reset reward arena.
    # Its trailing count/order move together; unrelated header fields stay put.
    replace(0x21edf28,struct.pack('<I',0x3ac8))
    replace(0x21edf30,struct.pack('<I',6*0x99c))
    for at,dst,parent,write in (
        (0x21edda0,'r1','r0',True),(0x21ee9c4,'r1','r0',False),
        (0x21ee9cc,'r1','r0',True),(0x21f038c,'r2','r0',False),
        (0x21f0600,'r4','r0',False),(0x21f0e40,'r5','r0',False)):
        op='strb' if write else 'ldrb'
        hook(at,f'push {{ip}}; ldr ip,=0x1ac0; {op} {dst},[{parent},ip]; pop {{ip}}',f'{op} {dst},[{parent},#0x788]')
    for at,dst,parent,write in ((0x21eea00,'r0','r1',True),(0x21f0620,'r2','r2',False),(0x21f0e60,'r2','r2',False)):
        op='strb' if write else 'ldrb'
        hook(at,f'push {{ip}}; ldr ip,=0x1ac7; {op} {dst},[{parent},ip]; pop {{ip}}',f'{op} {dst},[{parent},#0x78d]')
    for at,dst,src in ((0x21ee9e8,'r1','r1'),(0x21f0618,'r1','r2'),(0x21f0e5c,'r1','r3')):
        replace(at,f'add {dst},{src},#0xc1',f'add {dst},{src},#0x89')
    for at in (0x21ee9ec,0x21f0624,0x21f0e64):replace(at,'add r1,r1,#0x3a00','add r1,r1,#0x2700')
    # Copy just the local permanent party, in display order. CE remains AI.
    hook(0x21ee9f0,f'''push {{r2-r4,lr}}; ldr r4,={SIDE}; ldrb r2,[r4,#6];
        mov r0,#0;
      copy_order:
        cmp r0,r2; bhs copied_order; ldrb r3,[r4,r0]; strb r3,[r1,r0];
        add r0,r0,#1; b copy_order;
      copied_order: pop {{r2-r4,lr}}''','bl 0x20114fc')
    for at,reg in ((0x21ee150,'r5'),(0x21ee9d0,'r5'),(0x21f51d8,'r6'),(0x21f0554,'r8'),(0x21f07e0,'r9')):
        hook(at,f'cmp {reg},#3; moveq {reg},#233; addne {reg},{reg},#1',f'add {reg},{reg},#1')
        replace(at+4,f'cmp {reg},#235',f'cmp {reg},#4')
    hook(0x21f0770,'cmp r1,#3; moveq r1,#233; addne r1,r1,#1','add r1,r1,#1')
    replace(0x21f077c,'cmp r1,#235','cmp r1,#4')
    hook(0x21f0338,'''push {ip}; mrs ip,cpsr;
        cmp r5,#3; moveq r5,#233; addne r5,r5,#1;
        msr cpsr_f,ip; pop {ip}''','add r5,r5,#1')
    replace(0x21f0340,'cmp r5,#235','cmp r5,#4')

    # The reward widget's XP slots and display-order bytes get dedicated tail
    # storage. The former four slots at DC and four bytes at124 stay untouched.
    for at in (0x21f05c4,0x21f0e04):replace(at,'mov r1,#0x150','mov r1,#0x12c')
    for at,old,new in (
        (0x21d8a94,'str r1,[r0,#0xdc]','str r1,[r0,#0x12c]'),
        (0x21d8a9c,'cmp r2,#4','cmp r2,#6'),
        (0x21d8dec,'add r0,r5,#0xdc','add r0,r5,#0x12c'),
        (0x21d8df4,'mov r2,#0x10','mov r2,#0x18'),
        (0x21d8df8,'add r6,r5,#0x124','add r6,r5,#0x144'),
        (0x21d8dfc,'ldrb r7,[r5,#0x128]','ldrb r7,[r5,#0x14a]'),
        (0x21d8e1c,'str r1,[r0,#0xdc]','str r1,[r0,#0x12c]'),
        (0x21d8f98,'ldr r1,[r1,#0xdc]','ldr r1,[r1,#0x12c]'),
        (0x21d8fb0,'cmp r2,#4','cmp r2,#6'),
        (0x21d8ff8,'mov r0,#4','mov r0,#6'),
        (0x21d90bc,'cmp r0,#4','cmp r0,#6'),
        (0x21d92f8,'add r0,r10,#0x124','add r0,r10,#0x144'),
        (0x21d930c,'ldrb r11,[r10,#0x128]','ldrb r11,[r10,#0x14a]'),
        (0x21d9360,'ldr r0,[r0,#0xdc]','ldr r0,[r0,#0x12c]'),
        (0x21d9408,'ldr r1,[r1,#0xdc]','ldr r1,[r1,#0x12c]'),
        (0x21d9428,'ldr r2,[r2,#0xdc]','ldr r2,[r2,#0x12c]'),
        (0x21d9990,'add r0,r5,#0x124','add r0,r5,#0x144'),
        (0x21d999c,'strb r4,[r5,#0x128]','strb r4,[r5,#0x14a]')):
        replace(at,new,old)
    if exp_gauges:
        import party6_exp_gauges as bars
        import party6_exp_v20 as bars_v20
        hook(0x21d8fbc,'''ldrb r0,[r4,#0x14a]; strb r0,[r4,#0x119];
            strb r0,[r4,#0x118]; mov r1,#20; mul r5,r0,r1;
            add r5,r5,#31; lsr r5,r5,#3; b 0x021d9004''','mov r5,#12')
        replace(0x21d9030,'mov r2,#30','mov r2,#24')
        replace(0x21d9048,'cmp r1,#255','cmp r1,#2')
        replace(0x21d92cc,'rsb r0,r0,#240','rsb r0,r0,#192')
        replace(0x21d9364,'cmp r8,#0','cmp r0,#0')
        replace(0x21d9368,'nop','cmpne r8,#0')
        replace(0x21d9414,'rsb r2,r0,#196','rsb r2,r0,#148')
        replace(0x21d9460,f'b {bars.POSITION}','mov r0,r9')
        hook(0x21d8e40,f'''push {{r1-r3,lr}}; mov r0,r5; bl {bars.INIT};
            pop {{r1-r3,lr}}; mov r0,#1''','mov r0,#1')
        hook(0x21d9468,f'''bl 0x02042068; push {{r0-r3,r12,lr}};
            mov r0,r9; mov r1,r6; bl {bars.ROW}; pop {{r0-r3,r12,lr}}''','bl 0x2042068')
        hook(0x21d8c4c,f'''push {{r1-r3,lr}}; mov r0,r4; bl {bars.TICK};
            pop {{r1-r3,lr}}; mov r0,#0''','mov r0,#0')
        hook(0x21f0a30,f'''bl 0x021f4fc8; push {{r1-r3,lr}};
            ldr r1,={bars_v20.STATE}; ldr r1,[r1]; cmp r1,#0; beq allowed;
            ldrb r2,[r1,#0x11a]; cmp r2,#1; bne allowed;
            ldrb r2,[r1,#0x11c]; cmp r2,#3; movne r0,#0;
          allowed: pop {{r1-r3,lr}}''','bl 0x21f4fc8')
    else:
        hook(0x21d8fbc,'mov r5,#12; cmp r0,#5; moveq r5,#15; cmp r0,#6; moveq r5,#17','mov r5,#12')
    # Level iterators stay compact (0..5). Only actor-taking calls translate
    # them to physical IDs, so native flags, scratch records and spell lists
    # cannot be indexed by sparse IDs 233/234.
    hook(0x21f0360,physical('r1','r1')+'; add r3,r0,#0x118','add r3,r0,#0x118')
    for at,reg in ((0x21edd58,'r2'),(0x21f089c,'r0'),(0x21f09a8,'r0'),
                   (0x21f09f8,'r1'),(0x21f0acc,'r1'),(0x21f2578,'r1'),(0x21f29d8,'r1')):
        replace(at,f'cmp {reg},#6',f'cmp {reg},#4')
    # Every old C+5770 record reference is redirected as a group, including
    # the before/after/delta subrecords and the capped-level XP path.
    for at,reg,offset,old in (
        (0x21f0958,'r0',-0x5000,'add r0,r10,#0x770'),
        (0x21f0ba8,'r0',-0x5000,'add r0,r10,#0x770'),
        (0x21f0bec,'r0',0x28-0x5400,'add r0,r10,#0x398'),
        (0x21f0c5c,'r3',0x14-0x5400,'add r3,r10,#0x384'),
        (0x21f0cc0,'r3',0x3c-0x5400,'add r3,r10,#0x3ac'),
        (0x21f0eb8,'r1',-0x5000,'add r1,r10,#0x770'),
        (0x21f0ec4,'r1',0x28-0x5400,'add r1,r10,#0x398'),
        (0x21f0f00,'r0',0x14-0x5400,'add r0,r10,#0x384'),
        (0x21f1108,'r0',0x28-0x5400,'add r0,r10,#0x398')):
        hook(at,f'ldr {reg},={base+LEVELS+offset}',old)
    hook(0x21f0d54,f'ldr ip,={base+LEVELS-0x5770}; add r0,ip,r0','add r0,r10,r0')
    hook(0x21f24c8,f'ldr ip,={base+LEVELS-0x5770}; mla r1,r7,r1,ip','mla r1,r7,r1,r8')
    hook(0x21f2900,f'ldr ip,={base+LEVELS-0x5770}; mla r2,r4,r2,ip','mla r2,r4,r2,r8')
    # Separate six-by-20 learned-spell lists and six counts. Neither can
    # grow in the native header without overwriting subsequent state.
    for at,reg,off,old in (
        (0x21edd64,'r0',SPELLS,'add r0,r8,#0x1c'),
        (0x21edd78,'r0',SPELL_COUNTS,'add r0,r8,#0x6c'),
        (0x21f0ce0,'r8',SPELLS,'add r8,r4,#0x1c'),
        (0x21f25fc,'r1',SPELLS,'add r1,r5,#0x1c')):
        hook(at,f'ldr {reg},={base+off}',old)
    replace(0x21edd6c,'mov r2,#0x78','mov r2,#0x20')
    replace(0x21edd80,'mov r2,#6','mov r2,#4')
    hook(0x21f23b8,f'ldr ip,={base+SPELLS-0x1c}; mla r2,r7,r0,ip','mla r2,r7,r0,r5')
    for at,dst,index,old in (
        (0x21f0cfc,'r1','r6','add r1,r4,r6'),
        (0x21f114c,'r0','r8','add r0,r4,r8'),
        (0x21f2490,'r0','r7','add r0,r5,r7'),
        (0x21f25f8,'r2','r7','add r2,r5,r7')):
        hook(at,f'ldr {dst},={base+SPELL_COUNTS-0x6c}; add {dst},{dst},{index}',old)
    # Shared tail-call adapters keep the original LR and native callee ABI.
    def calls(target,reg,sites,membership=False):
        nonlocal cursor
        where=base+cursor
        source=physical(reg,reg)+'; '
        if membership:
            source+=f'''ldr r0,={SIDE}; ldrb ip,[r0,#6]; mov r3,#0;
              member_loop: cmp r3,ip; bhs absent; ldrb r2,[r0,r3];
                cmp r1,r2; moveq r0,#1; bxeq lr; add r3,r3,#1; b member_loop;
              absent: mov r0,#0; bx lr; .ltorg'''
        else:source+=f'b {target}; .ltorg'
        payload=asm(source,where);code.append((where,payload));cursor+=len(payload)
        for at in sites:replace(at,f'bl {where}',f'bl {target}')
    calls(0x2086f00,'r1',(0x21f0aac,0x21f1280,0x21f18a8,0x21f23a0,0x21f24f4,0x21f2970),True)
    calls(0x200ff2c,'r1',(0x21f0c30,0x21f0d20,0x21f1128,0x21f14b8,
                         0x21f1578,0x21f16c0,0x21f16cc,0x21f1b20,0x21f23f8,0x21f24bc))
    calls(0x20e4c04,'r1',(0x21f0fc0,0x21f10b4,0x21f1b88,0x21f2448))
    replace(0x21f15e8,'lsr r1,r1,#24','asr r1,r1,#24')
    calls(0x21d8e4c,'r1',(0x21f0ee4,))
    calls(0x21f5228,'r0',(0x21f1188,0x21f2504,0x21f2980))
    for target,sites in ((0x21ce704,(0x21f1018,)),(0x21cc730,(0x21f102c,0x21f171c)),
                         (0x21c9e00,(0x21f1040,0x21f1738)),(0x21ccc34,(0x21f1724,)),
                         (0x21cd0d8,(0x21f1770,)),(0x21ccea4,(0x21f2610,))):
        calls(target,'r0',sites)
    # Post-combat animation reset uses display order including both extras.
    hook(0x21f510c,f'ldr r6,={SIDE-0xf78}','mov r6,r0')
    hook(0x21f5140,f'ldr r0,={SIDE+6}; ldrb r0,[r0]','ldrb r0,[r6,#0xf7c]')
    if exp_bonus:
        # Scale the final individual share exactly once, before both storage
        # and presentation. Native weighting/death filters remain upstream.
        # Fractional experience is rounded down; saturate instead of wrapping
        # for out-of-domain diagnostic inputs beyond native reward limits.
        bonus_op='adds r0,r0,r0' if exp_bonus==2 else 'adds r0,r0,r0,lsr #1'
        hook(0x21f4420,f'''bl 0x0200c5fc;
            cmp r0,#0; ble bonus_done;
            {bonus_op}; mvnvs r0,#0x80000000;
          bonus_done:''','bl 0x200c5fc')
    assert cursor<XP,(cursor,XP)
    assert len({a for a,_,_ in patch})==len(patch)
    return code,patch

def compiled(base,exp_gauges=False,exp_bonus=False):return build(base,exp_gauges,exp_bonus)[0]
def patches(base,exp_gauges=False,exp_bonus=False):return build(base,exp_gauges,exp_bonus)[1]
def data(base):return [(base+XP,bytes(STORAGE_END-XP))]
