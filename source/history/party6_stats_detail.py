# Historical Water’s Edition patch source. See README.md in this directory.
"""Expand status.stb's native caches and navigation to six physical actors.

Overlay 4 owns its helpers and relocated caches. The script arena adjustment
matches only the exact status.stb name; other scripts retain their old budget.
Physical IDs remain unchanged at actor lookups, compact indices address caches.
"""
import json,struct
from build_mod import ROOT,asm

BASE=0x02171060
SIZE=0x3000
SIDE=0x023dbf00
BUDGET=0x023d8ea0
BUDGET_END=0x023d9000
FLAGS=BASE+0x2000
KINDS=BASE+0x2010
ITEMS=BASE+0x2020
TEXTS=BASE+0x20a0
GUARD_ADDRESS=BASE+0x21a0
GUARD=b'P6-STATS-CACHE!!'


def build():
    code=[];patch=[];cursor=BASE
    def emit(at,src):
        b=asm(src+'; .ltorg',at);code.append((at,b));return len(b)
    def direct(at,old,new,module='overlay4'):
        patch.append((module,at,asm(new,at),asm(old,at)))
    def hook(at,old,body,condition='',tail=True):
        nonlocal cursor
        n=emit(cursor,body+(f'; b {at+4}' if tail else ''))
        direct(at,old,f'b{condition} {cursor}');cursor+=n
    def compact(reg):
        return f'cmp {reg},#233; moveq {reg},#4; cmp {reg},#234; moveq {reg},#5'
    def indexed(at,old,reg):
        hook(at,old,f'push {{ip}}; mrs ip,cpsr; {compact(reg)}; msr cpsr_f,ip; pop {{ip}}; {old}')

    # Match the native (game-state, byte-output)->count signature. The output
    # frames at every call below are enlarged or already contain six free bytes.
    cursor+=emit(cursor,f'''
        push {{r2-r4,lr}}; ldr r2,={SIDE}
        ldrb r3,[r2,#7]; cmp r3,#1; bne fallback
        ldrb r3,[r2,#6]; cmp r3,#6; bhi fallback
        cmp r3,#0; beq fallback
        mov r0,#0
      loop:
        ldrb r4,[r2,r0]; strb r4,[r1,r0]; add r0,r0,#1
        cmp r0,r3; blo loop
        pop {{r2-r4,pc}}
      fallback:
        pop {{r2-r4,lr}}; b 0x020114fc
    ''')
    for at in (0x215f7b8,0x215fa74,0x215fe2c,0x2162bac,0x2162e0c):
        direct(at,'bl 0x020114fc',f'bl {BASE}')

    # Next-character and Y-button functions used a saved r3 word as a four-byte
    # scratch array. Give them a real eight-byte local array and balance exits.
    for start,regs,returns in [
        (0x215fdfc,'r3-r11,lr',[(0x215fe14,'eq'),(0x215ff28,''),
            (0x215ffbc,''),(0x216003c,''),(0x216031c,'')]),
        (0x2162b84,'r3-r9,lr',[(0x2162c14,'eq'),(0x2162c28,'')])]:
        hook(start,f'push {{{regs}}}',f'push {{{regs}}}; sub sp,sp,#8')
        popregs=regs.replace('lr','pc')
        for at,cond in returns:
            hook(at,f'pop{cond} {{{popregs}}}',f'add sp,sp,#8; pop {{{popregs}}}',cond,False)
    direct(0x2162bc8,'mov r1,r8','ldrb r1,[sp,r8]')
    direct(0x2162be8,'cmp r8,#4','cmp r8,r6')

    # Place the stat builder's six-byte order after its native 0x80-byte locals.
    direct(0x2162ddc,'sub sp,sp,#0x80','sub sp,sp,#0x88')
    direct(0x2163084,'add sp,sp,#0x80','add sp,sp,#0x88')
    for at,reg in [(0x2162e04,'r1'),(0x2162eb8,'r1'),(0x2162f18,'r2')]:
        direct(at,f'add {reg},sp,#8',f'add {reg},sp,#0x80')
    for at,reg in [(0x2162e30,'r1'),(0x2162e4c,'r2')]:
        direct(at,f'mov {reg},#0x480',f'mov {reg},#0x6c0')
    for at,reg in [(0x2163344,'r1'),(0x2163354,'r2')]:
        direct(at,f'mov {reg},#0x1000',f'mov {reg},#0x1800')
    indexed(0x21603ac,'mla r2,r4,r2,r1','r4')
    # IP is a live multiplicand here, so preserve flags in a different register.
    hook(0x2162f24,'mla ip,r3,ip,r0',f'push {{r2}}; mrs r2,cpsr; {compact("r3")}; msr cpsr_f,r2; pop {{r2}}; mla ip,r3,ip,r0')

    # Equipment comparison and text caches. Eight slots per row preserve cheap
    # ARM shifts; only six slots can be selected. Spell lists at 2170B90 stay put.
    for address,target,sites in [
        (0x2170814,FLAGS,[0x215e9bc,0x215fdc8,0x21620fc,0x2162760]),
        (0x2170818,KINDS,[0x215e9b8,0x215fdc4,0x21620f8,0x216275c]),
        (0x2170888,ITEMS,[0x215e9b0,0x215fdcc]),
        (0x21704a4,TEXTS,[0x215e9c4,0x215fde4])]:
        for at in sites:patch.append(('overlay4',at,struct.pack('<I',target),struct.pack('<I',address)))
    for at,reg in [(0x215f960,'r6'),(0x215f994,'r7')]:direct(at,f'cmp {reg},#4',f'cmp {reg},#8')
    direct(0x215f9a0,'cmp r6,#7','cmp r6,#8')
    for at,dest,base,index in [
        (0x215f980,'r0','r2','r6'),(0x215e68c,'r1','r0','r8'),
        (0x215e6e8,'r0','r0','r8'),(0x215e7a0,'r1','r0','r8'),
        (0x215e858,'r0','r11','r9'),(0x215fb68,'r0','r0','r9'),
        (0x215fbc0,'r2','r0','r9')]:
        direct(at,f'add {dest},{base},{index},lsl #3',f'add {dest},{base},{index},lsl #4')
    for at,dest,base,index in [
        (0x215e7ac,'r0','r0','r8'),(0x215e8cc,'r0','r0','r9'),
        (0x215fb4c,'r1','r0','r9'),(0x215fbcc,'r1','r0','r9')]:
        direct(at,f'add {dest},{base},{index},lsl #4',f'add {dest},{base},{index},lsl #5')
    for at in (0x215e670,0x215e828):indexed(at,'lsl r5,r10,#1','r10')
    hook(0x215faa4,'lsl r4,r8,#1',f'push {{ip}}; mrs ip,cpsr; mov r4,r8; {compact("r4")}; lsl r4,r4,#1; msr cpsr_f,ip; pop {{ip}}')
    for at in (0x215fb54,0x215fbd8):direct(at,'str r0,[r1,r8,lsl #2]','str r0,[r1,r4,lsl #1]')
    direct(0x215fb80,'add r0,r9,r8,lsl #3','add r0,r9,r4,lsl #2')
    for at,cond in ((0x215fc0c,''),(0x215fc20,'ne')):
        direct(at,f'strb{cond} r1,[r0,r8]',f'strb{cond} r1,[r0,r4,lsr #1]')
    indexed(0x2161e24,'lsl r1,r3,#1','r3')
    hook(0x21622dc,'lsl r0,r8,#1',f'push {{ip}}; mrs ip,cpsr; mov r0,r8; {compact("r0")}; lsl r0,r0,#1; msr cpsr_f,ip; pop {{ip}}')
    hook(0x2162300,'ldrb r0,[r0,r8]',f'push {{r2,ip}}; mrs r2,cpsr; mov ip,r8; {compact("ip")}; ldrb r0,[r0,ip]; msr cpsr_f,r2; pop {{r2,ip}}')
    assert cursor<FLAGS,(hex(cursor),hex(FLAGS))
    code.append((FLAGS,bytes(GUARD_ADDRESS-FLAGS)+GUARD))

    # status.stb's large generic script arena exceeds the six-member field heap.
    # 160 KiB leaves more than 120 KiB after its native initialization. Keep the
    # exact native allocation for every other script, and preserve incoming flags.
    common=BUDGET+0x90
    for i,(at,reg) in enumerate([(0x21b2440,'r0'),(0x21b244c,'r1'),(0x21b2468,'r2')]):
        entry=BUDGET+i*0x30
        n=emit(entry,f'push {{r3,ip,lr}}; mrs r3,cpsr; bl {common}; msr cpsr_f,r3; mov {reg},ip; pop {{r3,ip,lr}}; b {at+4}')
        assert n<=0x30
        direct(at,f'mov {reg},#0x2f800',f'b {entry}','overlay17')
    n=emit(common,'''
        push {r0,lr}
        ldr ip,[r5,#0x24]; ldr r0,=0x74617473; cmp ip,r0; bne native
        ldr ip,[r5,#0x28]; ldr r0,=0x732e7375; cmp ip,r0; bne native
        ldr ip,[r5,#0x2c]; ldr r0,=0x00006274; cmp ip,r0; bne native
        mov ip,#0x28000; pop {r0,pc}
      native:
        mov ip,#0x2f800; pop {r0,pc}
    ''')
    assert common+n<=BUDGET_END,(hex(common+n),hex(BUDGET_END))
    return code,patch


def arm_native_load(emu,qa):
    def read(a,n):return bytes(emu.memory.read(a,a+n,1,False))
    def write(a,b):emu.memory.write(a,a+len(b),1,b)
    code,patches=build();state={'loads':0}
    assert read(BUDGET,BUDGET_END-BUDGET)==bytes(BUDGET_END-BUDGET),'Resident budget slot occupied'
    for module,a,new,old in patches:
        if module=='overlay17':assert read(a,len(old))==old,(hex(a),read(a,len(old)).hex())
    for a,b in code:
        if BUDGET<=a<BUDGET_END:write(a,b)
    for module,a,new,old in patches:
        if module=='overlay17':write(a,new)
    def loaded(a,n):
        meta=emu.memory.register_arm9[5]&0xffffffff
        if struct.unpack('<I',read(meta,4))[0]!=4:return
        for module,at,new,old in patches:
            if module=='overlay4':assert read(at,len(old))==old,(hex(at),read(at,len(old)).hex(),old.hex())
        for at,b in code:
            if BASE<=at<BASE+SIZE:write(at,b)
        for module,at,new,old in patches:
            if module=='overlay4':write(at,new)
        state['loads']+=1
        (qa/'stats_detail_manifest.json').write_text(json.dumps(dict(experimental=True,installed=False,**state),indent=2))
    emu.memory.register_exec(0x20cd45c,loaded,4)
    return dict(pending=True,overlay=4,base=hex(BASE),size=SIZE)
