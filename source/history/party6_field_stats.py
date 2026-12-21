# Historical Water’s Edition patch source. See README.md in this directory.
"""Six local targets in the native individual-character statistics selector.

The overview and script-driven next-character handling are separate work.
"""
import json,struct
from build_mod import ROOT,asm

BASE=0x021743c0
SIZE=0x1000
SIDE=0x023dbf00
EXTRA=0x023d8e20
GUARD=b'P6-STATS-SELECT!'


def build():
    code=[];patch=[]
    def emit(a,src,limit):
        b=asm(src+'; .ltorg',a);assert len(b)<=limit,(hex(a),len(b))
        code.append((a,b))
    def direct(a,old,new,module='overlay2'):
        patch.append((module,a,asm(new,a),asm(old,a)))
    emit(BASE,f'''
        push {{r4-r10,lr}}
        mov r4,r0; mov r5,r1; ldr r6,={SIDE}
        ldrb r0,[r6,#7]; cmp r0,#1; bne fallback
        ldrb r7,[r6,#6]; cmp r7,#6; bhi fallback
        mov r8,#0; mov r9,#0
      loop:
        cmp r8,r7; bhs done
        ldrb r10,[r6,r8]
        bl 0x0200f398; mov r1,r10; bl 0x0200fe00
        cmp r0,#0; beq next
        ldr r1,[r0,#0x1c4]; cmp r1,#0; bne next
        bl 0x02061be8; cmp r0,#0; bne next
        strb r10,[r4,r9]; add r9,r9,#1
      next:
        add r8,r8,#1; b loop
      done:
        strb r9,[r5]; mov r0,r9; pop {{r4-r10,pc}}
      fallback:
        mov r0,r4; mov r1,r5; pop {{r4-r10,lr}}; b 0x020dc4e0
    ''',0x180)
    emit(BASE+0x180,f'''
        push {{r4,lr}}; sub sp,sp,#8
        mov r0,sp; add r1,sp,#7; bl {BASE}
        ldrb r0,[sp,#7]; add sp,sp,#8; pop {{r4,pc}}
    ''',0x80)
    for a in (0x215e280,0x2164e08):direct(a,'bl 0x020dc4e0',f'bl {BASE}')
    direct(0x2162008,'bl 0x020dc438',f'bl {BASE+0x180}')
    for a,reg,ptr,index in [
        (0x215e294,'r1','r11','r7'),(0x215e330,'r1','r5','r6'),
        (0x215e344,'r1','r5','r6'),(0x215e378,'r1','r5','r6'),
        (0x215e398,'r1','r5','r6'),(0x215e3c0,'r1','r5','r6'),
        (0x2164e1c,'r1','r11','r9'),(0x2164fb4,'r0','r0','r1'),
        (0x2164fdc,'r1','r1','r2'),(0x2165030,'r1','r6','r1'),
        (0x2165068,'r1','r1','r2')]:
        direct(a,f'ldrsb {reg},[{ptr},{index}]',f'ldrb {reg},[{ptr},{index}]')
    # Fetch the true actor name. Parent+1AB0 contains exactly four cached names.
    old=('add r0,r10,#0xab0','add r2,r0,#0x1000','ldrsb r1,[r5,r6]',
         'mov r0,#0x3c','mla r2,r1,r0,r2')
    new=('mov r0,r4','ldrb r1,[r5,r6]','bl 0x0200fe00','ldr r2,[r0,#0x134]','mov r0,r0')
    for i,(o,n) in enumerate(zip(old,new)):direct(0x215e3dc+i*4,o,n)
    # Local extra characters form a singleton ownership group, exactly like
    # native local characters. Keep the network grouping function unchanged.
    emit(EXTRA,'''
        cmp r0,#233; cmpne r0,#234; bne original
        push {r4-r6,lr}; mov r4,r1; mov r5,r2; mov r6,r0
        bl 0x0200f398; mov r1,r6; bl 0x0200fe00
        cmp r0,#0; beq absent
        ldr r0,[r0,#0x1c4]; cmp r0,#0; bne absent
        cmp r4,#0; strbne r6,[r4]
        mov r0,#1; strb r0,[r5]; pop {r4-r6,pc}
      absent:
        mov r0,#0; strb r0,[r5]; pop {r4-r6,pc}
      original:
        push {r4-r11,lr}; b 0x020dc55c
    ''',0x80)
    direct(0x20dc558,'push {r4-r11,lr}',f'b {EXTRA}','arm9')
    return code,patch


def run(emu,qa):
    def read(a,n):return bytes(emu.memory.read(a,a+n,1,False))
    def write(a,b):emu.memory.write(a,a+len(b),1,b)
    code,patches=build()
    import party6_battle_ui_storage as storage
    assert storage.GUARD_AFTER+16<=EXTRA and EXTRA+0x80<=0x23d9000
    assert read(EXTRA,0x80)==bytes(0x80),'Resident helper slot occupied'
    for module,a,new,old in patches:assert read(a,len(old))==old,(hex(a),read(a,len(old)).hex(),old.hex())
    for a,b in code:write(a,b)
    write(BASE+SIZE-16,GUARD)
    for module,a,new,old in patches:write(a,new)
    report=dict(experimental=True,installed=False,selector_code=hex(BASE),resident_helper=hex(EXTRA),
        pending=['script budget is still a private diagnostic','next-character script','six-column overview'])
    (qa/'stats_selector_manifest.json').write_text(json.dumps(report,indent=2))
    import importlib,party6_stats_detail
    importlib.reload(party6_stats_detail)
    report['detail']=party6_stats_detail.arm_native_load(emu,qa)
    import party6_stats_overview
    importlib.reload(party6_stats_overview)
    report['overview']=party6_stats_overview.run(emu)
    return report
