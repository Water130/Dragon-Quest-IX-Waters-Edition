# Historical Water’s Edition patch source. See README.md in this directory.
"""Compact six-name exploration bar in overlay 3's existing spare tail.

Native font and frame artwork; two sprites and 384 uploaded bytes per actor.
No enlarged heap and no writes to the original four-entry animation caches.
"""
import struct
from build_mod import ROOT,asm
import party6_field_hud as h
from party6_lot2_fixes import SYNC_FIELD_HUD_PALETTES

BASE=0x2180d40
SIZE=0x2700
DISPATCH=BASE+0x1000
DESC=BASE+0x1100
OAM=BASE+0x12e0
CACHE=BASE+0x1340
CURRENT=BASE+0x1400
POSITIONS=BASE+0x1410
DESTINATIONS=BASE+0x1420
INIT=BASE+0x1480
TEMPLATE=BASE+0x1500
PACKED=BASE+0x1d00
GUARD=b'P6-WALK-HUD-END!'
VRAM=h.VRAM  # Aligned with field_hud (0x800, 0xe00, 0x1400, 0x1a00, 0x2000, 0x3100): zero open/close VRAM overlap!


def compiled(original):
    out=[]
    def emit(off,src,limit):
        data=asm(src+'; .ltorg',BASE+off)
        assert len(data)<=limit,(hex(off),len(data),limit)
        out.append((BASE+off,data))
    emit(0,f'''push {{r4-r11,lr}}; sub sp,sp,#4; mov r4,r0; mov r5,#0
      row:
        mov r0,r5; mov r1,r4; bl {BASE+0x200}; cmp r0,#0; beq next
        ldrb r0,[r4,#0x75d]; and r1,r0,#15; cmp r1,#15; beq next
        ldr r6,={h.SIDE}; ldrb r1,[r6,r5]; cmp r1,#4; bhs visible
        mov r2,#1; tst r0,r2,lsl r1; bne next
      visible:
        {h.animation_slot()}
        mov r1,#20; ldr r2,=0x20fdc60; mla r0,r1,r0,r2
        ldr r0,[r0,#16]; bl 0x200c5fc; lsl r8,r0,#12
        ldr r0,={POSITIONS}; ldrb r7,[r0,r5]; lsl r7,r7,#12
        mov r0,#80; ldr r1,={DESC}; mla r10,r0,r5,r1; mov r11,#0
      sprite:
        mov r0,r7; cmp r11,#0; addne r0,r0,#0x20000
        str r0,[r10,#0x14]; str r8,[r10,#0x18]
        add r0,r4,#0x94; mov r1,r10; bl 0x205ac50
        add r10,r10,#40; add r11,r11,#1; cmp r11,#2; blo sprite
      next:
        add r5,r5,#1; cmp r5,#6; blo row
        add sp,sp,#4; pop {{r4-r11,pc}}''',0x200)
    emit(0x200,f'''push {{r4-r10,lr}}; sub sp,sp,#24; mov r4,r0; mov r5,r1
        ldr r1,={h.SIDE}; ldrb r7,[r1,r4]; bl 0x200f398
        mov r1,r7; bl 0x200ff2c; movs r6,r0; beq ready
        ldr r0,[r6,#0x134]; ldm r0,{{r8-r10,ip}}; stm sp,{{r8-r10,ip}}
        str r7,[sp,#16]; ldr r0,[r6,#0x130]; ldr r0,[r0]; str r0,[sp,#20]
        ldr r1,={CACHE}; add r1,r1,r4,lsl#5; mov r2,#0; mov r8,#0
      compare:
        ldr r0,[sp,r2]; ldr r3,[r1,r2]; cmp r0,r3; movne r8,#1
        str r0,[r1,r2]; add r2,r2,#4; cmp r2,#24; blo compare
        cmp r8,#0; beq ready
        ldr r0,={CURRENT}; str r4,[r0]; mov r0,r7; add r1,r5,#0xe8
        bl {BASE+0x400}
      ready: mov r0,r6; add sp,sp,#24; pop {{r4-r10,pc}}''',0x200)

    start,end=0x20200d0,0x2020530
    native=bytearray(original[start-0x2000000:end-0x2000000])
    for off in range(0,0x458,4):
        op=struct.unpack_from('<I',native,off)[0]
        if op&0x0e000000==0x0a000000:
            delta=op&0xffffff
            if delta&0x800000:delta-=0x1000000
            target=start+off+8+delta*4
            if not start<=target<end:
                delta=(target-(BASE+0x400+off+8))//4
                struct.pack_into('<I',native,off,(op&0xff000000)|(delta&0xffffff))
    changes={0x20200e8:f'b {BASE+0x43c}',
        0x2020148:f'ldr r1,[pc,#{BASE+0x880-(BASE+0x478)-8}]',
        0x2020190:f'b {BASE+0x560}', # Skip HP/MP labels; only the name is visible.
        0x2020254:f'b {BASE+0x980}',0x2020280:f'b {BASE+0x900}'}
    for a,src in changes.items():
        off=a-start;native[off:off+4]=asm(src,BASE+0x400+off)
    out.extend(((BASE+0x400,bytes(native)),(BASE+0x880,struct.pack('<I',TEMPLATE))))
    emit(0x900,f'''mov r0,fp; ldr r1,={CURRENT}; ldr r2,[r1,#8]
        bl {BASE+0xc00}; mov r0,fp; bl {BASE+0xa00}; b {BASE+0x850}''',0x80)
    emit(0x980,f'''ldr ip,={CURRENT}; mov r2,#0; cmp r0,#37; movgt r2,#1
        rsble r0,r0,#43; movgt r0,#6; str r2,[ip,#8]; b {BASE+0x588}''',0x80)
    emit(0xa00,f'''push {{r4-r11,lr}}; sub sp,sp,#4; mov r4,r0
        ldr r0,={CURRENT}; ldr r8,[r0]; mov r0,#0x180; ldr r1,={PACKED}; mla r5,r0,r8,r1
        mov r6,#0
      tile:
        cmp r6,#8; movlo r0,r6,lsr#2; andlo r1,r6,#3; blo source
        sub r0,r6,#8; and r1,r0,#1; lsr r0,r0,#1; add r1,r1,#4
      source:
        add r0,r1,r0,lsl#3; add r0,r4,r0,lsl#5; add r1,r5,r6,lsl#5
        ldm r0,{{r2,r3,r7,r9-r11,ip,lr}}; stm r1,{{r2,r3,r7,r9-r11,ip,lr}}
        add r6,r6,#1; cmp r6,#12; blo tile
        mov r0,r5; mov r1,#0x180; bl 0x20c8300
        ldr r0,={DESTINATIONS}; ldr r7,[r0,r8,lsl#2]
        mov r0,r5; mov r1,r7; mov r2,#0x100; bl 0x20c5a90
        add r0,r5,#0x100; add r1,r7,#0x400; mov r2,#0x80; bl 0x20c5a90
        add sp,sp,#4; pop {{r4-r11,pc}}''',0x200)
    emit(0xc00,f'''push {{r4-r8,lr}}; mov r4,r0; cmp r2,#0; beq done
        mov r5,#3
      row: mov r6,#34
      pixel:
        ldr r0,={TEMPLATE}; mov r1,r6; mov r2,r5; bl {BASE+0xd80}
        mov r0,r4; bl {BASE+0xd00}; add r6,r6,#1; cmp r6,#64; blo pixel
        add r5,r5,#1; cmp r5,#12; blo row
        mov r5,#34
      dot: mov r0,r4; mov r1,r5; mov r2,#11; mov r3,#15; bl {BASE+0xd00}
        add r5,r5,#2; cmp r5,#40; blo dot
      done: pop {{r4-r8,pc}}''',0x100)
    emit(0xd00,'''push {r4-r6,lr}; and r4,r2,#0x38; lsl r4,r4,#5
        and r5,r1,#0x38; add r4,r4,r5,lsl#2; and r5,r2,#7; add r4,r4,r5,lsl#2
        and r5,r1,#7; add r4,r4,r5,lsr#1; and r5,r1,#1; lsl r5,r5,#2
        ldrb r6,[r0,r4]; mov ip,#15; bic r6,r6,ip,lsl r5; orr r6,r6,r3,lsl r5
        strb r6,[r0,r4]; pop {r4-r6,pc}''',0x80)
    emit(0xd80,'''push {r4,r5,lr}; and r4,r2,#0x38; lsl r4,r4,#5
        and r5,r1,#0x38; add r4,r4,r5,lsl#2; and r5,r2,#7; add r4,r4,r5,lsl#2
        and r5,r1,#7; add r4,r4,r5,lsr#1; and r5,r1,#1; lsl r5,r5,#2
        ldrb r3,[r0,r4]; lsr r3,r3,r5; and r3,r3,#15; pop {r4,r5,pc}''',0x80)
    emit(0xe00,f'''push {{r4-r8,lr}}; mov r4,r0
        ldr r0,={INIT}; ldr r0,[r0]; cmp r0,#1; bne initialize
        ldr r2,={h.SIDE}; ldrb r5,[r2,#6]; cmp r5,#6; movhi r5,#6
        ldr r6,={PACKED}; ldr r7,={DESTINATIONS}; mov r8,#0
      verify_row:
        cmp r8,r5; bhs draw
        ldr r1,[r7,r8,lsl#2]; add r1,r1,#0x06600000
        mov r0,r6; mov r2,#64
      verify_left:
        ldr r3,[r0],#4; ldr ip,[r1],#4; cmp r3,ip; bne initialize
        subs r2,r2,#1; bne verify_left
        add r1,r1,#0x300; mov r2,#32
      verify_right:
        ldr r3,[r0],#4; ldr ip,[r1],#4; cmp r3,ip; bne initialize
        subs r2,r2,#1; bne verify_right
        mov r6,r0; add r8,r8,#1; b verify_row
      initialize:
        ldr r0,={CACHE}; mvn r1,#0; mov r2,#48
      clear: str r1,[r0],#4; subs r2,r2,#1; bne clear
        ldr r5,={DESC}; ldr r6,={OAM}; mov r7,#0
      descriptor:
        add r0,r4,#0x110; mov r1,r5; mov r2,#10
      copy: ldr r3,[r0],#4; str r3,[r1],#4; subs r2,r2,#1; bne copy
        str r6,[r5,#4]; str r6,[r5,#8]; mov r0,#0x1000; str r0,[r5,#12]; str r0,[r5,#16]
        mov r0,#0; strh r0,[r5,#30]; strb r0,[r5,#38]
        mov r0,#255; strh r0,[r5,#32]; add r0,r7,#21; strb r0,[r5,#34]
        ldrh r0,[r6,#4]; lsr r0,r0,#12; strb r0,[r5,#37]
        add r5,r5,#40; add r6,r6,#8; add r7,r7,#1; cmp r7,#12; blo descriptor
        ldr r0,={INIT}; mov r1,#1; str r1,[r0]
      draw: bl {SYNC_FIELD_HUD_PALETTES}; mov r0,r4; pop {{r4-r8,lr}}; b {BASE}''',0x200)
    # Entered with r0-r2/ip and original CPSR saved by the resident HUD relay.
    emit(0x1000,f'''ldr r0,={BASE+SIZE-16}; ldr r0,[r0]
        ldr r1,={int.from_bytes(GUARD[:4],'little')}; cmp r0,r1; bne original
        push {{lr}}; bl 0x23d6ad8; pop {{lr}}; bne reset
        ldr r2,=0x2027018; cmp lr,r2; beq invalidate
        msr cpsr_f,ip; pop {{r0-r2,ip}}; b {BASE+0xe00}
      invalidate: ldr r0,={INIT}; mov r1,#0; str r1,[r0]
        msr cpsr_f,ip; pop {{r0-r2,ip}}; bx lr
      reset: ldr r0,={INIT}; mov r1,#0; str r1,[r0]
      original:
        ldr r2,=0x2027018; cmp lr,r2; beq native_upload
        msr cpsr_f,ip; pop {{r0-r2,ip}}; push {{r3-r11,lr}}; b 0x2027114
      native_upload: msr cpsr_f,ip; pop {{r0-r2,ip}}; b 0x20200d0''',0x100)
    return out


def payload(rom,arm):
    data=bytearray(SIZE)
    for a,b in compiled(arm):data[a-BASE:a-BASE+len(b)]=b
    native=rom.getFileByName('data/ani/obj_mm.pac')[0x320:0xb20]
    data[TEMPLATE-BASE:TEMPLATE-BASE+2048]=h.template(native)
    data[POSITIONS-BASE:POSITIONS-BASE+6]=bytes(h.XS)
    data[DESTINATIONS-BASE:DESTINATIONS-BASE+24]=struct.pack('<6I',*VRAM)
    data[CACHE-BASE:CACHE-BASE+192]=b'\xff'*192
    for row in range(6):
        pal=(0,3,2,1,9,10)[row]
        for part in range(2):
            tile=VRAM[row]//32+(32 if part==1 else 0)
            struct.pack_into('<4H',data,OAM-BASE+(row*2+part)*8,
                0x4000 if part==0 else 0,0x8000 if part==0 else 0x4000,
                tile+(pal<<12),0x8080)
    data[SIZE-16:SIZE-16+len(GUARD)]=GUARD
    assert len(data)==SIZE and BASE+SIZE<=0x21842a0
    return data
