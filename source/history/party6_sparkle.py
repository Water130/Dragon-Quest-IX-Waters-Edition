# Historical Water’s Edition patch source. See README.md in this directory.
"""v62. Highlight the result of the field's own treasure draw. No extra RNG."""
import struct
from build_mod import asm
import ndspy.narc
from party6_quest_markers import build_spr_bytes
BASE=0x2780000
ENTRY=BASE+0x8800
RETURN=BASE+0x9c4
HOOK=BASE+0x990
FRAMES=[
    ['........','........','........','...b....','..bWb...','...b....','........','........'],
    ['........','....b...','....c...','...bWb..','.bcWWWcb','...bWb..','....c...','....b...'],
    ['................','................','........b.......','........b...b...',
     '........c..bWb..','........W...b...','.......cWc......','......cWWWc.....',
     '..bbcWWWWWWcbb..','......cWWWc.....','.......cWc......','....b...W.......',
     '...bWb..c.......','....b...b.......','........b.......','................'],
    ['........','......c.','...c....','..cWc...','...c....','........','.b......','........']]
def icon(buf):
    arc=ndspy.narc.NARC(buf)
    old=arc.getFileByName('quest_mk.spr')
    assert old==build_spr_bytes(arc.getFileByName('fuki_com_q.spr'),True)
    # The existing five graphics, palette and first animation stay identical.
    # Single-cell frames fit the existing gap before the next NitroFS file.
    frames=bytearray()
    for grid in FRAMES:
        size=len(grid)
        assert size in (8,16) and all(len(r)==size for r in grid)
        pos=(24-size)//2
        frames+=struct.pack('<HHI4H',24,24,1,pos,pos,size//8-1,size//8-1)
        lut={'.':0,'b':5,'c':6,'W':2}
        for row in grid:
            frames+=bytes(lut[row[i]]|lut[row[i+1]]<<4 for i in range(0,size,2))
    n=5+len(FRAMES)
    seq=struct.pack('<'+str(3*n+1)+'I',n,*range(1,n),0,*([30]*n),*range(n))
    k=4+5*328
    art=struct.pack('<H',n)+old[2:k]+frames+old[k:-64]+seq
    arc.setFileByName('quest_mk.spr',art)
    new=arc.save()
    assert 0<len(new)-len(buf)<=384
    test=ndspy.narc.NARC(new)
    assert test.getFileByName('quest_mk.spr')==art and test.files==arc.files
    return new

def markers(old):
    assert len(old)==0x10000 and old[-4:]==b'P6MQ'
    assert old[0x990:0x994]==asm(f'beq {RETURN}',HOOK)
    # Run after the last shelf and only if the existing HUD visibility gates passed.
    # r6 = active field camera, r8 = loaded quest sprite. Use the native 3D draw
    # tail, but keep the projection origin on the object rather than above an NPC.
    code=asm(f"""
        ldr r0,=0x02108e90
        ldrh r4,[r0,#8]
        ldr r10,[r0,#4]
        cmp r4,#64
        bhi done
      loop:
        cmp r4,#0
        beq done
        subs r0,r10,#0x02000000
        blo done
        cmp r0,#0x800000
        bhs done
        tst r10,#3
        bne done
        sub r4,r4,#1
        ldrh r0,[r10,#4]
        tst r0,#12
        beq next
        ldrh r1,[r10,#2]
        cmp r1,#0
        beq next
        and r9,r0,#0x70
        cmp r9,#0x10
        cmpne r9,#0x20
        cmpne r9,#0x30
        bne next
        ldrh r2,[r10]
        cmp r2,#700
        bhs next
        ldr r0,=0x02108844
        add r1,r0,#0x8c
        add r2,r2,#0x700
        add r2,r2,#0x9e
        bl 0x0206dfc0
        cmp r0,#0
        bne next

        @ Offset the pulse by treasure ID. Keep a pinpoint between flashes.
        ldr r0,=0x02780e8c
        ldr r1,[r0]
        ldrh r0,[r10]
        add r1,r1,r0,lsl #4
        add r1,r1,r0
        and r1,r1,#63
        mov r5,#5
        cmp r1,#29
        movlo r5,#8
        cmp r1,#23
        movlo r5,#6
        cmp r1,#18
        movlo r5,#7
        cmp r1,#10
        movlo r5,#6
        cmp r1,#5
        movlo r5,#5
        cmp r9,#0x30
        bne loose
        @ Wardrobes use an interaction ID, not coordinates. Query the actual
        @ loaded object as in 02016684, and verify its assigned treasure ID.
        ldr r0,=0x020fb45c
        mov r1,#5
        ldrh r2,[r10,#6]
        bl 0x0201e854
        cmp r0,#0
        beq next
        ldrh r1,[r0,#0x30]
        ldrh r2,[r10]
        cmp r1,r2
        bne next
        mov r9,#0xc00
        b coords
      loose:
        mov r0,r10
        cmp r9,#0x10
        moveq r9,#0x800
        movne r9,#0xb00
      coords:
        add r0,r0,#8
        ldm r0,{{r1-r3}}
        add r2,r2,r9
        add r0,sp,#8
        stm r0,{{r1-r3}}
        mov r0,r6
        add r1,sp,#8
        mov r2,sp
        add r3,sp,#4
        bl 0x0202ec94
        cmp r0,#0
        bne next
        ldr r1,[sp]
        ldr r2,[sp,#4]
        cmp r1,#256
        bhs next
        cmp r2,#192
        bhs next
        sub r1,r1,#12
        sub r2,r2,#12
        mov r0,#1
        str r0,[r8,#0x74]
        str r5,[r8,#0x70]
        mov r0,r8
        lsl r1,r1,#12
        lsl r2,r2,#12
        mov r3,#0
        bl 0x0203a47c
        ldr r1,=0x04000444
        mov r2,#0
        str r2,[r1]
        mov r0,r8
        mov r1,#1
        bl 0x020473d8
        ldr r1,=0x04000448
        mov r2,#1
        str r2,[r1]
      next:
        ldr r10,[r10,#0x14]
        b loop
      done:
        b {RETURN}
        .ltorg
    """,ENTRY)
    assert len(code)<0x800 and not any(old[0x8800:0x9000])
    new=bytearray(old)
    new[0x990:0x994]=asm(f'beq {ENTRY}',HOOK)
    new[0x8800:0x8800+len(code)]=code
    return bytes(new)
