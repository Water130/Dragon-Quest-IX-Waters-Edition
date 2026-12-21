# Historical Water’s Edition patch source. See README.md in this directory.
"""v103. Show a Priest's actual shared HP gain on the recipient's lower battle card."""
from build_v102 import *
import ndspy.codeCompression

V102='568412d7b4b8b9ccb5900da7f78f6dd2d6ab6d4cb877fc1d731946fa7a4e2422'
OUT=safe_dir(STAGE/'v103')
QA=safe_dir(STAGE/'qa'/'v103')
CANDIDATE=OUT/TARGET.name
MANIFEST=OUT/'candidate.json'
REPORT=ROOT/'build/party6/v103_release'
PREV=ROOT/'build/rollback/Dragon Quest IX - Water Mod v102.nds'
PRIOR=ROOT/'build/party6/v102_release/manifest.json'
SOURCES=['build_v103.py','build_v102.py','build_v101.py','build_v100.py','build_v79.py']
# Resident code uses only previously blank space. STATE contains remaining
# time, actor, card pointer, top Y, last map address, dirty flag and HP.
TRIGGER=0x27c8a00
FILTER=TRIGGER+0x200
RENDER=TRIGGER+0x300
COMPOSE=TRIGGER+0x500
NEWROUND=TRIGGER+0x700
GLYPHS=TRIGGER+0x800
STATE103=TRIGGER+0xb00
PIXELS=STATE103+0x40
LIFETIME=36
RECORDS103=0x23d7000
TILE103=438
MAP103=0x620b800
VRAM103=0x6208000+32*TILE103

def glyphs():
    # 7 x 11 pixels plus a one-pixel shadow, using existing buff palette 2.
    # Top glint, green face and a dark edge. No changes to shared colours.
    patterns=[
        '3e 7f 63 63 63 63 63 63 63 7f 3e',
        '0c 1c 3c 0c 0c 0c 0c 0c 0c 3f 3f',
        '3e 7f 63 03 07 0e 1c 38 70 7f 7f',
        '3e 7f 63 03 1e 1e 03 03 63 7f 3e',
        '06 0e 1e 36 66 66 7f 7f 06 06 06',
        '7f 7f 60 60 7e 7f 03 03 63 7f 3e',
        '1e 3e 70 60 7e 7f 63 63 63 7f 3e',
        '7f 7f 03 06 06 0c 0c 18 18 18 18',
        '3e 7f 63 63 3e 7f 63 63 63 7f 3e',
        '3e 7f 63 63 63 7f 3f 03 07 3e 3c',
        '00 00 0c 0c 0c 7f 7f 0c 0c 0c 00']
    out=bytearray()
    for pattern in patterns:
        rows=[0]+[v<<1 for v in bytes.fromhex(pattern)]+[0]
        for y in range(1,13):
            face,prev=rows[y],rows[y-1]
            shadow=prev | (prev>>1) | (face>>1)
            word=0
            for x in range(8):
                bit=128>>x
                color=(4 if y<=2 else 2) if face&bit else (3 if shadow&bit else 0)
                word|=color<<(4*x)
            out+=pack32(word)
    assert len(out)==11*48
    return bytes(out)

def sections103():
    # Only reroute the popup for the v102 tagged result. Keep the original
    # stack arguments for every other popup, including the primary heal.
    yield TRIGGER,asm(f"""
        cmp r5,#0
        beq original
        ldr ip,[r5,#8]
        cmp ip,#0
        beq original
        ldrh ip,[ip]
        cmp ip,#{SHARED}
        bne original
        cmp r1,#1
        blo original
        ldr ip,=9999
        cmp r1,ip
        bhi original
        push {{r0-r8,lr}}
        ldr r6,=0x4001000
        ldr r7,[r6]
        tst r7,#0x800
        beq fallback
        ldrh r7,[r6,#14]
        ldr r8,=0x170a
        cmp r7,r8
        bne fallback
        ldr r6,={RECORDS103}
        mov r7,#6
      find:
        ldr r8,[r6,#0x4c]
        cmp r8,r4
        beq found
        add r6,r6,#0x440
        add r6,r6,#8
        subs r7,r7,#1
        bne find
      fallback:
        pop {{r0-r8,lr}}
      original:
        b 0x203a49c
      found:
        ldr r7,[r6,#0x48]
        cmp r7,#164
        bhi fallback
        tst r7,#3
        bne fallback
        ldrb r8,[r6,#0x24]
        tst r8,#4
        bne fallback
        ldr r8,={STATE103}
        str r4,[r8,#4]
        str r6,[r8,#8]
        str r7,[r8,#12]
        mov r0,#1
        str r0,[r8,#20]
        str r1,[r8,#24]
        mov r0,r7
        bl {COMPOSE}
        mov r0,#{LIFETIME}
        str r0,[r8]
        pop {{r0-r8,pc}}
        .ltorg
    """,TRIGGER)
    # These two calls submit the action and its target. The first is also
    # used by names (x=40). Suppress only the recipient's two centred runs.
    yield FILTER,asm(f"""
        ldr ip,={STATE103}
        push {{r1-r3}}
        ldr r1,[ip]
        cmp r1,#0
        beq show
        ldr r1,[r0]
        cmp r1,#179
        bne show
        ldr r2,[ip,#8]
        ldr r1,[r2,#0x4c]
        ldr r3,[ip,#4]
        cmp r1,r3
        bne show
        ldr r1,[r2,#0x48]
        ldr r3,[ip,#12]
        cmp r1,r3
        bne show
        ldrb r3,[r2,#0x24]
        tst r3,#4
        bne show
        ldr r2,[r0,#4]
        sub r2,r2,r1
        cmp r2,#1
        cmpne r2,#13
        pop {{r1-r3}}
        bxeq lr
        b 0x203c1d8
      show:
        pop {{r1-r3}}
        b 0x203c1d8
        .ltorg
    """,FILTER)
    # Runs after the normal buff layer. Reserve only the last ten tiles
    # and columns 20..24, between the two groups of status icons. Repaint
    # the map on dirty HUD frames and remove only tiles that are still ours.
    yield RENDER,asm(f"""
        ldr r4,={STATE103}
        ldr r5,[r4]
        ldr r6,[r4,#16]
        orrs r0,r5,r6
        beq done
        ldr r0,=0x4001000
        ldr r1,[r0]
        tst r1,#0x800
        beq cancel
        ldrh r1,[r0,#14]
        ldr r2,=0x170a
        cmp r1,r2
        bne discard
        cmp r5,#0
        beq cancel
        ldr r0,[r4,#8]
        ldr r1,[r0,#0x4c]
        ldr r2,[r4,#4]
        cmp r1,r2
        bne cancel
        ldr r7,[r0,#0x48]
        ldr r2,[r4,#12]
        cmp r7,r2
        bne cancel
        ldrb r0,[r0,#0x24]
        tst r0,#4
        bne cancel
        lsr r7,r7,#3
        ldr r8,={MAP103+64+40}
        add r7,r8,r7,lsl #6
        cmp r6,#0
        cmpne r6,r7
        beq unchanged
        bl erase
      unchanged:
        ldr r0,[r4,#20]
        cmp r0,#0
        beq map
        ldr r1,={PIXELS}
        ldr r2,={VRAM103}
        mov r3,#80
      upload:
        ldr r0,[r1],#4
        str r0,[r2],#4
        subs r3,r3,#1
        bne upload
        str r3,[r4,#20]
      map:
        str r7,[r4,#16]
        ldr r1,={0x2000+TILE103}
        mov r2,#5
      fill:
        strh r1,[r7]
        add r1,r1,#1
        strh r1,[r7,#64]
        add r1,r1,#1
        add r7,r7,#2
        subs r2,r2,#1
        bne fill
        sub r5,r5,#1
        str r5,[r4]
        b done
      cancel:
        cmp r6,#0
        beq discard
        bl erase
      discard:
        mov r0,#0
        str r0,[r4]
        str r0,[r4,#16]
      done:
        pop {{r4-r11,pc}}
      erase:
        ldr r1,={0x2000+TILE103}
        mov r2,#5
        mov r3,#256
      wipe:
        ldrh r0,[r6]
        cmp r0,r1
        strheq r3,[r6]
        add r1,r1,#1
        ldrh r0,[r6,#64]
        cmp r0,r1
        strheq r3,[r6,#64]
        add r1,r1,#1
        add r6,r6,#2
        subs r2,r2,#1
        bne wipe
        bx lr
        .ltorg
    """,RENDER)
    # Compose once, outside video memory. Centre even-length numbers
    # by splitting each glyph between two adjacent tile columns.
    yield COMPOSE,asm(f"""
        push {{r4-r10,lr}}
        ldr r4,={PIXELS}
        mov r2,#80
        mov r3,#0
      zero:
        subs r2,r2,#1
        str r3,[r4,r2,lsl #2]
        bne zero
        and r0,r0,#7
        add r4,r4,r0,lsl #2
        mov r7,r1
        ldr r8,=1000
        mov r9,#0
        cmp r7,r8
        bhs sign
        mov r8,#100
        mov r9,#4
        cmp r7,r8
        bhs sign
        mov r8,#10
        mov r9,#8
        cmp r7,r8
        movlo r8,#1
        movlo r9,#12
      sign:
        tst r9,#8
        addne r4,r4,#64
        mov r0,#10
        bl glyph
      digit:
        mov r0,#0
      count:
        cmp r7,r8
        subhs r7,r7,r8
        addhs r0,r0,#1
        bhs count
        bl glyph
        cmp r8,#1
        popeq {{r4-r10,pc}}
        cmp r8,#10
        moveq r8,#1
        beq digit
        cmp r8,#100
        moveq r8,#10
        movne r8,#100
        b digit
      glyph:
        ldr r1,={GLYPHS}
        mov r2,#48
        mla r1,r0,r2,r1
        mov r5,r4
        mov r6,#12
      line:
        ldr r2,[r1],#4
        tst r9,#4
        streq r2,[r5]
        beq next
        ldr r3,[r5]
        orr r3,r3,r2,lsl #16
        str r3,[r5]
        lsr r2,r2,#16
        str r2,[r5,#64]
      next:
        add r5,r5,#4
        subs r6,r6,#1
        bne line
        add r4,r4,#64
        bx lr
        .ltorg
    """,COMPOSE)
    yield NEWROUND,asm(f"""
        push {{ip}}
        ldr ip,={STATE103}
        str r2,[ip]
        pop {{ip}}
        b {RESET}
        .ltorg
    """,NEWROUND)
    yield GLYPHS,glyphs()

def hooks103():
    return [(25,0x21da880,'bl 0x203a49c',f'bl {TRIGGER}'),
            (0,0x217051c,'bl 0x203c1d8',f'bl {FILTER}'),
            (0,0x2181014,'bl 0x203c1d8',f'bl {FILTER}'),
            (0,0x21741b4,'pop {r4-r11,pc}',f'b {RENDER}')]

def edits(source):
    assert sha(source)==V102 and sha(original())==ORIGINAL_SHA
    off,arm,img,_=parts(source)
    sect,=[s for s in img.sections if s.ramAddress==0x27b0000]
    assert arm.count(bytes(sect.data))==1
    pos=off+arm.index(bytes(sect.data))-sect.ramAddress
    changes=[]
    with source.open('rb') as f:
        r=Reader(f)
        def put(at,old,new):
            assert fetch(f,at,len(old))==old and old!=new and len(new)==len(old)>0,hex(at)
            changes.append((at,len(old),new))
        assert PIXELS+320<=min(sect.ramAddress+len(sect.data),0x27cc000)
        assert fetch(f,pos+TRIGGER,PIXELS+320-TRIGGER)==bytes(PIXELS+320-TRIGGER)
        end=TRIGGER
        for a,b in sections103():
            assert end<=a and a+len(b)<=STATE103,(hex(a),len(b))
            put(pos+a,bytes(len(b)),b)
            end=a+len(b)
        site=0x27c81dc
        put(pos+site,asm(f'b {RESET}',site),asm(f'b {NEWROUND}',site))
        for idx in (0,25):
            table=U(r.head,80)+32*idx
            inf=struct.unpack('<8I',fetch(f,table,32))
            lo,hi=r.spans[inf[6]]
            raw=fetch(f,lo,hi-lo)
            compressed=inf[7]>>24
            assert compressed==int(idx==0)
            data=bytearray(ndspy.codeCompression.decompress(raw) if compressed else raw)
            assert len(data)==inf[2]
            for ov,at,old,new in hooks103():
                if ov!=idx:continue
                k=at-inf[1]
                assert 0<=k<len(data)-3 and data[k:k+4]==asm(old,at),hex(at)
                data[k:k+4]=asm(new,at)
                if not compressed:put(lo+k,asm(old,at),asm(new,at))
            if not compressed:continue
            encoded=bytes(ndspy.codeCompression.compress(bytes(data)))
            assert ndspy.codeCompression.decompress(encoded)==data
            room=max(hi-lo,len(encoded))
            assert lo+room<=min(a for a,b in r.spans if a>=hi),len(encoded)
            orig=fetch(f,lo,room)
            assert orig[len(raw):]==b'\xff'*(room-len(raw))
            put(lo,orig,encoded.ljust(room,b'\xff'))
            if len(raw)!=len(encoded):
                put(table+28,pack32(0x1000000+len(raw)),pack32(0x1000000+len(encoded)))
                put(r.t+8*inf[6]+4,pack32(hi),pack32(lo+len(encoded)))
    return sorted(changes)
