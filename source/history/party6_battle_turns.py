# Historical Water’s Edition patch source. See README.md in this directory.
"""Sparse permanent-ally identities in the native turn scheduler.

Story fighters use the native ally tactics path, alongside 0..3/233/234.
Manual selection still excludes AI-controlled actors. This is deliberately not a widened numeric interval.
"""
import hashlib,json,struct
from pathlib import Path
from build_mod import ROOT,asm

SIZE=0x1000
GUARD=b'P6-TURN-GUARD!!!'
LOADER=0x020cd45c
TABLE=0xc00
COUNTERS=0xe00
CHECKS=[
    (0x0215d764,0x0215d774,'r0','r1'),
    (0x0215d7b0,0x0215d7c0,'r0','r1'),
    (0x0215d7e4,0x0215d7f4,'r0','r1'),
    (0x0215d920,0x0215d930,'r1','r0'),
    (0x0215da80,0x0215da90,'r1','r0'),
    (0x0215db00,0x0215db10,'r1','r0'),
    (0x021576f0,0x02157708,'r7','r0'),
]

def compiled(base,table=None,counters=None):
    table=base+TABLE if table is None else table
    counters=base+COUNTERS if counters is None else counters
    result=[]
    for i,(at,end,src,dst) in enumerate(CHECKS):
        code=asm(f'''cmp {src},#4; movlo {dst},#1; blo done;
            cmp {src},#233; cmpne {src},#234; cmpne {src},#206;
            moveq {dst},#1; movne {dst},#0;
          done: b {end}''',base+i*0x40)
        assert len(code)<=0x40
        result.append((base+i*0x40,code))
    # Overlay 24 repeats the old four-player classification when resolving
    # targets. Redirect this known call edge for the extra permanents and guest.
    # Other callers retain their original target routine.
    result.append((base+0x200,asm('''
        push {r3,ip}; ldr ip,=0x021eb820; cmp lr,ip; bne native;
        ldr ip,[r1,#0x10]; ldrh ip,[ip,#0x20];
        cmp ip,#233; cmpne ip,#234; cmpne ip,#206;
        pop {r3,ip}; beq 0x021540c8; b original;
      native: pop {r3,ip};
      original: push {r3-r11,lr}; b 0x02154410; .ltorg
    ''',base+0x200)))
    # FS_StartOverlay, after backward decompression and before the native
    # instruction/data cache flush. R5 is the verified overlay metadata.
    result.append((base+0x300,asm(f'''
        push {{r0-r4,ip,lr}}; mrs ip,cpsr; push {{ip}};
        ldr r4,[r5]; ldr r0,={table}; ldr r1,[r0],#4;
      loop:
        cmp r1,#0; beq done;
        ldr r2,[r0]; cmp r2,r4; bne next;
        ldr r2,[r0,#4]; ldr r3,[r2]; ldr ip,[r0,#8];
        cmp r3,ip; beq apply;
        ldr ip,[r0,#12]; cmp r3,ip; beq next;
        ldr ip,={counters+4}; ldr r3,[ip]; add r3,r3,#1; str r3,[ip]; b next;
      apply:
        ldr r3,[r0,#12]; str r3,[r2];
        ldr ip,={counters}; ldr r3,[ip]; add r3,r3,#1; str r3,[ip];
      next:
        add r0,r0,#16; sub r1,r1,#1; b loop;
      done:
        pop {{ip}}; msr cpsr_f,ip; pop {{r0-r4,ip,lr}};
        ldmib r5,{{r0,r1}}; b {LOADER+4}; .ltorg
    ''',base+0x300)))
    return result

def patches(base):
    return [(at,asm(f'b {base+i*0x40}',at),asm(f'cmp {src},#0',at))
            for i,(at,end,src,dst) in enumerate(CHECKS)]+[
        (0x0215440c,asm(f'b {base+0x200}',0x0215440c),asm('push {r3-r11,lr}',0x0215440c))]


def reload_table(targets_base):
    import party6_battle_ally_targets as targets
    entries=[(26,a,o,n) for a,n,o in targets.patches(targets_base) if a>=0x021d8a40]
    return struct.pack('<I',len(entries))+b''.join(struct.pack('<II',ov,a)+o+n for ov,a,o,n in entries)

def run(emu,native_call,qa):
    def read(a,n):return bytes(emu.memory.read(a,a+n,1,False))
    def write(a,b):emu.memory.write(a,a+len(b),1,b)
    for a,n,o in patches(0x023c0000):assert read(a,len(o))==o,(hex(a),read(a,len(o)).hex())
    base=native_call({'address':'0x02012d98','args':[0x02114e20,SIZE]})
    assert 0x022a4000<=base and base+SIZE<=0x023d6000,hex(base)
    data=bytearray(SIZE)
    for a,b in compiled(base):data[a-base:a-base+len(b)]=b
    # Discover the existing relocated ally module from its entry branch.
    branch=struct.unpack('<I',read(0x0217edd4,4))[0]
    assert branch>>24==0xea
    delta=branch&0xffffff
    if delta&0x800000:delta-=0x1000000
    targets_base=0x0217eddc+delta*4
    table=reload_table(targets_base)
    assert len(table)<=COUNTERS-TABLE
    data[TABLE:TABLE+len(table)]=table
    data[-16:]=GUARD
    assert len(data)==SIZE
    write(base,data)
    for a,n,o in patches(base):write(a,n)
    original=asm('ldmib r5,{r0,r1}',LOADER)
    assert read(LOADER,4)==original
    write(LOADER,asm(f'b {base+0x300}',LOADER))
    report=dict(experimental=True,installed=False,allocation=hex(base),size=SIZE,
                source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (qa/'turns_manifest.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    return report
