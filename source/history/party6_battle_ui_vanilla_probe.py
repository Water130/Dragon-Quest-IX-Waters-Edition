# Historical Water’s Edition patch source. See README.md in this directory.
"""Private six-member adaptation of the actual vanilla battle renderer.

Keep the native 72px selected card, native command panes, text and action
summaries. Reduce the five inactive cards from 40px to 24px. No footer menu.
Inactive numeric sprites are reduced vertically; active sprites stay original.
Not installed in the ROM builder. Load an unmodified six_ui_bound fixture.
"""
import hashlib,json,struct
from pathlib import Path
from build_mod import ROOT,asm
from party6_battle_ui_storage import RECORDS,STRIDE
from party6_battle_ui_assets import pac_entries
from party6_battle_ui_six_rows_probe import TEMPLATE,TILES,ORDER,PHYSICAL,VISIBLE

SIZE=0x4000
DESCRIPTORS=0x1400
OAM=0x1e00
CELL_COUNT=56
GUARD=b'P6-VANILLA-END!!'


def compiled(base):
    out=[]
    def emit(off,src,limit):
        code=asm(src,base+off)
        assert len(code)<=limit,(hex(off),len(code),limit)
        out.append((base+off,code))
    emit(0,f'''
        mov r0,r10
        bl {base+0x100}
        mov r7,#0
        b 0x02173aac
    ''',0x80)
    emit(0x80,f'''
        ldr r0,={base+ORDER}
        b 0x02173ab4
        .ltorg
    ''',0x80)
    emit(0x100,f'''
        push {{r4-r8,lr}}
        ldr r4,={base+ORDER}
        ldr r6,={RECORDS}
        ldr r7,={STRIDE}
        mov r5,#0
        mov r8,#48
      active_scan:
        ldrb r1,[r4,r5]
        mla r1,r7,r1,r6
        ldrb r2,[r1,#0x24]
        tst r2,#4
        movne r8,#0
        add r5,r5,#1
        cmp r5,#6
        blo active_scan
        mov r5,#0
      row:
        ldrb r1,[r4,r5]
        mla r1,r7,r1,r6
        mov r2,#0
        str r2,[r1,#0x44]
        str r8,[r1,#0x48]
        ldrb r2,[r1,#0x24]
        tst r2,#4
        addne r8,r8,#72
        addeq r8,r8,#24
        add r5,r5,#1
        cmp r5,#6
        blo row
        pop {{r4-r8,pc}}
        .ltorg
    ''',0x100)
    # Native inactive-frame blit, pointing at the compressed original pixels.
    emit(0x200,f'''
        push {{r4,lr}}
        sub sp,sp,#8
        mov r4,r8
        cmp r4,#233
        moveq r4,#4
        cmp r4,#234
        moveq r4,#5
        and r4,r4,#3
        add r4,r4,#2
        str r4,[sp]
        mov r0,r9
        ldr r1,={base+TEMPLATE}
        mov r2,#1
        mov r3,r5,asr #3
        bl 0x0204b948
        add sp,sp,#8
        pop {{r4,pc}}
        .ltorg
    ''',0x80)
    # Upload each character's genuine native job and level bitmaps.
    emit(0x280,'''push {r3-r9,lr}; sub sp,sp,#0x28; mov r4,r1;
        mov r5,r0; b 0x021747ac''',0x80)
    # Physical ID -> independent graphical bank / non-overlapping OAM key.
    for i,(at,dst,physical,kind) in enumerate(SITES):
        result={
            'palette':'and r0,r0,#3; add r0,r0,#2',
            'job':'cmp r0,#4; addlo r0,r0,#32; addhs r0,r0,#36',
            'level':'cmp r0,#4; addlo r0,r0,#36; addhs r0,r0,#39',
            'job_oam':'add r0,r0,#68',
            'level_oam':'add r0,r0,#74',
            'star_oam':'add r0,r0,#52',
            'arrow_oam':'add r0,r0,#58',
        }[kind]
        deref='ldr r0,[r0,#0x4c]' if at==0x02180dc4 else ''
        emit(0x400+i*0x60,f'''
            push {{r0-r12,lr}}
            mrs ip,cpsr
            push {{ip,lr}}
            ldr r0,[sp,#{8+physical*4}]
            {deref}
            and r0,r0,#255
            cmp r0,#233
            moveq r0,#4
            cmp r0,#234
            moveq r0,#5
            cmp r0,#206
            moveq r0,#6
            {result}
            str r0,[sp,#{8+dst*4}]
            pop {{ip,lr}}
            msr cpsr_f,ip
            pop {{r0-r12,lr}}
            b {at+4}
        ''',0x60)
    return out


SITES=[
    (0x02173d38,1,8,'palette'),(0x02174388,1,6,'job_oam'),
    (0x021743cc,0,6,'job_oam'),(0x021747c4,0,4,'job'),
    (0x02174860,0,4,'level'),(0x02180d5c,1,1,'star_oam'),
    (0x02180dc4,1,9,'arrow_oam'),(0x02181200,12,1,'level'),
    (0x0218121c,2,1,'level_oam'),(0x021812c8,12,6,'palette'),
    (0x02181320,2,6,'job'),(0x02181334,0,6,'job_oam'),
]


def patches(base):
    specs=[
        (0x02173aa8,f'b {base}','mov r7,#0'),
        (0x02173ab0,f'b {base+0x80}','add r0,r10,#0x6c'),
        (0x02174b14,f'b {base+0x100}','push {r4-r8,lr}'),
        (0x02174098,f'bl {base+0x200}','bl 0x0204b888'),
        (0x0217414c,'cmp r7,#6','cmp r7,#4'),
        (0x02174160,'cmp r0,#234','cmp r0,#3'),
        (0x02173d94,'mov r1,r8','ldrsb r1,[r0,r7]'),
        (0x02175614,'mov r2,#64','mov r2,#80'),
        # Six HP/MP triples occupy 92..127; bars use 80..91.
        (0x02173b8c,'add r0,r1,#92','add r0,r1,#100'),
        (0x02173b94,'add r0,r1,#110','add r0,r1,#112'),
        (0x02173e7c,'add r0,r1,#92','add r0,r1,#100'),
        (0x02173e84,'add r0,r1,#110','add r0,r1,#112'),
        (0x02173e98,'add r0,r1,#0x730','add r0,r1,#0x118'),
        # Inactive card only: original horizontal columns remain unchanged.
        (0x021705fc,'add r2,r2,#0','add r2,r2,#8'),
        (0x02170610,'add lr,lr,#0','add lr,lr,#8'),
        (0x02170678,'add r2,r2,#7','add r2,r2,#15'),
        (0x02170688,'add r2,r2,#7','add r2,r2,#15'),
        (0x02170698,'add r2,r2,#0','add r2,r2,#8'),
        (0x021706a8,'add r2,r2,#0','add r2,r2,#8'),
        (0x02173e60,'add r1,r5,#0','add r1,r5,#1'),
        (0x02173e6c,'add r1,r5,#10','add r1,r5,#15'),
        (0x021740b8,'add r3,r5,#10','add r3,r5,#22'),
        (0x021740d0,'add r0,r5,#10','add r0,r5,#22'),
        (0x02174108,'add r0,r0,#0','add r0,r0,#2'),
        (0x0217411c,'add r1,r5,#10','add r1,r5,#22'),
        (0x02180f9c,'add r2,r5,#11','add r2,r5,#23'),
        (0x021810dc,'add r3,r5,#7','add r3,r5,#15'),
    ]
    original_offsets=[2,92,92,32,36,68,0,36,72,2,32,92]
    for i,((at,dst,physical,kind),off) in enumerate(zip(SITES,original_offsets)):
        cond='ne' if at==0x021743cc else ''
        old=f'add{cond} r{dst},r{physical},#{off}'
        if at==0x02180dc4:old='ldr r1,[r9,#0x4c]'
        specs.append((at,f'b{cond} {base+0x400+i*0x60}',old))
    out=[(a,asm(n,a),asm(o,a)) for a,n,o in specs]
    # Native renderer reads these shared OAM bases and inactive bar positions.
    out += [(0x02183398,struct.pack('<2I',80,86),struct.pack('<2I',84,88)),
            (0x021833dc,struct.pack('<I',5),struct.pack('<I',13)),
            (0x021833e4,struct.pack('<I',15),struct.pack('<I',27))]
    return out


def compact_frame(texture):
    entries,_=pac_entries((ROOT/'analysis/party6_ui_assets/bg_btl3.pac').read_bytes())
    maps={n:d for n,h,d,p in entries if n.endswith('.bnsc')}
    used={t&1023 for d in maps.values() for t in struct.unpack('<'+'H'*((len(d)-16)//2),d[16:])}
    original=next(d[16:] for n,h,d,p in entries if n=='bg_bt.bncg')
    # Blank padding inside the already-reserved native bank, never tile zero.
    free=[t for t in range(138,320) if t not in used and not any(original[t*32:t*32+32]) and not any(texture[t*32:t*32+32])]
    small=struct.unpack('<150H',maps['bg_bt_small.bnsc'][16:])
    ys=[0,1,2,*range(10,16),17,18,19,23,*range(24,30),31,32,33,38,39]
    assert len(ys)==24
    pixels=[]
    for y in ys:
        row=[]
        for x in range(240):
            entry=small[y//8*30+x//8];xx=x%8;yy=y%8
            if entry&1024:xx=7-xx
            if entry&2048:yy=7-yy
            b=texture[(entry&1023)*32+yy*4+xx//2]
            row.append((b>>(4*(xx%2)))&15)
        pixels.append(row)
    tile_ids={};writes=[];result=[]
    for ty in range(3):
        for tx in range(30):
            tile=bytes(pixels[ty*8+y][tx*8+x]|(pixels[ty*8+y][tx*8+x+1]<<4) for y in range(8) for x in range(0,8,2))
            if tile not in tile_ids:
                assert free,'Native blank padding exhausted'
                index=free.pop(0);tile_ids[tile]=index;writes.append((index,tile))
            result.append(0x2000|tile_ids[tile])
    return struct.pack('<90H',*result),writes
