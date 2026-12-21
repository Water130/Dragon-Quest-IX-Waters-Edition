# Historical Water’s Edition patch source. See README.md in this directory.
"""Six-person pre-purchase comparison and inventory in the native DQVC."""
from v57_stage import STAGE,worker,stats
from build_loot_rates import ROOT,SOURCE
from build_v57_release import patch,asm,ndspy
from install_party6 import sha,read,write
import struct,gc
V59='6621f9272674f5896780d1aae5a4576793793cec01c43f939ed2ad72b73bdf9b'
out=STAGE/'v60'
CANDIDATE=out/'Dragon Quest IX - Water Mod v60.nds'
BASE=0x2174830

def tables(src):
    # Two independent sets of labels. Reserve six cells per equipment
    # column, seven per consumable column (party plus bag). The other
    # catalogue labels (336, 470 and 475..478) are unchanged.
    shared=[]
    extended=[]
    def change(at,before,after,group=extended):
        assert struct.unpack_from('<I',src,at)[0]==before,hex(at)
        group.append((at,after))
    def literal(pos,old,new,group=extended):
        assert struct.unpack_from('<II',src,pos)==(3,1),hex(pos)
        change(pos+8,old,new,group)
    for i,at in enumerate([0xa00c,0xa0d8,0xa270,0xa1a4,0xa33c,0xa408]):
        literal(at,[450,454,458,462,466,471][i],434+6*i,shared)
    for i,at in enumerate([0xac70,0xad3c,0xaed4,0xae08]):
        literal(at,479+5*i,405+7*i,shared)
    # The upper list still has six articles. Compress row spacing only.
    for at in (0x68c8,0x709c):literal(at,13,11)
    for at in (0x69e8,0x6c1c,0x6d00,0x6db4,0x6e98,0x6fa0):literal(at,16,13)
    # Allocate 11 tile rows to each lower pane, at y=104. Equipment
    # occupies the gap between the stock list and quantity widget.
    assert 2912+30*11*32==13472 and 13472+19*11*32==20160
    assert 20160+11*5*32==21920 and 21920+16*11*32<=27808
    assert 27808+14*6*32==30496 and 30496+14*5*32<=32768
    literal(0xa660,15392,13472)
    # Keep both quantity windows (0x5E) separate from the seven
    # inventory lines behind them, including the bag and its total.
    literal(0xaa40-8*12,20864,20160)
    literal(0xb030,22624,21920)
    literal(0xb03c,7,8)
    literal(0xab5c,18,16)
    literal(0xad78,125,109)
    literal(0xae5c,127,111)
    literal(0xaf28,75,64)
    for at in (0xa678,0xaa40-6*12,0xb048):literal(at,15,13)
    # Height expressions in states 61 and 63 use a shared four-slot
    # variable, also needed by the post-purchase handoff. Localize here.
    for at in (0x9e74,0xaab4):
        change(at,1,3)
        change(at+4,5,1)
        change(at+8,64,6)
    for at in (0x9e80,0xaad8):literal(at,13,11)
    literal(0x9fdc,4,6)
    literal(0xac40,5,7)
    for at in (0xa078,0xa12c,0xa210,0xa2c4,0xa3a8,0xa474,0xacdc,0xad90,0xae74,0xaf40):
        literal(at,13,11)
    def packed(rows):return b''.join(struct.pack('<II',*row) for row in rows)+bytes(8)
    return packed(shared),packed(extended)

def apply(rom):
    ovs=rom.loadArm9Overlays()
    ov=ovs[4]
    assert ov.ramAddress+len(ov.data)==BASE and not ov.bssSize
    shared,extended=tables(rom.getFileByName('data/menu/auction.stb'))
    edits={}
    def append(blob):
        at=ov.ramAddress+len(ov.data)
        assert not len(blob)%4
        ov.data+=blob
        return at
    def emit(source):
        return append(asm(source+'\n.ltorg',ov.ramAddress+len(ov.data)))
    def direct(at,old,new):
        patch(ov,at,old,new)
        edits[at]=asm(new,at)
    changes=append(shared+extended)
    state=append(bytes(32)) # active row limit, count, party IDs, sentinel
    init=emit(f'''
        strh r1,[r2,#0x3c]
        push {{r4-r10,lr}}
        ldr r4,={state}
        mov r5,#4
        str r5,[r4]
        mov r7,#0
        ldr r5,=0x23dbf00
        ldrb r0,[r5,#7]
        cmp r0,#1
        bne native
        ldrb r6,[r5,#6]
        cmp r6,#5
        blo native
        cmp r6,#6
        bhi native
        mov r9,#0
    check:
        ldrb r1,[r5,r9]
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
        beq accept
        ldrb r0,[r0,#0x56b]
        tst r0,#15
        bne skip
    accept:
        ldrb r0,[r5,r9]
        add r1,r4,#8
        str r0,[r1,r7,lsl #2]
        add r7,r7,#1
    skip:
        add r9,r9,#1
        cmp r9,r6
        blo check
        cmp r7,#4
        bls native
        str r7,[r4,#4]
        mov r0,#6
        str r0,[r4]
    native:
        ldr r5,[r8,#0xfc]
        ldr r6,={changes}
        bl write_words
        ldr r0,[r4]
        cmp r0,#4
        beq ready
        bl write_words
    ready:
        pop {{r4-r10,lr}}
        mov r0,#0
        b 0x215827c
    write_words:
        ldm r6!,{{r0,r1}}
        cmp r0,#0
        strne r1,[r5,r0]
        bne write_words
        bx lr
    ''')
    direct(0x2158278,'strh r1,[r2,#0x3c]',f'b {init}')
    # Keep both four-element native stack buffers intact. Their readers
    # switch to a separate table in the extended layout. Unused rows and
    # the bag never become out-of-range actor lookups.
    for equip in (True,False):
        idx='r6' if equip else 'sl'
        reg='r7' if equip else 'r1'
        addr=emit(f'''
            ldr ip,={state}
            ldr r0,[ip]
            cmp r0,#4
            addne r0,ip,#8
            addeq r0,sp,#{12 if equip else 0}
            bx lr
        ''')
        for at in ([0x215cfac,0x215cfec] if equip else [0x215d7f4,0x215d830]):
            direct(at,f'add r0,sp,#{12 if equip else 0}',f'bl {addr}')
        check=emit(f'''
            ldr ip,={state}
            ldr r1,[ip]
            cmp r1,#4
            {"ldrne r1,[ip,#4]; moveq r1,#4" if equip else "mov r1,sb"}
            cmp {idx},r1
            {"movhs r0,r8; addhs r1,r6,#0xb2" if equip else ""}
            bhs {hex(0x215d2d0 if equip else 0x215d900)}
            ldr {reg},[r0,{idx},lsl #2]
            b {hex(0x215cfb4 if equip else 0x215d7fc)}
        ''')
        direct(0x215cfb0 if equip else 0x215d7f8,f'ldr {reg},[r0,{idx},lsl #2]',f'b {check}')
        limit=emit(f'''
            ldr ip,={state}
            ldr ip,[ip]
            {"" if equip else "add ip,ip,#1"}
            cmp {idx},ip
            bx lr
        ''')
        direct(0x215d348 if equip else 0x215d9d4,f'cmp {idx},#{4 if equip else 5}',f'bl {limit}')
    count=emit(f'''
        ldr ip,={state}
        ldr sb,[ip]
        cmp sb,#4
        ldrne sb,[ip,#4]
        bne 0x215d7ec
        ldrsh sb,[r2,#0x3a]
        b 0x215d7d0
    ''')
    direct(0x215d7cc,'ldrsh sb,[r2,#0x3a]',f'b {count}')
    # All references to the four/six column bases in these two callbacks.
    for old,new,register,sites in [
        (450,434,'r6',[0x215cfc8]),
        (454,440,'r6',[0x215d02c,0x215d0b0,0x215d114,0x215d2dc]),
        (458,446,'r6',[0x215d054,0x215d0d4,0x215d138,0x215d304]),
        (462,452,'r6',[0x215d040,0x215d0c0,0x215d124,0x215d2f0]),
        (466,458,'r6',[0x215d068,0x215d0e8,0x215d14c,0x215d318]),
        (471,464,'r6',[0x215d07c,0x215d0fc,0x215d160,0x215d32c]),
        (479,405,'sl',[0x215d80c,0x215d90c]),
        (484,412,'sl',[0x215d874,0x215d8dc,0x215d920,0x215d968,0x215d998]),
        (489,419,'sl',[0x215d894,0x215d8c4,0x215d940,0x215d9b8]),
        (494,426,'sl',[0x215d880,0x215d8b0,0x215d92c,0x215d9a4])
    ]:
        offset=0 if old==484 else 256
        for at in sites:
            dst={0x215d114:'sb',0x215d138:'sl'}.get(at,'r1')
            direct(at,f'add {dst},{register},#{old-offset}',f'add {dst},{register},#{new-offset}')
    # Physical IDs E9 and EA are unsigned. The v59 stat calculation
    # already supports these exact two records without global changes.
    for at in [0x215cff8,0x215d01c,0x215d098,0x215d83c]:
        direct(at,'asr r0,r0,#24','lsr r0,r0,#24')
    for at in [0x215d1ac,0x215d1c4]:
        direct(at,'bl 0x20ddb04','bl 0x2174800')
    inventory=emit('''
        cmp r1,#233
        cmpne r1,#234
        bne 0x2086c5c
        push {r3,r4,r5,r6,r7,lr}
        mov r6,r1
        mov r7,r0
        mov r5,r2
        bl 0x200f398
        mov r4,#0
        b 0x2086c94
    ''')
    direct(0x215d864,'bl 0x2086c5c',f'bl {inventory}')
    edits[BASE]=bytes(ov.data[BASE-ov.ramAddress:])
    assert BASE+len(edits[BASE])<=0x21842a0
    rom.files[ov.fileID]=ov.save(compress=False)
    rom.arm9OverlayTable=ndspy.code.saveOverlayTable(ovs)
    return edits,state
