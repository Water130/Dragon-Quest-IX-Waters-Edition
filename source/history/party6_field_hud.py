# Historical Water’s Edition patch source. See README.md in this directory.
"""Private ARM9 field HUD: six horizontal native-font cards, 9px job icons.

No installed-ROM modification. Own descriptors, textures and dirty snapshots;
native four-entry animation/cache arrays remain their original size. The two
additional cards follow the last native card's opening/closing animation.
"""
import hashlib, json, struct
from pathlib import Path
from build_mod import ROOT, asm
import party6_vocation_icon_colours as icons

SIZE=0x6000
DESC=0x2000
OAM=0x23c0
CACHE=0x2500
CURRENT=0x2700
POSITIONS=0x2710
DESTINATIONS=0x2720
TEMPLATE=0x2800
PACKED=0x3000
ICONS=0x5400
PALETTES=0x5a80
DIGITS=0x5b00
GUARD=b'P6-FIELD-HUD-END'
SIDE=0x023dbf00
XS=(0,42,85,128,170,213)
VRAM=(0x800,0xe00,0x1400,0x1a00,0x2000,0x3100)


def animation_slot():
    # Native animation slots for sparse physical identities 233/234 are not
    # initialized. Follow the last ordinary actor among the four legacy rows.
    # With the usual six-person order this is precisely the old row-3 policy.
    return '''mov r0,#0; mov r1,#0
      animation_next:
        ldrb r2,[r6,r1]; cmp r2,#4; movlo r0,r1
        add r1,r1,#1; cmp r1,#4; blo animation_next
        cmp r5,#4; ldrblo r2,[r6,r5]; cmplo r2,#4; movlo r0,r5'''


def compiled(base, original):
    result=[]
    def emit(off, source, limit):
        code=asm(source,base+off)
        assert len(code)<=limit,(hex(off),len(code),limit)
        result.append((base+off,code))
    # Native draw replacement. Four private OBJ descriptors per row: 32x64,
    # two 16x32 pieces, and a 16x16 container for the 9x9 icon.
    emit(0,f'''
        push {{r4-r11,lr}}
        sub sp,sp,#4
        mov r4,r0
        ldr r6,={SIDE}
        ldrb r0,[r6,#7]
        cmp r0,#1
        bne end
        ldrb r0,[r6,#6]
        cmp r0,#1
        blo end
        cmp r0,#6
        bhi end
        mov r5,#0
      row:
        mov r0,r5
        mov r1,r4
        bl {base+0x400}
        cmp r0,#0
        beq next
        ldr r1,[r0,#0x130]
        ldr r1,[r1]
        and r1,r1,#7
        str r1,[sp]
        ldr r1,[r0,#0x150]
        ldr r9,[r1,#0x950]
        cmp r9,#12
        movhi r9,#0
        ldrb r0,[r4,#0x75d]
        and r1,r0,#15
        cmp r1,#15
        beq next
        ldrb r1,[r6,r5]
        cmp r1,#4
        bhs visible
        mov r2,#1
        tst r0,r2,lsl r1
        bne next
      visible:
        {animation_slot()}
        mov r1,#20
        ldr r2,=0x020fdc60
        mla r0,r1,r0,r2
        ldr r0,[r0,#16]
        bl 0x0200c5fc
        mov r8,r0,lsl #12
        ldr r0,={base+POSITIONS}
        ldrb r7,[r0,r5]
        mov r7,r7,lsl #12
        mov r0,#160
        ldr r1,={base+DESC}
        mla r10,r0,r5,r1
        mov r11,#0
      sprite:
        mov r0,r7
        mov r1,r8
        cmp r11,#0
        addne r0,r0,#0x20000
        cmp r11,#2
        addeq r1,r1,#0x20000
        cmp r11,#3
        bne draw
        ldr r2,[sp]
        cmp r2,#0
        bne next
        add r0,r7,#0x2000
        add r1,r8,#0x2b000
        ldr r2,[r10,#4]
        mov r3,r9,lsl #2
        add r3,r3,#0x1b8
        cmp r9,#6
        orreq r3,r3,#0xe000
        orrne r3,r3,#0xf000
        strh r3,[r2,#4]
        moveq r3,#14
        movne r3,#15
        strb r3,[r10,#0x25]
      draw:
        str r0,[r10,#0x14]
        str r1,[r10,#0x18]
        add r0,r4,#0x94
        mov r1,r10
        bl 0x0205ac50
        add r10,r10,#40
        add r11,r11,#1
        cmp r11,#4
        blo sprite
      next:
        add r5,r5,#1
        ldrb r0,[r6,#6]
        cmp r5,r0
        blo row
      end:
        add sp,sp,#4
        pop {{r4-r11,pc}}
        .ltorg
    ''',0x400)
    # Compare exact source bytes, not a collision-prone checksum. Rebuild only
    # changed cards; name, job, level/revocation, HP/MP and status are included.
    emit(0x400,f'''
        push {{r4-r10,lr}}
        sub sp,sp,#40
        mov r4,r0
        mov r5,r1
        ldr r1,={SIDE}
        ldrb r7,[r1,r4]
        bl 0x0200f398
        mov r1,r7
        bl 0x0200ff2c
        movs r6,r0
        beq ready
        ldr r1,[r6,#0x150]
        ldr r2,[r1,#0x950]
        str r2,[sp]
        ldr r3,[r6,#0x130]
        ldr r8,[r3,#4]
        ldr r3,[r6,#0x134]
        ldr r9,[r3,#0x30]
        str r8,[sp,#4]
        str r9,[sp,#8]
        ldr r3,[r6,#0x134]
        ldm r3,{{r8,r9,r10,ip}}
        str r8,[sp,#12]
        str r9,[sp,#16]
        str r10,[sp,#20]
        str ip,[sp,#24]
        ldr r3,[r6,#0x130]
        ldr r3,[r3]
        str r3,[sp,#28]
        add r1,r1,r2
        ldrb r3,[r1,#0x186]
        str r3,[sp,#32]
        mov r0,r6
        bl 0x0202054c
        str r0,[sp,#36]
        ldr r1,={base+CACHE}
        add r1,r1,r4,lsl #6
        mov r2,#0
        mov r8,#0
      compare:
        ldr r0,[sp,r2]
        ldr r3,[r1,r2]
        cmp r0,r3
        movne r8,#1
        str r0,[r1,r2]
        add r2,r2,#4
        cmp r2,#40
        blo compare
        cmp r8,#0
        beq ready
        ldr r0,={base+CURRENT}
        str r4,[r0]
        mov r1,#0
        str r1,[r0,#12]
        mov r0,r7
        add r1,r5,#0xe8
        bl {base+0x800}
      ready:
        mov r0,r6
        add sp,sp,#40
        pop {{r4-r10,pc}}
        .ltorg
    ''',0x400)
    # Relocate the native bitmap builder, preserving its language/font/status
    # handling. Internal branches/literals retain their relative positions.
    start=0x020200d0; end=0x02020530
    code=bytearray(original[start-0x02000000:end-0x02000000])
    for off in range(0,0x458,4):
        op=struct.unpack_from('<I',code,off)[0]
        if op&0x0e000000==0x0a000000:
            delta=op&0xffffff
            if delta&0x800000:delta-=0x1000000
            target=start+off+8+delta*4
            if not start<=target<end:
                delta=(target-(base+0x800+off+8))//4
                struct.pack_into('<I',code,off,(op&0xff000000)|(delta&0xffffff))
    changes={
        0x020200e8:f'b {base+0x800+0x3c}',
        0x02020148:f'ldr r1,[pc,#{base+0xc80-(base+0x800+0x78)-8}]',
        0x020201b0:'mov r0,r0',0x02020200:'mov r0,r0',
        0x020201d4:'mov r1,#3',0x02020224:'mov r1,#3',
        0x02020254:f'b {base+0x1b00}',
        0x02020320:f'b {base+0x800+0x2e4}',
        0x020203cc:'mov r1,#12',0x020203f4:'add r1,r1,#6',
        0x02020420:f'b {base+0x800+0x398}',
        0x020204d8:f'b {base+0x1b80}',
        0x02020500:'mov r0,r11',0x02020504:'mov r1,r10',
        0x02020508:f'bl {base+0xe00}',
        0x0202050c:f'b {base+0x800+0x450}',
    }
    for address,source in changes.items():
        off=address-start;code[off:off+4]=asm(source,base+0x800+off)
    result.extend([(base+0x800,bytes(code)),(base+0xc80,struct.pack('<I',base+TEMPLATE))])
    emit(0xe00,f'''
        push {{r4-r8,lr}}
        mov r4,r0
        mov r5,r1
        bl 0x0200f398
        mov r1,r5
        bl 0x0200ff2c
        ldr r5,[r0,#0x130]
        ldr r6,[r0,#0x134]
        mov r0,r4
        ldrh r1,[r5,#4]
        mov r2,#16
        bl {base+0x1100}
        mov r0,r4
        ldrh r1,[r5,#6]
        mov r2,#28
        bl {base+0x1100}
        mov r0,r4
        ldrh r1,[r5,#4]
        ldrh r2,[r6,#0x30]
        mov r3,#25
        bl {base+0x1300}
        mov r0,r4
        ldrh r1,[r5,#6]
        ldrh r2,[r6,#0x32]
        mov r3,#37
        bl {base+0x1300}
        ldr r6,={base+CURRENT}
        mov r0,r4
        mov r1,#3
        ldr r2,[r6,#8]
        mov r3,#15
        bl {base+0x1800}
        mov r0,r4
        mov r1,#43
        ldr r2,[r6,#12]
        ldr r3,[r6,#4]
        bl {base+0x1800}
        mov r0,r4
        bl {base+0x1500}
        pop {{r4-r8,pc}}
        .ltorg
    ''',0x200)
    # 64x64 tiled 4bpp pixel setter: r0=image,r1=x,r2=y,r3=index.
    emit(0x1000,'''
        push {r4-r6,lr}
        and r4,r2,#0x38
        mov r4,r4,lsl #5
        and r5,r1,#0x38
        add r4,r4,r5,lsl #2
        and r5,r2,#7
        add r4,r4,r5,lsl #2
        and r5,r1,#7
        add r4,r4,r5,lsr #1
        and r5,r1,#1
        mov r5,r5,lsl #2
        ldrb r6,[r0,r4]
        mov ip,#15
        bic r6,r6,ip,lsl r5
        orr r6,r6,r3,lsl r5
        strb r6,[r0,r4]
        pop {r4-r6,pc}
    ''',0x100)
    emit(0x1080,'''
        push {r4,r5,lr}
        and r4,r2,#0x38
        mov r4,r4,lsl #5
        and r5,r1,#0x38
        add r4,r4,r5,lsl #2
        and r5,r2,#7
        add r4,r4,r5,lsl #2
        and r5,r1,#7
        add r4,r4,r5,lsr #1
        and r5,r1,#1
        mov r5,r5,lsl #2
        ldrb r3,[r0,r4]
        mov r3,r3,lsr r5
        and r3,r3,#15
        pop {r4,r5,pc}
    ''',0x80)
    # Native digit cells are copied, not scaled. Six-pixel pitch fits four
    # digits while keeping the original four-pixel bodies and six-pixel height.
    emit(0x1100,f'''
        push {{r4-r11,lr}}
        sub sp,sp,#4
        mov r4,r0
        mov r5,r1
        mov r6,r2
        mov r7,#33
      digit:
        mov r8,#0
        mov r1,r5
      div10:
        cmp r1,#10
        subhs r1,r1,#10
        addhs r8,r8,#1
        bhs div10
        ldr r9,={base+DIGITS}
        add r9,r9,r1,lsl #5
        mov r10,#0
      dy:
        mov r11,#0
      dx:
        add r0,r9,r10,lsl #2
        mov r1,r11,lsr #1
        ldrb r3,[r0,r1]
        and r0,r11,#1
        mov r0,r0,lsl #2
        mov r3,r3,lsr r0
        and r3,r3,#15
        cmp r3,#0
        beq transparent
        mov r0,r4
        add r1,r7,r11
        add r2,r6,r10
        bl {base+0x1000}
      transparent:
        add r11,r11,#1
        cmp r11,#8
        blo dx
        add r10,r10,#1
        cmp r10,#8
        blo dy
        mov r5,r8
        sub r7,r7,#6
        cmp r5,#0
        beq number_done
        cmp r7,#15
        bhs digit
      number_done:
        add sp,sp,#4
        pop {{r4-r11,pc}}
        .ltorg
    ''',0x200)
    emit(0x1300,f'''
        push {{r4-r8,lr}}
        mov r4,r0
        mov r5,r3
        cmp r1,r2
        movhi r1,r2
        mov r3,#37
        mul r1,r3,r1
        mov r6,#0
        cmp r2,#0
        beq filled
      ratio:
        cmp r1,r2
        subhs r1,r1,r2
        addhs r6,r6,#1
        bhs ratio
      filled:
        mov r7,#0
      pixel:
        mov r3,#1
        cmp r7,r6
        bhs shade
        cmp r5,#25
        moveq r3,#5
        movne r3,#4
      shade:
        mov r0,r4
        add r1,r7,#3
        mov r2,r5
        bl {base+0x1000}
        add r7,r7,#1
        cmp r7,#37
        blo pixel
        pop {{r4-r8,pc}}
    ''',0x200)
    # Native sprite shapes cannot represent 48x64. Pack 32x64 + 16x32 +
    # 16x32 into three consecutive blocks, leaving shared glyph VRAM intact.
    emit(0x1500,f'''
        push {{r4-r11,lr}}
        sub sp,sp,#4
        mov r4,r0
        ldr r0,={base+CURRENT}
        ldr r8,[r0]
        mov r0,#0x600
        ldr r1,={base+PACKED}
        mla r5,r0,r8,r1
        mov r6,#0
      tile:
        cmp r6,#32
        movlo r0,r6,lsr #2
        andlo r1,r6,#3
        blo source
        sub r0,r6,#32
        and r1,r0,#1
        mov r0,r0,lsr #1
        add r1,r1,#4
      source:
        add r0,r1,r0,lsl #3
        add r0,r4,r0,lsl #5
        add r1,r5,r6,lsl #5
        ldm r0,{{r2,r3,r7,r9,r10,r11,ip,lr}}
        stm r1,{{r2,r3,r7,r9,r10,r11,ip,lr}}
        add r6,r6,#1
        cmp r6,#48
        blo tile
        bl 0x020c9830
        mov r0,r5
        mov r1,#0x600
        bl 0x020c8300
        ldr r1,={base+DESTINATIONS}
        ldr r1,[r1,r8,lsl #2]
        mov r0,r5
        mov r2,#0x600
        bl 0x020c5a90
        add sp,sp,#4
        pop {{r4-r11,pc}}
        .ltorg
    ''',0x200)
    # Native name glyphs remain at their original size. Exceptionally wide
    # names get a three-dot suffix inside the border, never a clipped frame.
    emit(0x1800,f'''
        push {{r4-r8,lr}}
        mov r4,r0
        cmp r2,#0
        beq name_done
        mov r5,r1
        add r7,r1,#9
        mov r8,r3
      name_y:
        mov r6,#34
      name_x:
        ldr r0,={base+TEMPLATE}
        mov r1,r6
        mov r2,r5
        bl {base+0x1080}
        mov r0,r4
        bl {base+0x1000}
        add r6,r6,#1
        cmp r6,#48
        blo name_x
        add r5,r5,#1
        cmp r5,r7
        blo name_y
        mov r5,#34
      dot:
        mov r0,r4
        mov r1,r5
        sub r2,r7,#1
        mov r3,r8
        bl {base+0x1000}
        add r5,r5,#2
        cmp r5,#40
        blo dot
      name_done:
        pop {{r4-r8,pc}}
        .ltorg
    ''',0x200)
    emit(0x1b00,f'''
        ldr ip,={base+CURRENT}
        mov r2,#0
        cmp r0,#37
        movgt r2,#1
        rsble r0,r0,#43
        movgt r0,#6
        str r2,[ip,#8]
        b {base+0x800+0x188}
        .ltorg
    ''',0x100)
    emit(0x1b80,f'''
        ldr ip,={base+CURRENT}
        mov r2,#0
        cmp r0,#37
        movgt r2,#1
        rsble r0,r0,#43
        movgt r0,#6
        str r2,[ip,#12]
        str r5,[ip,#4]
        b {base+0x800+0x40c}
        .ltorg
    ''',0x80)
    # Parent frame heaps can reset before the map destructor runs. Intercept
    # the native heap reset and unhook while our code is still allocated.
    # Unrelated heaps take the unchanged path, with all flags/registers kept.
    restore=f'''push {{r0-r3,ip,lr}}; mrs ip,cpsr; push {{ip,lr}};
        ldr r2,={base}; cmp r0,r2; bhi untouched;
        ldr r3,[r0,#0x1c]; cmp r3,r2; bls untouched;
    '''
    for a,n,o in patches(base):
        restore+=f'ldr r0,={a}; ldr r1,={struct.unpack("<I",o)[0]}; str r1,[r0];\n'
    restore+='''untouched: pop {ip,lr}; msr cpsr_f,ip; pop {r0-r3,ip,lr};
        push {r3,r4,r5,lr}; b 0x020afa00; .ltorg'''
    emit(0x1c00,restore,0x200)
    return result


def patches(base):
    return [(0x02027110,asm(f'b {base}',0x02027110),bytes.fromhex('f84f2de9')),
            (0x02027014,asm('mov r0,r0',0x02027014),asm('bl 0x020200d0',0x02027014)),
            (0x020af9fc,asm(f'b {base+0x1c00}',0x020af9fc),asm('push {r3,r4,r5,lr}',0x020af9fc))]


def pixel(data,x,y,width=64):
    off=(y//8*(width//8)+x//8)*32+y%8*4+x%8//2
    return data[off]>>(4*(x%2))&15


def set_pixel(data,x,y,value,width=64):
    off=(y//8*(width//8)+x//8)*32+y%8*4+x%8//2
    shift=4*(x%2)
    data[off]=(data[off]&~(15<<shift))|(value<<shift)


def template(native):
    out=bytearray(2048)
    for y in range(56):
        for x in range(43):
            sx=x if x<4 else x+21 if x>=39 else 30
            value=pixel(native,sx,y)
            if 3<=x<40 and 13<=y<40:value=1
            if 2<=x<=40 and y in (24,26,36,38):value=12
            if x in (2,40) and y in (25,37):value=12
            set_pixel(out,x,y,value)
    return bytes(out)


def small_icons():
    _,data,_,_=icons.resources()
    out=bytearray(13*128)
    for job in range(13):
        src=data[job*128:(job+1)*128]
        for y in range(9):
            for x in range(9):
                # Centre-sampled 12->9 reduction; no generated replacement art.
                v=icons.pixel(src,(2*x+1)*12//18,(2*y+1)*12//18)
                at=job*128+icons.offset(x,y)
                out[at]|=v<<(4*(x%2))
    return bytes(out)


def run(emu,native_call,qa):
    def read(a,n):return bytes(emu.memory.read(a,a+n,1,False))
    def word(a):return struct.unpack('<I',read(a,4))[0]
    def write(a,b):emu.memory.write(a,a+len(b),1,b)
    def video(a,b):
        emu.memory.write(a,a+len(b),2,list(struct.unpack('<'+'H'*(len(b)//2),b)))
        assert read(a,len(b))==b
    for a,n,o in patches(0x023c0000):assert read(a,len(o))==o,hex(a)
    assert read(SIDE+6,2)==b'\x06\x01'
    assert read(0x04000249,1)==b'\x82','Expected sub-OBJ bank I, 16 KiB'
    resources=word(word(0x0200f3a0));hud=word(resources+0x36d0)
    language=native_call({'address':'0x0200fb10','args':[word(0x0200f3a0)]})
    assert language in (1,2)
    assert 0x02200000<hud<0x02400000
    oam=read(0x07000400,1024)
    for slot in range(128):
        a0,a1,a2=struct.unpack_from('<3H',oam,slot*8)
        if (a0&255)!=192 and (a0&0x300)!=0x200:
            assert a2>>12 not in (9,10,14,15),(slot,'palette already used')
            assert a2&1023<0x188,(slot,'VRAM already used')
    original=read(0x02000000,0x400000)
    native=read(0x06600000,2048)
    glyphs=read(0x06600000+340*32,320)
    # Field mode assigns the remaining root heap to the current map. Use the
    # map's native expandable arena, after checking its actual free budget.
    # This prototype must be removed before the current map is destroyed.
    allocator=resources+0x11c0
    free=native_call({'address':'0x02032804','args':[allocator]})
    assert free>=SIZE+0x4000,('Insufficient current-map memory',free)
    base=native_call({'address':'0x02032554','args':[allocator,SIZE]})
    assert 0x022a4000<=base and base+SIZE<=0x023d6000,hex(base)
    payload=bytearray(SIZE)
    for a,b in compiled(base,original):payload[a-base:a-base+len(b)]=b
    payload[CACHE:CACHE+6*64]=b'\xff'*(6*64)
    payload[POSITIONS:POSITIONS+6]=bytes(XS)
    payload[DESTINATIONS:DESTINATIONS+24]=struct.pack('<6I',*VRAM)
    payload[TEMPLATE:TEMPLATE+2048]=template(native)
    payload[ICONS:ICONS+1664]=small_icons()
    payload[PALETTES:PALETTES+64]=icons.palettes()
    payload[DIGITS:DIGITS+320]=glyphs
    source_desc=read(hud+0xe8+40,40)
    for row in range(6):
        pal=(0,3,2,1,9,10)[row]
        tiles=(VRAM[row]//32,VRAM[row]//32+32,VRAM[row]//32+40,0x1b8)
        for part in range(4):
            index=row*4+part;d=bytearray(source_desc)
            ptr=base+OAM+index*8
            struct.pack_into('<II',d,4,ptr,ptr)
            struct.pack_into('<II',d,0xc,0x1000,0x1000)
            struct.pack_into('<HH',d,0x1e,0,0xff)
            d[0x22]=20+row*4+(part+1 if part<3 else 0)
            d[0x25]=pal if part<3 else 15;d[0x26]=0
            payload[DESC+index*40:DESC+(index+1)*40]=d
            a0=0 if part==3 else 0x8000
            a1=(0xc000,0x8000,0x8000,0x4000)[part]
            a2=tiles[part]|((pal if part<3 else 15)<<12)
            payload[OAM+index*8:OAM+(index+1)*8]=struct.pack('<4H',a0,a1,a2,0x8080)
    payload[-16:]=GUARD
    assert len(payload)==SIZE
    write(base,payload)
    p=bytearray(read(0x05000600,32))
    for bank,col in ((9,(232,96,48)),(10,(80,184,80))):
        struct.pack_into('<H',p,4,col[0]//8|(col[1]//8)<<5|(col[2]//8)<<10)
        video(0x05000600+bank*32,p)
    video(0x05000600+14*32,icons.palettes())
    video(0x06603700,small_icons())
    # Stop native four-card uploads before filling the reused texture space.
    for a,n,o in patches(base):write(a,n)
    for row in range(6):
        native_call({'address':hex(base+0x400),'args':[row,hud]})
    report=dict(experimental=True,installed=False,allocation=hex(base),size=SIZE,
                hud=hex(hud),language=language,allocator=hex(allocator),map_arena_free_before=free,
                cards=6,card_pixels=[43,56],icon_pixels=[9,9],
                x=list(XS),vram_offsets=list(VRAM),native_numeric_glyphs=True,
                source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                limitations=['Private runtime prototype; not installed',
                             'Other field selectors remain to be adapted',
                             'Additional cards follow fourth native slide animation',
                             'Prototype unhooks itself when the current map is destroyed'])
    (qa/f'field_hud_manifest_{language}.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    return report
