# Historical Water’s Edition patch source. See README.md in this directory.
"""ROM-ready compact six-character panel in overlay 23's existing partition.

Grow the native controller by 360 bytes. Names remain at +500; relocate only
the arrays they would overlap. Code fits between old BSS end and overlay 31.
No field/battle heap payload, extra ROM copy or borrowed battle-record page.
"""
import hashlib,json,struct
from pathlib import Path
from build_mod import ROOT,asm

BASE=0x021fff40
END=0x02200160
SIZE=0x7b0
GUARD_OFFSET=0x7a0
GUARD=b'P6-PANEL-CACHE!!'
SIDE=0x023dbf00


def build():
    code=[];patch=[];cursor=BASE
    def hook(at,old,src,condition=''):
        nonlocal cursor
        data=asm(src+f'; b {at+4}; .ltorg',cursor)
        code.append((cursor,data))
        patch.append(('overlay23',at,asm(f'b{condition} {cursor}',at),asm(old,at)))
        cursor+=len(data)
    def direct(at,old,new):patch.append(('overlay23',at,asm(new,at),asm(old,at)))
    for at,reg,old in [(0x21e4020,'r3','ldr r3,[r8,#0x4fc]'),
                       (0x21e40cc,'r3','ldr r3,[r8,#0x4fc]'),
                       (0x21e4168,'r1','ldr r1,[r8,#0x4fc]')]:
        hook(at,old,f'''{old}; push {{ip}}; mrs ip,cpsr;
            cmp {reg},#233; moveq {reg},#4; cmp {reg},#234; moveq {reg},#5;
            msr cpsr_f,ip; pop {{ip}}''')
    # Current/max HP comparison flags above remain available to MOVLE4024.
    for at,old,new in [
        (0x21e404c,'ldr r2,[r0,#0x580]','ldr r2,[r0,#0x6a0]'),
        (0x21e40d0,'add r1,r8,#0x590','add r1,r8,#0x6c0'),
        (0x21e416c,'add r2,r8,#0x5f0','add r2,r8,#0x740'),
        (0x21e4a14,'add r6,r6,#0x500','add r6,r6,#0x600'),
        (0x21e4a18,'strh r2,[r6,#0x90]','strh r2,[r6,#0xc0]'),
        (0x21e4a38,'add r6,r6,#0x500','add r6,r6,#0x700'),
        (0x21e4a3c,'strh r2,[r6,#0xf0]','strh r2,[r6,#0x40]'),
        (0x21e4a50,'str r7,[r6,#0x580]','str r7,[r6,#0x6a0]'),
        (0x21e4abc,'add r6,r5,#0x590','add r6,r5,#0x6c0'),
        (0x21e4ac0,'add r11,r5,#0x5f0','add r11,r5,#0x740'),
        (0x21e4b10,'str r1,[r0,#0x580]','str r1,[r0,#0x6a0]'),
        (0x21e4a58,'cmp r4,#4','cmp r4,#6'),
        (0x21e4bfc,'cmp r4,#4','cmp r4,#6'),
    ]:direct(at,old,new)
    hook(0x21e4acc,'mov r1,r4','cmp r4,#4; movlo r1,r4; addhs r1,r4,#229')
    for at,dst,index,old in [
        (0x21e4c54,'r0','r2','ldr r0,[r0,#0x4ec]'),
        (0x21e4cdc,'r1','r6','ldr r1,[r0,#0x4ec]'),
        (0x21e4cf8,'r0','r6','ldr r0,[r2,#0x4ec]'),
        (0x21e4d20,'r0','r6','ldr r0,[r2,#0x4ec]'),
        (0x21e4d58,'r0','r6','ldr r0,[r0,#0x4ec]'),
        (0x21e4d68,'r1','r6','ldr r1,[r0,#0x4ec]'),
        (0x21e4da0,'r0','r6','ldr r0,[r0,#0x4ec]'),
    ]:hook(at,old,f'ldr {dst},={SIDE}; ldrb {dst},[{dst},{index}]')
    for at,old,condition in [(0x21e4cc0,'ldrmi r0,[r7,#0x4e8]','mi'),
                             (0x21e4cc8,'ldr r0,[r7,#0x4e8]','')]:
        hook(at,old,f'ldr r0,={SIDE}; ldrb r0,[r0,#6]',condition)
    hook(0x21e4c68,'cmp r2,#4',f'''push {{ip}}; ldr ip,={SIDE}; ldrb ip,[ip,#6];
        cmp r2,ip; pop {{ip}}''')
    # Mark the exact end of the expanded native allocation for runtime QA.
    guard_words=struct.unpack('<4I',GUARD)
    guard_src='push {r1,ip}; add ip,r0,#0x700; '
    for i,w in enumerate(guard_words):guard_src+=f'ldr r1,={w}; str r1,[ip,#{0xa0+4*i}]; '
    guard_src+='pop {r1,ip}; push {r3,r4,r5,r6,r7,lr}'
    hook(0x21e2dd8,'push {r3,r4,r5,r6,r7,lr}',guard_src)
    patch.append(('overlay17',0x21a184c,struct.pack('<I',SIZE),struct.pack('<I',0x648)))
    assert cursor<=END,(hex(cursor),hex(END))
    return code,patch


def extend_overlay(overlay):
    """Keep old BSS addresses zeroed in data; append helpers after that BSS."""
    assert overlay.ramAddress==0x21d8a40
    assert overlay.ramAddress+len(overlay.data)+overlay.bssSize==BASE
    data=bytearray(overlay.data)+bytes(overlay.bssSize)
    code,_=build()
    for a,b in code:
        assert overlay.ramAddress+len(data)==a
        data.extend(b)
    assert overlay.ramAddress+len(data)<=END
    return data


def arm_native_load(emu,qa):
    """Private loader observer applies exactly the bytes destined for the ROM."""
    def read(a,n):return bytes(emu.memory.read(a,a+n,1,False))
    def word(a):return struct.unpack('<I',read(a,4))[0]
    def write(a,b):emu.memory.write(a,a+len(b),1,b)
    code,patches=build();state={'loads':0,'controllers':[]}
    for module,a,new,old in patches:
        if module=='overlay17':
            assert read(a,len(old))==old
            write(a,new)
    def apply_current():
        for module,at,new,old in patches:
            if module=='overlay23':assert read(at,len(old))==old,(hex(at),read(at,len(old)).hex())
        for at,data in code:write(at,data)
        for module,at,new,old in patches:
            if module=='overlay23':write(at,new)
        state['loads']+=1
    def loaded(a,n):
        meta=emu.memory.register_arm9[5]&0xffffffff
        if word(meta)==23:apply_current()
    def constructed(a,n):
        if state['loads']==0:return
        controller=emu.memory.register_arm9[0]&0xffffffff
        assert read(controller+GUARD_OFFSET,16)==GUARD
        state['controllers'].append(hex(controller))
        report=dict(experimental=True,installed=False,prototype='exact_ROM_patch_bytes',
                    native_allocation_size=SIZE,additional_native_bytes=SIZE-0x648,
                    code_range=[hex(BASE),hex(max(at+len(b) for at,b in code))],
                    next_overlay_partition=hex(END),**state,
                    source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
        (qa/'character_panel_manifest.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    emu.memory.register_exec(0x020cd45c,loaded,4)
    emu.memory.register_exec(0x021e49a4,constructed,4)
    # Field menus may already have the common panel overlay resident; an
    # equipment transition then only replaces overlay 2 with overlay 5.
    reference=(ROOT/'analysis/overlay_023.bin').read_bytes()[:64]
    if read(0x021d8a40,64)==reference:apply_current()
    return dict(pending=True,code_bytes=sum(len(b) for _,b in code),native_extra_bytes=SIZE-0x648)
