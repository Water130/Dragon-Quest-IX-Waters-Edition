# Historical Water’s Edition patch source. See README.md in this directory.
"""VPC: use the actual formation only for the post-purchase outfit selector."""
from v57_stage import STAGE,worker,stats
from build_loot_rates import ROOT,SOURCE
from build_v57_release import patch,asm,ndspy
from install_party6 import sha,read,write
import struct,gc
V58='b80f7f97ef59f23d60a3bf33a952cb441748409605199a990162476f0ac2b735'
out=STAGE/'v59'
CANDIDATE=out/'Dragon Quest IX - Water Mod v59.nds'
BASE=0x2174060
START=0x10474
STAT=0x6824-6*12+8

def layout(src):
    # State 391. Fold identical name creation commands into the existing
    # binding loop, retaining the native string lookup and language settings.
    s=bytearray(src)
    def op(*args):return struct.pack('<III',*(args+(0,)*(3-len(args))))
    def push(x):return op(3,1,x)
    def replace(at,old,new):
        assert s[at:at+12]==push(old),hex(at)
        s[at:at+12]=push(new)
    assert s[STAT-8:STAT+4]==push(12)
    replace(0x104b0,10,13)
    replace(0x1051c,4,6)
    replace(0x108d0,4,6)
    replace(0x10a38+6*12,10,13)
    # Original 10x10 tiles at B60 abut the equipment frame. Move the
    # 10x13 backing tiles beyond the two other windows, within BG memory.
    replace(0x10a38+2*12,0xb60,0x4ce0)
    assert 0x4ce0+10*13*32<=0x6000
    program=s[START:0x10678]
    top=START+len(program)+48
    program+=s[0x10888:0x108e8]
    branch=len(program)
    program+=op(17)
    idx=op(1,0,1)
    program+=push(22)+push(802)+idx+op(6)
    program+=b''.join(push(i) for i in [3,21,3,998,12,21,13])+idx+op(8)+op(6)
    program+=push(10)+push(15)+op(21,10)
    program+=s[0x108f4:0x10954]
    # Row callback 23 refreshes the comparison and the recipient's name.
    program+=push(49)+push(802)+idx+op(6)+push(23)+op(21,3)
    program+=s[0x10954:0x1099c]+op(16,top-0x398)
    program[branch:branch+12]=op(17,START+len(program)-0x398)
    program+=s[0x109a8:0x10af8]
    assert len(program)<=0x10af8-START and len(program)%4==0
    counts=[0x1051c+8-START,top+24+8-START]
    for p in counts:assert program[p-8:p+4]==push(6)
    return bytes(program),counts

def apply(rom):
    ovs=rom.loadArm9Overlays()
    ov=ovs[4]
    assert ov.ramAddress+len(ov.data)==BASE and not ov.bssSize
    program,counts=layout(rom.getFileByName('data/menu/auction.stb'))
    edits={}
    def append(blob):
        at=ov.ramAddress+len(ov.data)
        assert not len(blob)%4
        ov.data+=blob
        return at
    def emit(source):
        return append(asm(source+'\n.ltorg',ov.ramAddress+len(ov.data)))
    def hook(at,old,entry,kind='bl'):
        data=asm(f'{kind} {entry}',at)
        patch(ov,at,old,data)
        edits[at]=data
    table=append(program)
    state=append(bytes(8)) # count, active, six unsigned physical IDs
    # Avoid increasing the native shared count: there are multiple four-word
    # scratch arrays on the stack, also used by the send-to-bag dialog.
    reset=emit(f'''
        ldr ip,={state}
        mov r1,#0
        strh r1,[ip]
        b 0x200f398
    ''')
    hook(0x2159a38,'bl 0x200f398',reset)
    collect=emit(f'''
        push {{r4-r8,lr}}
        ldr r4,=0x23dbf00
        ldr r5,={state}
        ldrb r0,[r4,#7]
        cmp r0,#1
        bne native
        ldrb r6,[r4,#6]
        cmp r6,#5
        blo native
        cmp r6,#6
        bhi native
        mov r7,#0
        mov r8,#0
    next:
        ldrb r1,[r4,r7]
        cmp r1,#4
        blo valid
        cmp r1,#233
        cmpne r1,#234
        bne native
    valid:
        ldr r0,=0x200f3a0
        ldr r0,[r0]
        bl 0x200ff2c
        cmp r0,#0
        beq skip
        ldr r0,[r0,#0x150]
        cmp r0,#0
        beq include
        ldrb r0,[r0,#0x56b]
        tst r0,#15
        bne skip
    include:
        ldrb r0,[r4,r7]
        add r1,r5,#2
        strb r0,[r1,r8]
        add r8,r8,#1
    skip:
        add r7,r7,#1
        cmp r7,r6
        blo next
        cmp r8,#4
        bls native
        strb r8,[r5]
        pop {{r4-r8,lr}}
        ldr r7,={state+2}
        mov r8,#0
        ldrb r5,[r7,#-2]
    eligibility:
        ldrb r0,[r7,r8]
        mov r1,r4
        bl 0x20dd4d4
        cmp r0,#0
        beq 0x2159b3c
        add r8,r8,#1
        cmp r8,r5
        blo eligibility
        b 0x2159b30
    native:
        pop {{r4-r8,lr}}
        ldr r0,=0x216fb50
        b 0x2159abc
    ''')
    hook(0x2159ab8,'ldr r0,[pc,#0xa4]',collect,'b')
    start=emit(f'''
        ldr r2,={state}
        ldrb ip,[r2]
        cmp ip,#5
        blo 0x21848a0
        push {{r4-r6,lr}}
        mov r3,#1
        strb r3,[r2,#1]
        ldr r3,[r0,#0xfc]
        ldr r4,={STAT}
        mov r5,#15
        str r5,[r3,r4]
        ldr r4,={START}
        add r3,r3,r4
        ldr r4,={table}
        ldr r5,={len(program)}
    copy:
        subs r5,r5,#4
        ldr r6,[r4,r5]
        str r6,[r3,r5]
        bne copy
        str ip,[r3,#{counts[0]}]
        str ip,[r3,#{counts[1]}]
        ldr r1,=0x391
        pop {{r4-r6,lr}}
        b 0x21848a0
    ''')
    hook(0x2159bb8,'bl 0x21848a0',start)
    end=emit(f'''
        ldr r2,={state}
        mov r3,#0
        strh r3,[r2]
        b 0x21848a0
    ''')
    hook(0x215a2c8,'bl 0x21848a0',end)
    length=emit(f'''
        ldr r1,={state}
        ldrb r2,[r1,#1]
        cmp r2,#0
        ldrsheq r0,[r0,#0x3a]
        ldrbne r0,[r1]
        bx lr
    ''')
    hook(0x2159494,'ldrsh r0,[r0,#0x3a]',length)
    resolve=emit(f'''
        ldr r1,={state}
        ldrb r2,[r1,#1]
        cmp r2,#0
        beq 0x21570f0
        ldrb r2,[r1]
        cmp r0,r2
        mvnhs r0,#0
        addlo r1,r1,#2
        ldrblo r0,[r1,r0]
        bx lr
    ''')
    for at in [0x21594a4,0x21571cc]:hook(at,'bl 0x21570f0',resolve)
    sixth=emit(f'''
        ldr r0,={state}
        ldrb r0,[r0,#1]
        cmp r0,#0
        mvneq r0,#0
        beq 0x21571c4
        mov r4,#5
        b 0x21571c8
    ''')
    hook(0x21571c0,'mvn r0,#0',sixth,'b')
    cached=emit('''
        asr r0,r0,#24
        cmn r0,#23
        cmnne r0,#22
        andeq r0,r0,#255
        b 0x2157150
    ''')
    hook(0x215714c,'asr r0,r0,#24',cached,'b')
    # Keep both the native comparison calculation and its stack arguments.
    # Bypass only the original signed 0..3 check for the two extra actors.
    preview=emit('''
        cmp r1,#233
        cmpne r1,#234
        bne 0x20ddb04
        push {r3,r4,r5,lr}
        mov r4,r3
        mov r3,#0
        mov r5,r0
        bl init
        b 0x20ddb18
    init:
        push {r4,r5,r6,lr}
        mov r6,r0
        b 0x20dd8ec
    ''')
    for at in [0x2159d64,0x2159d7c]:hook(at,'bl 0x20ddb04',preview)
    edits[BASE]=bytes(ov.data[BASE-ov.ramAddress:])
    assert BASE+len(edits[BASE])<=0x21842a0
    rom.files[ov.fileID]=ov.save(compress=False)
    rom.arm9OverlayTable=ndspy.code.saveOverlayTable(ovs)
    return edits,state

def main():
    out.mkdir(exist_ok=True)
    source=SOURCE if sha(SOURCE)==V58 else ROOT/'build/rollback/Dragon Quest IX - Water Mod v58.nds'
    assert sha(source)==V58
    worker.check()
    print('Free C, E, commit, pagefile',stats(),flush=True)
    rom=ndspy.rom.NintendoDSRom.fromFile(str(source))
    edits,state=apply(rom)
    rom.saveToFile(str(CANDIDATE))
    del rom
    gc.collect()
    rom=ndspy.rom.NintendoDSRom.fromFile(str(CANDIDATE))
    ov=rom.loadArm9Overlays([4])[4]
    for a,data in edits.items():
        p=a-ov.ramAddress
        assert ov.data[p:p+len(data)]==data
    h=sha(CANDIDATE)
    write(out/'manifest.json',dict(version=59,installed=False,base_sha256=V58,candidate_sha256=h,
        source_files={'build_v59.py':sha(ROOT/'tools/build_v59.py')},overlay=4,state=hex(state),
        patches={hex(k):len(v) for k,v in edits.items()}))
    print(h,hex(state),len(edits[BASE]),stats())
