# Historical Water’s Edition patch source. See README.md in this directory.
"""Private field equipment-member selector, separate from four-entry caches.

Only the equipment entry is widened here. Other field selectors are tracked
separately. Hooks are in overlay 2 and expire with that overlay; storage belongs
to the native current-map arena. This is not yet a persistent ROM component.
"""
import hashlib, json, struct
from pathlib import Path
from build_mod import ROOT, asm
from party6_object_probe import canonical

SIZE = 0x1000
ORDER = 0xc00
COUNT = 0xc08
SIDE = 0x023dbf00
GUARD = b'P6-FIELD-SELECT!'


def build(base):
    code = []
    patches = []

    def hook(off, at, old, source, limit=0x100):
        dest = base + off
        data = asm(source + f'; b {at+4}; .ltorg', dest)
        assert len(data) <= limit, (hex(off), len(data))
        code.append((dest, data))
        patches.append((at, asm(f'b {dest}', at), asm(old, at)))

    # Native geometry is set before text generation, so refresh at the entry
    # to the equipment-selection handler, preserving its original prologue.
    hook(0, 0x0216257c, 'push {r3,r4,r5,lr}', f'''
        push {{r0-r12,lr}}
        bl {base+0x800}
        pop {{r0-r12,lr}}
        push {{r3,r4,r5,lr}}
    ''')
    hook(0x100, 0x02161df8, 'ldrsb r5,[r0,#0x73]', f'''
        ldr r5,={base+COUNT}; ldrb r5,[r5]
    ''')
    hook(0x200, 0x0215c3c0, 'ldrb r6,[r4,#0xc73]', f'''
        ldr r6,={base+COUNT}; ldrb r6,[r6]
    ''')
    hook(0x300, 0x0215c3c8, 'add r7,r0,#0x1c00', f'ldr r7,={base+ORDER}')
    hook(0x400, 0x0216265c, 'ldrsb r0,[r0,#0x6e]', f'''
        sub r0,r0,r4; sub r0,r0,#0x1c00
        push {{ip}}; ldr ip,={base+ORDER}; ldrb r0,[ip,r0]; pop {{ip}}
    ''')
    # A byte >127 used to become a negative selection and fail the four-PC
    # classification. Canonicalize only the two designated extra identities.
    hook(0x500, 0x02162668, 'cmp r5,#0', f'''
        {canonical('r5')}
        cmp r5,#233; cmpne r5,#234
        moveq r0,#1; beq 0x02162680
        cmp r5,#0
    ''')
    # Name colour normally indexes a four-entry animated HP cache by actor ID.
    # The extras must use their own actual HP/max HP, then native colour maths.
    hook(0x600, 0x021597d8, 'ldrsh r1,[r4,#4]', '''
        ldrsh r1,[r4,#4]
        cmp r1,#233; cmpne r1,#234
        beq 0x02159830
    ''')
    refresh = asm(f'''
        push {{r4-r8,lr}}
        mov r8,r0
        ldr r4,={SIDE}
        ldrb r0,[r4,#7]; cmp r0,#1
        bne native_order
        ldrb r5,[r4,#6]; cmp r5,#6
        bhi native_order
        b collect
      native_order:
        add r4,r8,#0x1c00
        ldrb r5,[r4,#0x73]
        add r4,r4,#0x6e
        cmp r5,#4; movhi r5,#4
      collect:
        ldr r6,={base+ORDER}
        mov r7,#0
        mov r0,#255
        strb r0,[r6,#6]; strb r0,[r6,#7]
        mov r8,#0
      loop:
        cmp r8,r5; bhs done
        bl 0x0200f398
        ldrb r1,[r4,r8]
        bl 0x0200fe00
        cmp r0,#0; beq next
        ldr r0,[r0,#0x1c4]
        cmp r0,#0; bne next
        ldrb r0,[r4,r8]
        strb r0,[r6,r7]
        add r7,r7,#1
      next:
        add r8,r8,#1; b loop
      done:
        ldr r0,={base+COUNT}; strb r7,[r0]
        pop {{r4-r8,pc}}
        .ltorg
    ''', base+0x800)
    assert len(refresh) <= 0x200
    code.append((base+0x800, refresh))
    return code, patches


def run(emu, native_call, qa):
    def read(a,n): return bytes(emu.memory.read(a,a+n,1,False))
    def word(a): return struct.unpack('<I',read(a,4))[0]
    def write(a,b): emu.memory.write(a,a+len(b),1,b)
    for a,n,o in build(0x023c0000)[1]:
        assert read(a,len(o)) == o, (hex(a),read(a,len(o)).hex())
    resources=word(word(0x0200f3a0))
    allocator=resources+0x11c0
    free=native_call({'address':'0x02032804','args':[allocator]})
    assert free >= SIZE+0x4000, free
    base=native_call({'address':'0x02032554','args':[allocator,SIZE]})
    assert 0x022a4000 <= base and base+SIZE <= 0x023d6000
    payload=bytearray(b'\xa5'*SIZE)
    code,patches=build(base)
    for a,b in code: payload[a-base:a-base+len(b)]=b
    order=read(SIDE,6)
    assert read(SIDE+6,2)==b'\x06\x01'
    payload[ORDER:ORDER+8]=order+b'\xff\xff'
    payload[COUNT]=6
    payload[-16:]=GUARD
    assert len(payload)==SIZE
    write(base,payload)
    for a,n,o in patches: write(a,n)
    report=dict(experimental=True,installed=False,allocation=hex(base),size=SIZE,
                order=list(order),allocator=hex(allocator),free_before=free,
                source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                limitations=['Equipment selector only; destination equipment UI under review',
                             'Private current-map prototype; not persistent'])
    (qa/'field_selectors_manifest.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    return report
