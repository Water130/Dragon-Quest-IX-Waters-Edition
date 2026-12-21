# Historical Water’s Edition patch source. See README.md in this directory.
"""Six-row native shop widgets, reusing inactive one/two/three-person labels.

No additional widget allocation. Only the six-person shop mutates the loaded
controller; every original party-size branch remains available for <=4.
"""
import struct
from party6_object_probe import canonical
ENTRIES={}

def extend(emit,data_emit,direct,hook):
    # source label, destination start, count, first Y, stride, Y-only flag.
    rows=[(61,28,6,14,10,0),(65,34,6,14,10,0),(69,40,6,14,10,0),
          (73,46,6,14,10,0),(77,52,6,14,10,0),(81,58,1,1,0,0),
          (337,325,6,14,10,0),(341,331,6,14,10,0),
          (100,92,6,20,12,0),(99,98,1,4,0,0),
          (133,120,6,20,12,0),(137,126,1,92,0,0),(132,127,1,4,0,0),
          (266,233,6,7,10,0),(270,239,1,67,0,0),
          (271,240,7,8,10,0),(276,247,7,8,10,0),(281,254,6,7,10,0),
          (7,7,6,8,12,1),(13,13,6,8,12,1),(19,19,6,8,12,1),
          (25,25,3,83,0,1)]
    row_table=data_emit(b''.join(struct.pack('<HH4B',*r) for r in rows)+bytes(8))
    # Children use the native 4*old_count allocation (16-bit references).
    # Each new count stays within that measured allocation, including guards.
    groups=[(7,14,10,0,0,list(range(28,59))+list(range(325,337))),
            (13,3,13,92,6,[98,*range(92,98)]),
            (20,2,14,120,7,[127,*range(120,127)]),
            (28,14,10,0,0,list(range(233,260))),
            (15,16,6,0,0,[]),
            (3,2,12,0,0,[])]
    children=data_emit(b''.join(struct.pack('<'+'H'*len(g[5]),*g[5]) for g in groups))
    offset=0;packed=[]
    for gid,y,height,start,count,ids in groups:
        packed.append(struct.pack('<6HI',gid,y,height,start,count,len(ids),children+offset))
        offset+=len(ids)*2
    group_table=data_emit(b''.join(packed)+bytes(16))
    setup=emit(f'''push {{r4-r11,lr}}; add r1,r0,#0x1000; ldr r1,[r1,#0x30]
        cmp r1,#4; bls finish; ldr r4,[r0,#0x89c]; ldr r5,[r4,#4]
        ldr r6,={row_table}; mov r11,#48
      record: ldrb r8,[r6,#4]; cmp r8,#0; beq groups; mov r7,#0
        ldrh r9,[r6,#2]; ldrb r10,[r6,#5]
      row: mla r3,r9,r11,r5; ldrb r0,[r6,#7]; cmp r0,#0; bne position
        ldrh r0,[r6]; mla r0,r11,r0,r5; mov r1,r3; mov r2,#12
      copy: ldr ip,[r0],#4; str ip,[r1],#4; subs r2,r2,#1; bne copy
        strh r9,[r3,#4]
      position: strh r10,[r3,#8]; add r7,r7,#1; add r9,r9,#1
        ldrb r0,[r6,#6]; add r10,r10,r0; cmp r7,r8; blo row
        add r6,r6,#8; b record
      groups: ldr r6,={group_table}; ldr r4,[r4,#12]
      group: ldrh r0,[r6]; cmp r0,#0; beq finish; mov r1,#24; mla r7,r0,r1,r4
        ldrh r0,[r6,#2]; strh r0,[r7,#12]; ldrh r0,[r6,#4]; strh r0,[r7,#16]
        ldrh r2,[r6,#10]; cmp r2,#0; beq next
        strb r2,[r7,#19]; ldr r1,[r7]; ldr r0,[r6,#12]
      children: ldrh r3,[r0],#2; strh r3,[r1],#2; subs r2,r2,#1; bne children
        ldrh r8,[r6,#8]; cmp r8,#0; beq next; ldrh r9,[r6,#6]; mov r10,#0
      chain: mla r3,r9,r11,r5; mov r0,#0; cmp r10,#0; subne r0,r3,#48; str r0,[r3,#24]
        mov r0,#0; add r10,r10,#1; cmp r10,r8; addlo r0,r3,#48; str r0,[r3,#28]
        mov r0,#0; str r0,[r3,#32]; str r0,[r3,#36]; add r9,r9,#1; cmp r10,r8; blo chain
      next: add r6,r6,#16; b group
      finish: pop {{r4-r11,pc}}''')
    ENTRIES.update(setup=setup,row_table=row_table,group_table=group_table)
    hook(0x2175164,'bl 0x208109c',f'''bl 0x208109c; push {{r0-r12,lr}}
        mov r0,sl; bl {setup}; pop {{r0-r12,lr}}''')
    # Six-person comparison uses the repurposed contiguous column IDs.
    hook(0x2176a50,'cmp r0,#2','''cmp r0,#4; bls native
        mov fp,#28; mov r0,#34; str r0,[sp,#0x28]; mov r4,#40
        mov r0,#46; str r0,[sp,#0x24]; mov r5,#52
        mov r0,#58; str r0,[sp,#0x20]; mov r0,#7; str r0,[sp,#0x2c]
        ldr r0,=325; str r0,[sp,#0x1c]; ldr r6,=331; b 0x2176b2c
      native: cmp r0,#2''')
    hook(0x2176fbc,'cmp r1,#2','''cmp r1,#4; bls native
        mov r5,#28; mov r6,#233; mov r7,#240; mov fp,#247; mov r8,#254; b 0x2177028
      native: cmp r1,#2''')
    # Selector labels are contiguous, so all native index arithmetic remains.
    hook(0x2177334,'cmp r1,#4','''cmp r1,#4; bls native
        mov r6,#13; mov r7,#92; b 0x2177358
      native: cmp r1,#4''')
    hook(0x2177858,'cmp r0,#4','''cmp r0,#4; bls native
        mov r6,#20; mov r7,#120; b 0x217787c
      native: cmp r0,#4''')
    for at,reg,branch in ((0x2175e4c,'r0',0x2175e7c),
                          (0x217972c,'r0',0x2179774),
                          (0x2179e6c,'r1',0x2179e9c),
                          (0x217a518,'r0',0x217a560)):
        # Default switch branch is reached only for >4; count zero keeps its
        # own table entry and original native behavior.
        old={0x2175e4c:0x2175e80,0x217972c:0x2179780,
             0x2179e6c:0x2179ea0,0x217a518:0x217a56c}[at]
        direct(at,f'b {old}',f'b {branch}')
    for at in (0x21793d8,0x21793dc,0x21793e0,0x217a7a4):
        # EQ count-four selection is also the six-person group selection.
        old={0x21793d8:'addeq r0,r4,#0xf00',0x21793dc:'moveq r1,#0xd',
             0x21793e0:'strheq r1,[r0,#0xfe]',0x217a7a4:'moveq r6,#0x14'}[at]
        direct(at,old,old.replace('eq','hs',1))
    # Signed physical IDs E9/EA must never be treated as remote characters.
    for at,reg in ((0x2176bb8,'r0'),(0x2176bdc,'r0'),(0x21770c0,'r1'),
                   (0x21773c8,'r0'),(0x21778f0,'r0')):
        direct(at,f'asr {reg},{reg},#24',f'lsr {reg},{reg},#24')
    # These are non-leaf shop functions with LR saved by their prologues.
    # Shared load adapters preserve every other register and NZCV, including
    # the compare immediately preceding the conditional 0x43/0x44 loads.
    from build_mod import ROOT
    from capstone import Cs,CS_ARCH_ARM,CS_MODE_ARM
    raw=(ROOT/'analysis/overlay_003.bin').read_bytes();adapters={};cs=Cs(CS_ARCH_ARM,CS_MODE_ARM);sites=[]
    for at in range(0x2175300,0x217bce0,4):
        decoded=list(cs.disasm(raw[at-0x21536e0:at-0x21536e0+4],at))
        if not decoded:continue
        i=decoded[0]
        if i.mnemonic not in ('ldrsb','ldrsbeq') or not any(x in i.op_str for x in ('#0x43]','#0x44]')):continue
        old=i.mnemonic+' '+i.op_str;reg=i.op_str.split(',')[0]
        key=i.op_str
        if key not in adapters:
            adapters[key]=emit(f'''push {{ip}}; mrs ip,cpsr; ldrsb {key};
                {canonical(reg)} msr cpsr_f,ip; pop {{ip}}; bx lr''')
        direct(i.address,old,f'bl{"eq" if i.mnemonic.endswith("eq") else ""} {adapters[key]}')
        sites.append(i.address)
    ENTRIES['load_adapters']=adapters
    ENTRIES['load_sites']=sites
    assert len(sites)==31,len(sites)
    direct(0x21753c4,'bl 0x200ffa4','bl 0x200fd80')
    # Native comparison initializer admits only IDs 0..3. Its body already
    # uses the general actor accessor; enter it with the identical prologue.
    preview=emit('''cmp r1,#233; cmpne r1,#234; bne 0x20dd8c4
        push {r4,r5,r6,lr}; mov r6,r0; b 0x20dd8ec''')
    direct(0x2175418,'bl 0x20dd8c4',f'bl {preview}')
    ENTRIES['preview']=preview
    # Carrying-list, item count and character-versus-bag routing still use
    # explicit 0..3 guards even after signed byte loads are normalized.
    # Preserve the following MOVLE and all existing sentinel behavior.
    for at,reg in ((0x2177adc,'r1'),(0x2179fa8,'r1'),(0x217a6c0,'r0')):
        hook(at,f'cmp {reg},#3',f'cmp {reg},#233; cmpne {reg},#234; cmpne {reg},#3')
