# Historical Water’s Edition patch source. See README.md in this directory.
"""Private six-member selectors for battle equipment and line-up.

Keep compact record indices separate from physical actor identities. The
native four-byte orders are never extended in place. Not in the ROM builder.
"""
import hashlib,json,struct
from pathlib import Path
from build_mod import ROOT,asm
from party6_battle_ui_storage import RECORDS,STRIDE
from party6_battle_ui_vanilla_roomier_probe import VISIBLE,PHYSICAL

SIZE=0x1000
COMPACT=0xc00
ACTORS=0xc10
COUNT=0xc20
TACTICS=0xc30
GUARD=b'P6-SUBMENUS-END!'

# Native count reads, reviewed individually: equipment list/control,
# line-up list/control and its confirmation bounds.
COUNTS=[
    (0x0217c73c,'r4','ldrb r4,[r0,#0xf7c]'),
    (0x02177974,'r0','ldrb r0,[r0,#0xf7c]'),
    (0x0217c74c,'r4','ldrb r4,[r0,#0xf7c]'),
    (0x02177d20,'r9','ldrb r9,[r0,#0xf7c]'),
    (0x02178500,'r4','ldrb r4,[r6,#0x79]'),
    (0x021786ac,'r7','ldrb r7,[r10,#0x79]'),
    (0x0217c844,'r4','ldrb r4,[r5,#0x79]'),
    (0x0217dd5c,'r0','ldrb r0,[r0,#0xf7c]'),
    (0x0217da68,'r7','ldrb r7,[r0,#0xf7c]'),
]
# at, destination, expression yielding the visible index in IP, table, old
READS=[
    (0x02177864,'r1','mov ip,r6',COMPACT,'ldrsb r1,[r0,#0x6c]'),
    (0x0217c7cc,'r9','sub ip,r0,r5; sub ip,ip,#0x1d00',TACTICS,'ldrsb r9,[r0,#0x74]'),
    (0x0217d4b0,'r9','sub ip,r0,r4; sub ip,ip,#0x1d00',TACTICS,'ldrsb r9,[r0,#0x74]'),
    (0x021786c8,'r2','mov ip,r8',COMPACT,'ldrsb r2,[r0,#0x70]'),
    (0x0217dd6c,'r2','mov ip,r1',COMPACT,'ldrsb r2,[r0,#0x70]'),
    (0x02177d84,'r8','mov ip,r4',ACTORS,'ldrsb r8,[r0,#0x70]'),
    (0x02178390,'r7','sub ip,r0,r10',ACTORS,'ldrsb r7,[r0,#0x70]'),
    (0x0217d6dc,'r7','sub ip,r0,r6',ACTORS,'ldrsb r7,[r0,#0x70]'),
    (0x0217d8c4,'r7','mov ip,r1',ACTORS,'ldrsb r7,[r0,#0x70]'),
    (0x0217da78,'r9','mov ip,r8',ACTORS,'ldrsb r9,[r0,#0x70]'),
    (0x02176994,'r1','sub ip,r1,r6',ACTORS,'ldrsb r1,[r1,#0x70]'),
]

def build(base):
    code=[];patch=[]
    def emit(at,old,src):
        dest=base+len(code)*0x40
        data=asm(src+f'; b {at+4}; .ltorg',dest)
        assert len(data)<=0x40
        code.append((dest,data));patch.append((at,asm(f'b {dest}',at),asm(old,at)))
    for at,dst,old in COUNTS:
        emit(at,old,f'ldr {dst},={base+COUNT}; ldrb {dst},[{dst}]')
    for at,dst,index,table,old in READS:
        assert dst not in ('r3','ip')
        emit(at,old,f'push {{r3,ip}}; {index}; ldr r3,={base+table}; ldrb {dst},[r3,ip]; pop {{r3,ip}}')
    # Selected equipment actor accessor is a conditional leaf instruction;
    # preserve its negative-selection path and LR.
    emit(0x021815dc,'ldrsbge r0,[r0,#0x70]',f'ldr r0,={base+ACTORS}; ldrb r0,[r0,r1]')
    at,n,o=patch[-1]
    patch[-1]=(at,asm(f'bge {code[-1][0]}',at),o)
    for at,reg,old in ((0x02177960,'r8','strb r8,[r0,#0xd74]'),
                       (0x02177990,'r2','strb r2,[r1,#0xd74]')):
        emit(at,old,f'push {{ip}}; ldr ip,={base+TACTICS}; strb {reg},[ip,r5]; pop {{ip}}')
    # Native tactics reject the protagonist through record flag 2. Preserve
    # that rule and the separate "all" sentinel 4, while allowing IDs 233/234.
    for at,reg,end,old in ((0x02177874,'r8',0x0217788c,'cmp r8,#0'),
                           (0x0217c7d8,'r9',0x0217c7f0,'cmp r9,#0'),
                           (0x0217d4b4,'r9',0x0217d4cc,'cmp r9,#0')):
        emit(at,old,f'''cmp {reg},#4; movlo r0,#1; blo accepted;
            cmp {reg},#233; cmpne {reg},#234; moveq r0,#1; movne r0,#0;
          accepted: b {end}''')
    patch.append((0x0217d5a8,asm('cmp r9,#6',0x0217d5a8),asm('cmp r9,#4',0x0217d5a8)))
    assert max(a+len(b) for a,b in code)<=base+COMPACT
    return code,patch

def compiled(base): return build(base)[0]
def patches(base): return build(base)[1]

def run(emu,native_call,qa):
    def read(a,n):return bytes(emu.memory.read(a,a+n,1,False))
    def write(a,b):emu.memory.write(a,a+len(b),1,b)
    def word(a):return struct.unpack('<I',read(a,4))[0]
    for a,n,o in patches(0x023c0000):assert read(a,len(o))==o,(hex(a),read(a,len(o)).hex())
    order=[i for i in VISIBLE if word(RECORDS+i*STRIDE+0x4c)==PHYSICAL[i]]
    assert 1<=len(order)<=6
    base=native_call({'address':'0x02012d98','args':[0x02114e20,SIZE]})
    assert 0x022a4000<=base and base+SIZE<=0x023d6000
    data=bytearray(b'\xa5'*SIZE)
    for a,b in compiled(base):data[a-base:a-base+len(b)]=b
    data[COMPACT:COMPACT+8]=bytes(order)+b'\xff'*(8-len(order))
    data[ACTORS:ACTORS+8]=bytes(PHYSICAL[i] for i in order)+b'\xff'*(8-len(order))
    data[COUNT]=len(order);data[-16:]=GUARD
    data[TACTICS:TACTICS+8]=b'\xff'*8
    assert len(data)==SIZE
    write(base,data)
    for a,n,o in patches(base):write(a,n)
    report=dict(experimental=True,installed=False,allocation=hex(base),size=SIZE,
                compact_order=order,physical_order=[PHYSICAL[i] for i in order],
                source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                limitations=['Private battle selectors; other menus and full battle not certified'])
    (qa/'submenus_manifest.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    return report
