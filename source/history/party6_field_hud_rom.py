# Historical Water’s Edition patch source. See README.md in this directory.
"""Persistent six-card HUD in overlay 2, with a compact resident dispatcher.

The dispatcher fits a verified spare 256-byte tail of the reserved battle
page (after seven positions and action records), adding no heap reservation.
The 24 KiB renderer/cache lives
in spare space in overlay 2's native partition; it is reinitialized on load.
All six-card artwork and numeric glyphs come from the original ROM resources.
"""
import struct
from build_mod import ROOT,asm
import party6_field_hud as h
from party6_lot2_fixes import SYNC_FIELD_HUD_PALETTES

RESIDENT=0x023d9f00
RESIDENT_SIZE=0x100
ACTIVE=RESIDENT+0xfc
BASE=0x0216e3c0
INIT=BASE+0x1ff0
INVALIDATE=BASE+0x1fc0
EXTRAS_PRESENT=0x23d6ad8  # 40-byte tail after the two battle resource paths


def resident(walk_dispatch=None,world_dispatch=None,world_loader=None):
    code=[]
    def emit(off,src,limit):
        b=asm(src+'; .ltorg',RESIDENT+off)
        assert len(b)<=limit,(hex(off),len(b),limit)
        code.append((RESIDENT+off,b))
    # Called after decompression, before native code-cache invalidation. Only
    # loads into the first overlay partition change its current identity.
    emit(0,f'b {world_loader}' if world_loader is not None else f'''
        push {{ip}}; mrs ip,cpsr
        ldr r0,[r5]; cmp r0,#6; bhi loader_done
        ldr r1,={ACTIVE}; str r0,[r1]
      loader_done:
        msr cpsr_f,ip; pop {{ip}}
        ldmib r5,{{r0,r1}}; b 0x020cd460
    ''',0x40)
    # Both patched entries share this adapter. The upload is a BL with the
    # exact native return 02027018; draw is a tail branch preserving its LR.
    emit(0x40,f'''
        push {{r0-r2,ip}}; mrs ip,cpsr
        ldr r0,={ACTIVE}; ldr r0,[r0]
        {f'cmp r0,#3; beq {walk_dispatch}' if walk_dispatch is not None else ''}
        {f'cmp r0,#0; beq {world_dispatch}' if world_dispatch is not None else ''}
        cmp r0,#2
        bne original
        ldr r0,={BASE+h.SIZE-16}; ldr r0,[r0]
        ldr r1,={int.from_bytes(h.GUARD[:4],'little')}; cmp r0,r1
        bne original
        push {{lr}}; bl {EXTRAS_PRESENT}; pop {{lr}}
        bne reset
        ldr r2,=0x02027018; cmp lr,r2; beq {INVALIDATE}
        msr cpsr_f,ip; pop {{r0-r2,ip}}; b {BASE+0x1c00}
      reset:
        ldr r1,={INIT}; mov r0,#0; str r0,[r1]
      original:
        ldr r2,=0x02027018; cmp lr,r2; beq native_upload
        msr cpsr_f,ip; pop {{r0-r2,ip}}
        push {{r3-r11,lr}}; b 0x02027114
      native_upload:
        msr cpsr_f,ip; pop {{r0-r2,ip}}; b 0x020200d0
    ''',0xbc)
    # Z means an extended actor is present; only these parties need the
    # compact HUD. Ordinary one-to-four parties retain the native renderer.
    helper=asm('''ldr r0,=0x23dfa60; ldr r1,[r0]; ldr r0,[r0,#4];
        orrs r0,r0,r1; movne r0,#1; cmp r0,#1; bx lr; .ltorg''',EXTRAS_PRESENT)
    assert len(helper)<=40
    code.append((EXTRAS_PRESENT,helper))
    return code


def patches():
    return [(0x020cd45c,asm(f'b {RESIDENT}',0x020cd45c),asm('ldmib r5,{r0,r1}',0x020cd45c)),
            (0x02027110,asm(f'b {RESIDENT+0x40}',0x02027110),asm('push {r3-r11,lr}',0x02027110)),
            (0x02027014,asm(f'bl {RESIDENT+0x40}',0x02027014),asm('bl 0x020200d0',0x02027014))]


def initializer():
    src=f'''
        push {{r4-r11,lr}}; sub sp,sp,#4; mov r4,r0
        ldr r0,={INIT}; ldr r0,[r0]; cmp r0,#1; bne initialize
        ldr r0,=0x06603700; ldr r0,[r0]; ldr r1,={BASE+h.ICONS}; ldr r1,[r1]
        cmp r0,r1; bne initialize
        ldr r0,=0x050007c0; ldr r0,[r0]; ldr r1,={BASE+h.PALETTES}; ldr r1,[r1]
        cmp r0,r1; beq draw
      initialize:
        ldr r0,={BASE+h.CACHE}; mvn r1,#0; mov r2,#96
      clear_cache:
        str r1,[r0],#4; subs r2,r2,#1; bne clear_cache
        ldr r5,={BASE+h.DESC}; ldr r6,={BASE+h.OAM}; mov r7,#0
      descriptor:
        add r0,r4,#0x110; mov r1,r5; mov r2,#10
      copy_descriptor:
        ldr r3,[r0],#4; str r3,[r1],#4; subs r2,r2,#1; bne copy_descriptor
        str r6,[r5,#4]; str r6,[r5,#8]
        mov r0,#0x1000; str r0,[r5,#0xc]; str r0,[r5,#0x10]
        mov r0,#0; strh r0,[r5,#0x1e]; strb r0,[r5,#0x26]
        mov r0,#255; strh r0,[r5,#0x20]
        and r1,r7,#3; cmp r1,#3; addeq r0,r7,#17; addne r0,r7,#21
        strb r0,[r5,#0x22]
        ldrh r0,[r6,#4]; mov r0,r0,lsr #12; strb r0,[r5,#0x25]
        add r5,r5,#40; add r6,r6,#8; add r7,r7,#1; cmp r7,#24; blo descriptor
        ldr r0,={BASE+h.PALETTES}; ldr r1,=0x050007c0; mov r2,#32
      icon_palette:
        ldrh r3,[r0],#2; strh r3,[r1],#2; subs r2,r2,#1; bne icon_palette
        ldr r0,={BASE+h.ICONS}; mov r1,#0x680; bl 0x020c8300
        ldr r0,={BASE+h.ICONS}; mov r1,#0x3700; mov r2,#0x680; bl 0x020c5a90
        ldr r0,={INIT}; mov r1,#1; str r1,[r0]
      draw:
        bl {SYNC_FIELD_HUD_PALETTES}
        mov r0,r4; add sp,sp,#4; pop {{r4-r11,lr}}; b {BASE}
        .ltorg
    '''
    b=asm(src,BASE+0x1c00)
    assert len(b)<=0x3f0,len(b)
    return b


def payload(rom,arm):
    p=bytearray(h.SIZE)
    for a,b in h.compiled(BASE,arm):
        if a==BASE+0x1c00:continue # Heap self-unhook belongs only to old prototype.
        p[a-BASE:a-BASE+len(b)]=b
    b=initializer();p[0x1c00:0x1c00+len(b)]=b
    assert BASE+0x1c00+len(b)<=INVALIDATE
    # Native dirty-upload requests also occur when another menu has reused
    # OBJ VRAM. Character data may be unchanged, so invalidate the private
    # snapshots explicitly before the next six-card draw.
    b=asm(f'''ldr r0,={INIT}; mov r1,#0; str r1,[r0]
        msr cpsr_f,ip; pop {{r0-r2,ip}}; bx lr; .ltorg''',INVALIDATE)
    assert INVALIDATE+len(b)<=INIT
    p[INVALIDATE-BASE:INVALIDATE-BASE+len(b)]=b
    p[h.CACHE:h.CACHE+384]=b'\xff'*384
    p[h.POSITIONS:h.POSITIONS+6]=bytes(h.XS)
    p[h.DESTINATIONS:h.DESTINATIONS+24]=struct.pack('<6I',*h.VRAM)
    asset=rom.getFileByName('data/ani/obj_mm.pac')
    native=asset[0x320:0xb20];digits=asset[0x2da0:0x2ee0]
    assert len(native)==2048 and len(digits)==320
    # All four native map atlases contain byte-identical frame/digit resources.
    for name,off in (('obj_mm_tmap.pac',0x2d0),('obj_mm_tmap_f.pac',0x2f0),('obj_mm_w.pac',0x290)):
        other=rom.getFileByName('data/ani/'+name)
        assert other[off:off+2048]==native and other[off+0x2a80:off+0x2bc0]==digits
    p[h.TEMPLATE:h.TEMPLATE+2048]=h.template(native)
    p[h.DIGITS:h.DIGITS+320]=digits
    p[h.ICONS:h.ICONS+1664]=h.small_icons()
    p[h.PALETTES:h.PALETTES+64]=h.icons.palettes()
    for row in range(6):
        pal=(0,3,2,1,9,10)[row]
        tiles=(h.VRAM[row]//32,h.VRAM[row]//32+32,h.VRAM[row]//32+40,0x1b8)
        for part in range(4):
            a0=0 if part==3 else 0x8000
            a1=(0xc000,0x8000,0x8000,0x4000)[part]
            a2=tiles[part]|((pal if part<3 else 15)<<12)
            struct.pack_into('<4H',p,h.OAM+(row*4+part)*8,a0,a1,a2,0x8080)
    p[-16:]=h.GUARD
    assert len(p)==h.SIZE and BASE+h.SIZE<=0x21842a0
    return p
