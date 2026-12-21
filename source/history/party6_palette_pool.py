# Historical Water’s Edition patch source. See README.md in this directory.
"""Private candidate: virtual reservation ranges, physical palettes on demand.

DS palette VRAM remains 16 KiB. Parent descriptors reserve logical ranges;
actual asset allocations acquire disjoint physical ranges. Resetting a native
descriptor releases the leases within its original reservation. The game
continues to upload and draw normal physical palette keys.
"""
from build_mod import asm
from party6_extended_memory import PROBE
BASE=0x23d5000
SIZE=0x1000
STATE=0x2701000
TABLE=STATE+0x20
# Every physical lease begins at a 16-byte boundary: this covers the maximum
# possible number of disjoint leases in the complete 16 KiB hardware pool.
COUNT=1024
INIT=BASE
RESET=BASE+0x100
ALLOC=BASE+0x200
RELEASE=BASE+0x600
FREE_RANGE=BASE+0x700
MODE=BASE+0x880
DIRECT=BASE+0x900
TRANSLATE=BASE+0x980
UPLOAD=BASE+0xc00
REMAP_RANGE=BASE+0xd00
# The shared 3D font outlives scene/model descriptor resets. Its single
# 16-colour palette has its own permanent 32-byte physical reservation.
FONT_PHYSICAL=0x3fe0

def compiled():
    out=[]
    def emit(at,source,limit):
        code=asm(source+'; .ltorg',at);assert len(code)<=limit,(hex(at),len(code),limit)
        out.append((at,code))
    emit(MODE,f'''
        push {{r1-r4,lr}}
        ldr r4,={PROBE}
        ldr r1,[r4]
        mvn r1,r1
        add r2,r4,#0x400000
        ldr r3,[r2]
        str r1,[r2]
        ldr r0,[r4]
        str r3,[r2]
        cmp r0,r1
        movne r0,#8
        moveq r0,#4
        pop {{r1-r4,pc}}
    ''',0x80)
    emit(INIT,f'''
        push {{r0-r4,lr}}
        bl {MODE}
        cmp r0,#8
        bne original
        ldr r0,={STATE}
        ldr r1,[r0]
        cmp r1,#8
        bne wipe
        ldr r1,[sp,#20]
        ldr r2,=0x0218d2c0
        cmp r1,r2
        beq initialized
      wipe:
        mov r1,#0
        ldr r2,={0x20+COUNT*16}
        bl 0x02001aac
        ldr r0,={STATE}
        mov r1,#8
        str r1,[r0]
      initialized:
        mov r0,#0x10000
        str r0,[sp]
      original:
        pop {{r0-r4,lr}}
        push {{r4,lr}}
        b 0x020bb794
    ''',0x100)
    emit(RESET,f'''
        @ The native reset only rewinds a reservation cursor. Models retain
        @ their keys across battle loads and upload those palettes again.
        @ Release ownership only when the corresponding descriptor resets.
        ldr r0,=0x210cf88
        b 0x020bb95c
    ''',0x100)
    emit(ALLOC,f'''
        @ The original r4 and caller LR remain on the native stack.
        ldr r12,[sp,#4]
        push {{r1-r3,r5-r11,r12,lr}}
        mov r11,r0
        bl {MODE}
        cmp r0,#8
        mov r0,r11
        bne done
        ldr r1,=0x0207df3c
        cmp r12,r1
        beq done
        mov r5,r0,lsl #16
        mov r5,r5,lsr #13
        mov r6,r0,lsr #16
        mov r6,r6,lsl #3
        cmp r6,#0
        beq done
        mov r0,r5
        mov r1,r6
        bl {FREE_RANGE}
        ldr r4,={TABLE}
        mov r7,#0
        mov r9,#0
        ldr r10,={TABLE+COUNT*16}
      restart:
        @ TEXPLTT_BASE uses 16-byte units except for four-colour textures.
        @ Align every physical lease to 16, including after an 8-byte lease.
        add r7,r7,#15
        bic r7,r7,#15
        ldr r8,={TABLE}
      scan:
        cmp r8,r10
        bhs found
        ldr r2,[r8,#8]
        cmp r2,#0
        bne occupied
        cmp r9,#0
        moveq r9,r8
        b next
      occupied:
        ldr r1,[r8,#4]
        add r2,r1,r2
        cmp r7,r2
        bhs next
        add r3,r7,r6
        cmp r3,r1
        bls next
        mov r7,r2
        b restart
      next:
        add r8,r8,#16
        b scan
      found:
        cmp r9,#0
        beq failed
        add r1,r7,r6
        ldr r2,={FONT_PHYSICAL}
        cmp r1,r2
        bhi failed
        str r5,[r9]
        str r7,[r9,#4]
        str r6,[r9,#8]
        ldr r12,[sp,#40]
        str r12,[r9,#12]
        ldr r1,={STATE}
        ldr r2,[r1,#8]
        add r2,r2,r6
        str r2,[r1,#8]
        ldr r3,[r1,#12]
        cmp r2,r3
        strhi r2,[r1,#12]
        ldr r2,[r1,#16]
        add r2,r2,#1
        str r2,[r1,#16]
        mov r0,r11,lsr #16
        mov r0,r0,lsl #16
        orr r0,r0,r7,lsr #3
        b done
      failed:
        ldr r1,={STATE}
        ldr r2,[r1,#4]
        add r2,r2,#1
        str r2,[r1,#4]
        mov r0,#0
      done:
        pop {{r1-r3,r5-r11,r12,lr}}
        pop {{r4,pc}}
    ''',0x400)
    emit(RELEASE,f'''
        push {{r0-r4,lr}}
        mov r4,r0
        bl {MODE}
        cmp r0,#8
        bne done
        ldr r0,[r4,#0x68]
        mov r0,r0,lsl #16
        mov r0,r0,lsr #13
        ldr r1,[r4,#0x6c]
        bl {FREE_RANGE}
      done:
        pop {{r0-r4,lr}}
        push {{r3-r5,lr}}
        b 0x0207df64
    ''',0x100)
    emit(FREE_RANGE,f'''
        push {{r0-r4,lr}}
        cmp r1,#0
        beq done
        add r1,r0,r1
        ldr r2,={TABLE}
        ldr r4,={TABLE+COUNT*16}
      scan:
        ldr r3,[r2,#8]
        cmp r3,#0
        beq next
        ldr r12,[r2]
        cmp r12,r1
        bhs next
        add r12,r12,r3
        cmp r12,r0
        bls next
        ldr r12,={STATE}
        ldr lr,[r12,#8]
        sub lr,lr,r3
        str lr,[r12,#8]
        mov r3,#0
        str r3,[r2,#8]
      next:
        add r2,r2,#16
        cmp r2,r4
        blo scan
      done:
        pop {{r0-r4,pc}}
    ''',0x180)
    # Both font renderers retain global 021077FC after descriptor resets.
    # A model-owned lease can therefore be released while glyphs still use
    # it. Give the font its own immutable destination, outside the asset pool.
    # Preserve the descriptor key and flags expected by the native caller.
    emit(DIRECT,f'''
        push {{r0,r2-r5,lr}}
        mrs r5,cpsr
        ldr r4,[r0,#0x68]
        bl {MODE}
        cmp r0,#8
        ldreq r1,={0x40000|FONT_PHYSICAL//8}
        movne r1,r4
        msr cpsr_f,r5
        pop {{r0,r2-r5,pc}}
        .ltorg
    ''',0x80)
    # Character creation changes colours inside an already loaded palette by
    # descriptor-relative offsets. Translate those direct logical writes too;
    # ordinary physical uploads bypass the lookup unchanged.
    emit(UPLOAD,f'''
        cmp r1,#0x4000
        blo original
        push {{r0,r2-r5,lr}}
        bl {MODE}
        cmp r0,#8
        bne restore
        mov r0,r1
        mov r1,r2
        bl {REMAP_RANGE}
        cmn r0,#1
        beq invalid
        mov r1,r0
        ldr r4,={STATE}
        ldr r5,[r4,#24]
        add r5,r5,#1
        str r5,[r4,#24]
      restore:
        pop {{r0,r2-r5,lr}}
      original:
        push {{r4-r6,lr}}
        b 0x020c66d0
      invalid:
        ldr r4,={STATE}
        ldr r5,[r4,#20]
        add r5,r5,#1
        str r5,[r4,#20]
        pop {{r0,r2-r5,pc}}
    ''',0x100)
    emit(REMAP_RANGE,f'''
        push {{r2-r6,lr}}
        ldr r2,={TABLE}
        ldr r3,={TABLE+COUNT*16}
        adds r6,r0,r1
        bcs failed
      search:
        ldr r4,[r2,#8]
        cmp r4,#0
        beq next
        ldr r5,[r2]
        cmp r0,r5
        blo next
        add r4,r5,r4
        cmp r6,r4
        bhi next
        ldr r4,[r2,#4]
        sub r0,r0,r5
        add r0,r0,r4
        pop {{r2-r6,pc}}
      next:
        add r2,r2,#16
        cmp r2,r3
        blo search
      failed:
        mvn r0,#0
        pop {{r2-r6,pc}}
    ''',0x100)
    return out

def patches():
    return [(at,asm(f'b {target}',at),asm(original,at)) for at,target,original in (
        (0x20bb790,INIT,'push {r4,lr}'),
        (0x20bb90c,ALLOC,'pop {r4,pc}'),
        (0x207df60,RELEASE,'push {r3-r5,lr}'),
        (0x20c66cc,UPLOAD,'push {r4-r6,lr}'),
        (0x20bb958,RESET,'ldr r0,[pc,#0x10]'))]+[
        (0x20432f0,asm(f'blne {DIRECT}',0x20432f0),asm('ldrne r1,[r0,#0x68]',0x20432f0))]
