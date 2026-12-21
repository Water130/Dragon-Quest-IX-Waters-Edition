# Historical Water’s Edition patch source. See README.md in this directory.
"""Relocated seven-ally target list for the private battle UI prototype."""
import hashlib,json,struct
from pathlib import Path
from build_mod import ROOT,asm
from party6_battle_list import ENTRY as LIST_ENTRY
from party6_order import SIDE

SIZE=0x1000;TARGETS=0xc00;COUNT=0xc08
GUARD=b'P6-TARGETS-END!!'
SUBMIT_LOOPS=((0x02169a24,0x02169a28,'r6'),
              (0x021dac68,0x021dac6c,'r8'),
              (0x021dacb4,0x021dacb8,'r7'),
              (0x021d96bc,0x021d96c0,'r9'))
POINTERS=[(0x0217f128,'r1',TARGETS,'add r1,r6,#0x74'),
          (0x0217f12c,'r2',COUNT,'add r2,r6,#0x78'),
          (0x0217f13c,'r1',TARGETS,'add r1,r6,#0x74'),
          (0x0217f1e4,'r1',TARGETS,'add r1,r6,#0x74'),
          (0x0217f1e8,'r2',COUNT,'add r2,r6,#0x78'),
          (0x0217f1f0,'r0',TARGETS,'add r0,r6,#0x74'),
          (0x0217f1f4,'r1',COUNT,'add r1,r6,#0x78'),
          (0x0217f20c,'r0',TARGETS,'add r0,r6,#0x74'),
          (0x0217f238,'r1',TARGETS,'add r1,r6,#0x74'),
          (0x0217f23c,'r2',COUNT,'add r2,r6,#0x78'),
          (0x0217f248,'r0',TARGETS,'add r0,r6,#0x74'),
          (0x0217f250,'r1',COUNT,'add r1,r6,#0x78'),
          (0x0217f268,'r0',TARGETS,'add r0,r6,#0x74')]
COUNTS=[(0x0217995c,'r0','ldrsb r0,[r9,#0x78]'),
        (0x02179b58,'r0','ldrsb r0,[r10,#0x78]'),
        (0x0217f138,'r2','ldrsb r2,[r6,#0x78]'),
        (0x0217f204,'r1','ldrsb r1,[r6,#0x78]'),
        (0x0217f260,'r1','ldrsb r1,[r6,#0x78]')]

def compiled(base):
    out=[]
    def emit(off,src,limit):
        b=asm(src,base+off);assert len(b)<=limit,(hex(off),len(b));out.append((base+off,b))
    # Native routine had two four-byte stack buffers. Allocate eight-byte
    # scratch and use the established native extended order publisher.
    emit(0,f'''
        push {{r3-r9,lr}}; sub sp,sp,#8;
        mov r4,r0; mov r5,r1; mov r6,r2; mov r7,#0;
        mov r0,#0; strb r0,[r6]; mvn r1,#0; str r1,[r5]; str r1,[r5,#4];
        bl 0x0200f398; mov r1,sp; bl {LIST_ENTRY['order']};
        mov r8,r0; cmp r8,#7; bhi done;
      loop:
        cmp r7,r8; bhs done;
        ldrb r9,[sp,r7]; mov r0,r4; mov r1,r9; bl 0x02161318;
        cmp r0,#0; beq next;
        ldrb r1,[r6]; strb r9,[r5,r1]; add r1,r1,#1; strb r1,[r6];
      next:
        add r7,r7,#1; b loop;
      done:
        add sp,sp,#8; pop {{r3-r9,pc}}
    ''',0x100)
    # Modes 1/2 preserve the original exclude-nonparty/exclude-self semantics.
    # Byte 255 is the empty sentinel; 233/234 are valid physical identities.
    emit(0x100,f'''
        push {{r3-r9,lr}}; mov r4,r0; mov r5,r1; and r6,r2,#255;
        mov r7,r3; ldrb r8,[r5]; cmp r8,#7; bhi done;
        mov r9,#0; mov r3,#0;
      loop:
        cmp r3,r8; bhs finish;
        ldrb r2,[r4,r3]; cmp r2,#255; beq next;
        cmp r7,#2; cmpeq r2,r6; beq skip_self;
        cmp r7,#1; bne retain;
        ldr ip,={SIDE}; ldrb r1,[ip,#6]; mov r0,#0;
      party:
        cmp r0,r1; bhs next;
        ldrb lr,[ip,r0]; cmp lr,r2; beq retain;
        add r0,r0,#1; b party;
      skip_self:
        cmp r7,#2; beq next;
      retain:
        strb r2,[r4,r9]; add r9,r9,#1;
      next:
        add r3,r3,#1; b loop;
      finish:
        strb r9,[r5]; mvn r0,#0;
      clear:
        cmp r9,#8; bhs done;
        strb r0,[r4,r9]; add r9,r9,#1; b clear;
      done:
        pop {{r3-r9,pc}}; .ltorg
    ''',0x100)
    emit(0x200,f'''push {{r1}}; ldr r1,={base+TARGETS}; ldrb r0,[r1,r8];
        pop {{r1}}; b 0x02179ae4; .ltorg''',0x40)
    emit(0x240,'''push {r0-r3,ip,lr}; mov r1,r0; mov r0,r10;
        bl 0x02161318; mov r7,r0; pop {r0-r3,ip,lr}; b 0x02179ae8''',0x40)
    for i,(at,dst,offset,old) in enumerate(POINTERS):
        emit(0x300+i*0x20,f'ldr {dst},={base+offset}; b {at+4}; .ltorg',0x20)
    for i,(at,dst,old) in enumerate(COUNTS):
        emit(0x500+i*0x20,f'ldr {dst},={base+COUNT}; ldrb {dst},[{dst}]; b {at+4}; .ltorg',0x20)
    # The action serializer separately classified only IDs 0..3 as allies.
    # Preserve FF/negative sentinels while recognizing our physical IDs.
    emit(0x600,'''ldrsb r1,[r10,#0x2e]; ldrb r9,[r10,#0x1d];
        cmn r1,#23; moveq r1,#233;
        cmn r1,#22; moveq r1,#234;
        cmn r1,#50; moveq r1,#206;
        cmp r1,#4; movlo r0,#1; blo done;
        cmp r1,#233; cmpne r1,#234; cmpne r1,#206;
        moveq r0,#1; movne r0,#0;
      done: b 0x021699c8''',0x80)
    # These loops visit actor IDs, not array offsets. The existing relocated
    # UI/action-record accessors own the sparse-ID mapping. CE receives its
    # native ally-AI command in this lifecycle; it remains unselectable manually.
    for i,(advance,bound,reg) in enumerate(SUBMIT_LOOPS):
        emit(0x700+i*0x20,f'''cmp {reg},#3; moveq {reg},#206; beq done;
            cmp {reg},#206; moveq {reg},#233; addne {reg},{reg},#1;
            done: b {advance+4}''',0x20)
    emit(0x800,f'''mov r4,#0; strb r4,[r6,#0x87];
        ldr ip,={SIDE}; ldrb r1,[ip,#6]; mov r2,#0;
      loop: cmp r2,r1; bhs done;
        ldrb r0,[ip,r2]; cmp r9,r0; moveq r4,#1; beq done;
        add r2,r2,#1; b loop;
      done: b 0x021dcd8c; .ltorg''',0x80)
    return out

def patches(base):
    specs=[(0x0217edd4,f'b {base}','push {r3-r9,lr}'),
           (0x0217ee7c,f'b {base+0x100}','push {r3-r9,lr}'),
           (0x02179ae0,f'b {base+0x200}','ldrsb r0,[r0,#0x74]'),
           (0x02179ae4,f'b {base+0x240}','mla r7,r0,r4,r5'),
           (0x021699a8,f'b {base+0x600}','ldrsb r1,[r10,#0x2e]'),
           (0x021dcd50,f'b {base+0x800}','ldr r0,[sp]'),
           (0x0217bb8c,'ldrb r2,[r2,r0]','ldrsb r2,[r2,r0]'),
           (0x0217bc88,'ldrb r1,[r2,r1]','ldrsb r1,[r2,r1]'),
           (0x0217bd30,'ldrb r3,[r4,r3]','ldrsb r3,[r4,r3]')]
    specs += [(a,f'b {base+0x300+i*0x20}',old) for i,(a,dst,offset,old) in enumerate(POINTERS)]
    specs += [(a,f'b {base+0x500+i*0x20}',old) for i,(a,dst,old) in enumerate(COUNTS)]
    for i,(advance,bound,reg) in enumerate(SUBMIT_LOOPS):
        specs.extend(((advance,f'b {base+0x700+i*0x20}',f'add {reg},{reg},#1'),
                      (bound,f'cmp {reg},#235',f'cmp {reg},#4')))
    return [(a,asm(n,a),asm(o,a)) for a,n,o in specs]

def refresh(emu,native_call):
    """Populate the real spell, ability and item descriptors, in overlay 26.

    Runtime-only probe: the fixtures were created before the two extra UI
    records had a full personal-list initializer. Call it for all six now.
    """
    def word(a):return struct.unpack('<I',bytes(emu.memory.read(a,a+4,1,False)))[0]
    ui=word(0x02184290);context=ui-0x3760
    assert bytes(emu.memory.read(0x021dc8fc,0x021dc904,1,False))==asm('push {r3-r11,lr}; sub sp,sp,#0x600',0x021dc8fc)
    ids=list(bytes(emu.memory.read(SIDE,SIDE+6,1,False)))
    for physical in ids:
        native_call({'address':'0x021dc8fc','args':[0,0,0,ui],
                     'stack':[context+0xe98,context+0xea0,physical]})
    return ids

def run(emu,native_call,qa):
    def read(a,n):return bytes(emu.memory.read(a,a+n,1,False))
    def write(a,b):emu.memory.write(a,a+len(b),1,b)
    assert read(SIDE+7,1)==b'\1' and read(SIDE+6,1)[0]<=6
    for a,n,o in patches(0x023c0000):assert read(a,len(o))==o,(hex(a),read(a,len(o)).hex())
    base=native_call({'address':'0x02012d98','args':[0x02114e20,SIZE]})
    assert 0x022a4000<=base and base+SIZE<=0x023d6000
    payload=bytearray(b'\xa5'*SIZE)
    for a,b in compiled(base):payload[a-base:a-base+len(b)]=b
    payload[TARGETS:TARGETS+8]=b'\xff'*8;payload[COUNT]=0;payload[-16:]=GUARD
    assert len(payload)==SIZE
    write(base,payload)
    for a,n,o in patches(base):write(a,n)
    refresh(emu,native_call)
    report=dict(experimental=True,installed=False,allocation=hex(base),size=SIZE,
                source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                limitations=['Ally-target prototype; automatic guests and full action effects require validation'])
    (qa/'ally_targets_manifest.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    return report
