# Historical Water’s Edition patch source. See README.md in this directory.
"""Private six-member equipment screen: native text caches and cycling.

Overlay 23 uses four caches indexed by physical character ID. Relocate them,
and translate only cache indices. Actor lookups keep the real identity.
"""
import hashlib,json,struct
from pathlib import Path
from build_mod import ROOT,asm

SIZE=0x1000
NAMES=0xc00
XPOS=0xcc0
STATES=0xce0
REVOCATIONS=0xd60
SIDE=0x023dbf00
GUARD=b'P6-EQUIP-CACHE!!'
ENTRY_BASE=0x0215d000


def build(base):
    code=[];patch=[]
    def hook(at,old,src):
        dest=base+len(code)*0x40
        data=asm(src+f'; b {at+4}; .ltorg',dest)
        assert len(data)<=0x40,(hex(at),len(data))
        code.append((dest,data));patch.append((at,asm(f'b {dest}',at),asm(old,at)))
    def compact(reg):
        # 21E4024 still consumes the earlier HP comparison for name colour.
        return (f'push {{ip}}; mrs ip,cpsr; cmp {reg},#233; moveq {reg},#4; '
                f'cmp {reg},#234; moveq {reg},#5; msr cpsr_f,ip; pop {{ip}}')
    for at,reg,old in [(0x21e4020,'r3','ldr r3,[r8,#0x4fc]'),
                       (0x21e40cc,'r3','ldr r3,[r8,#0x4fc]'),
                       (0x21e4168,'r1','ldr r1,[r8,#0x4fc]')]:
        hook(at,old,old+'; '+compact(reg))
    for at,old,src in [
        (0x21e4028,'add r1,r8,#0x500',f'ldr r1,={base+NAMES}'),
        (0x21e4048,'add r0,r8,r3,lsl #2',f'ldr r0,={base+XPOS-0x580}; add r0,r0,r3,lsl #2'),
        (0x21e40d0,'add r1,r8,#0x590',f'ldr r1,={base+STATES}'),
        (0x21e416c,'add r2,r8,#0x5f0',f'ldr r2,={base+REVOCATIONS}'),
        (0x21e49e0,'add r9,r5,r4,lsl #5',f'ldr r9,={base+NAMES-0x500}; add r9,r9,r4,lsl #5'),
        (0x21e4a04,'mla r9,r4,r6,r5',f'ldr r9,={base+STATES-0x590}; mla r9,r4,r6,r9'),
        (0x21e4a2c,'add r9,r5,r4,lsl #4',f'ldr r9,={base+REVOCATIONS-0x5f0}; add r9,r9,r4,lsl #4'),
        (0x21e4a4c,'add r6,r5,r4,lsl #2',f'ldr r6,={base+XPOS-0x580}; add r6,r6,r4,lsl #2'),
        (0x21e4ab8,'add r7,r5,#0x500',f'ldr r7,={base+NAMES}'),
        (0x21e4abc,'add r6,r5,#0x590',f'ldr r6,={base+STATES}'),
        (0x21e4ac0,'add r11,r5,#0x5f0',f'ldr r11,={base+REVOCATIONS}'),
        (0x21e4acc,'mov r1,r4','cmp r4,#4; movlo r1,r4; addhs r1,r4,#229'),
        (0x21e4b0c,'add r0,r5,r4,lsl #2',f'ldr r0,={base+XPOS-0x580}; add r0,r0,r4,lsl #2'),
    ]:hook(at,old,src)
    for at in (0x21e4a58,0x21e4bfc):
        patch.append((at,asm('cmp r4,#6',at),asm('cmp r4,#4',at)))
    # Native ordered list lies immediately before selected ID at +4FC: never
    # append into it. The canonical permanent list is already bounded to six.
    for at,dst,index,old in [
        (0x21e4c54,'r0','r2','ldr r0,[r0,#0x4ec]'),
        (0x21e4cdc,'r1','r6','ldr r1,[r0,#0x4ec]'),
        (0x21e4cf8,'r0','r6','ldr r0,[r2,#0x4ec]'),
        (0x21e4d20,'r0','r6','ldr r0,[r2,#0x4ec]'),
        (0x21e4d58,'r0','r6','ldr r0,[r0,#0x4ec]'),
        (0x21e4d68,'r1','r6','ldr r1,[r0,#0x4ec]'),
        (0x21e4da0,'r0','r6','ldr r0,[r0,#0x4ec]'),
    ]:hook(at,old,f'ldr {dst},={SIDE}; ldrb {dst},[{dst},{index}]')
    for at,old in [(0x21e4cc0,'ldrmi r0,[r7,#0x4e8]'),(0x21e4cc8,'ldr r0,[r7,#0x4e8]')]:
        hook(at,old,f'ldr r0,={SIDE}; ldrb r0,[r0,#6]')
        if at==0x21e4cc0:
            a,n,o=patch[-1];patch[-1]=(a,asm(f'bmi {code[-1][0]}',a),o)
    hook(0x21e4c68,'cmp r2,#4',f'''push {{ip}}; ldr ip,={SIDE}; ldrb ip,[ip,#6];
        cmp r2,ip; pop {{ip}}''')
    assert max(a+len(b) for a,b in code)<=base+NAMES
    return code,patch


def run(emu,native_call,qa):
    def read(a,n):return bytes(emu.memory.read(a,a+n,1,False))
    def word(a):return struct.unpack('<I',read(a,4))[0]
    def write(a,b):emu.memory.write(a,a+len(b),1,b)
    def call(address,args):return native_call(dict(address=hex(address),args=args,hook='global_state'))
    for a,n,o in build(0x023c0000)[1]:assert read(a,len(o))==o,(hex(a),read(a,len(o)).hex())
    assert read(SIDE+6,2)==b'\x06\x01'
    resources=word(word(0x0200f3a0))
    controller=word(word(resources+0x3708)+0x1c)
    assert word(controller+0x4fc) in (0,1,2,3,233,234)
    # Full equipment view releases the field-map arena. Its root heap has
    # room for this private cache; do not allocate through the destroyed map.
    allocator=0x02114e20
    free=call(0x02012de0,[allocator])
    assert free>=SIZE+0x4000,free
    base=call(0x02012d98,[allocator,SIZE])
    assert 0x022a4000<=base and base+SIZE<=0x023d6000,hex(base)
    payload=bytearray(b'\xa5'*SIZE)
    code,patches=build(base)
    for a,b in code:payload[a-base:a-base+len(b)]=b
    payload[-16:]=GUARD
    assert len(payload)==SIZE
    write(base,payload)
    for a,n,o in patches:write(a,n)
    call(0x021e49a4,[controller])
    report=dict(experimental=True,installed=False,allocation=hex(base),size=SIZE,
                controller=hex(controller),allocator=hex(allocator),free_before=free,
                source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                limitations=['Private current-equipment-screen prototype; not persistent'])
    (qa/'equipment_manifest.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    return report


def arm_native_entry(emu,qa):
    """Install before native font-cache construction, never re-enter it.

    Overlay 5 ends at 0215CE20; its allocation partition ends at 021842A0.
    This test uses 0215D000..0215E000 while overlay 5 is active. It neither
    grows overlay 23 into overlay 31 nor consumes the field/actor arenas.
    Python callback cleanup below is test instrumentation, not a ROM feature.
    """
    def read(a,n):return bytes(emu.memory.read(a,a+n,1,False))
    def word(a):return struct.unpack('<I',read(a,4))[0]
    def write(a,b):emu.memory.write(a,a+len(b),1,b)
    reference=(ROOT/'analysis/overlay_005.bin').read_bytes()[:64]
    state={'installed':False,'restored':False}
    code,patches=build(ENTRY_BASE)
    def entry(a,n):
        if state['installed'] or read(0x021536e0,64)!=reference:return
        for at,new,old in patches:assert read(at,len(old))==old,hex(at)
        controller=emu.memory.register_arm9[0]&0xffffffff
        payload=bytearray(b'\xa5'*SIZE)
        for at,data in code:payload[at-ENTRY_BASE:at-ENTRY_BASE+len(data)]=data
        payload[-16:]=GUARD
        assert len(payload)==SIZE
        write(ENTRY_BASE,payload)
        for at,new,old in patches:write(at,new)
        state['installed']=True
        report=dict(experimental=True,installed=False,allocation=hex(ENTRY_BASE),size=SIZE,
                    controller=hex(controller),entry='native_before_font_cache',
                    overlay5_tail=[hex(0x0215ce20),hex(0x021842a0)],
                    source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                    limitations=['Private Python-assisted entry and cleanup; not yet ROM-integrated'])
        (qa/'equipment_manifest.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    def cleanup(a,n):
        if not state['installed'] or state['restored']:return
        meta=emu.memory.register_arm9[5]&0xffffffff
        overlay=word(meta)
        if overlay not in (0,1,2,3,4,6):return
        for at,new,old in patches:
            if read(at,len(new))==new:write(at,old)
        state['restored']=True
        (qa/'equipment_cleanup.json').write_text(json.dumps(dict(restored=True,next_overlay=overlay)),encoding='utf-8')
    emu.memory.register_exec(0x021e49a4,entry,4)
    emu.memory.register_exec(0x020cd45c,cleanup,4)
    return dict(pending=True,entry_base=hex(ENTRY_BASE),source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
