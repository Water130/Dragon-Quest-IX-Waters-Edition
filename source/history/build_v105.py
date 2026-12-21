# Historical Water’s Edition patch source. See README.md in this directory.
from preimages import expected_hex
"""Water's Edition v105. One charge, two native coup de grâce choices."""
from build_v104 import *
from build_v62 import MARK
import ndspy.codeCompression
V104='ee6ec9cac07a60e418270ad13c98b475bb795e6b087b055f9bc25d09381e4b27'
OUT=safe_dir(STAGE/'v105')
QA=safe_dir(STAGE/'qa'/'v105')
CANDIDATE=OUT/TARGET.name
MANIFEST=OUT/'candidate.json'
REPORT=ROOT/'build/party6/v105_release'
PREV=ROOT/'build/rollback/Dragon Quest IX - Water Mod v104.nds'
PRIOR=ROOT/'build/party6/v104_release/manifest.json'
SOURCES=['build_v105.py','build_v104.py','build_v103.py','build_v102.py','build_v79.py']
INK=0x27cac00
SECOND=INK+0x80
PAIR=INK+0x100
LIST=INK+0x180
HELPER=INK+0x240
ACCEPT=INK+0x2a0
REFRESH=INK+0x300
COMBO=INK+0x380
ROWS=INK+0x400
RAISE=INK+0x480
POT=INK+0x540
DETECT=INK+0x5c0
HANDOFF=INK+0x600
PAGES=INK+0x680
PAIR_Y=PAGES+0x40
GLYPH=PAGES+0x80
HEIGHT=PAGES+0xc0
COUPS=[505,506,507,508,509,510,511,512,513,514,527,516]
def sections105():
    # Draw once with the menu's own blue. Unlike the vanilla floating
    # OBJ highlight this follows all the changes to padding and scroll.
    yield INK,asm("""
        cmp r8,#5
        bne done
        mov r0,sb
        cmp r6,#0
        moveq r1,#3
        movne r1,#7
        bl 0x2041e80
      done:
        b 0x21765b0
    """,INK)
    # live data in r0. Return sub in ip, or zero. Check both jobs and
    # reject duplicate, empty and invalid tags without touching the save.
    yield SECOND,asm("""
        ldr ip,[r0,#0x950]
        cmp ip,#1
        blo invalid
        cmp ip,#12
        bhi invalid
        push {r1}
        ldrb r1,[r0,#0x193]
        sub r1,r1,#208
        cmp r1,ip
        mov ip,r1
        pop {r1}
        beq invalid
        cmp ip,#12
        bxls lr
      invalid:
        mov ip,#0
        bx lr
    """,SECOND)
    yield PAIR,asm(f"""
        push {{r3,lr}}
        bl {SECOND}
        ldr r7,[r0,#0x950]
        str ip,[sp,#16]
        pop {{r3,pc}}
    """,PAIR)
    # The vanilla menu writes the name from the localized battle name
    # catalogue (key 99+job). Reuse it for row one and its touch region.
    yield LIST,asm("""
        push {r6,lr}
        ldr r6,[sp,#16]
        bl 0x2041b80
        cmp r6,#0
        popeq {r6,pc}
        add r0,r5,#0xb8
        mov r1,#0
        bl 0x20e0444
        mov r1,r0
        mov r0,r4
        bl 0x2042068
        add r0,r5,#0xb8
        add r1,r6,#99
        bl 0x20e0444
        mov r2,r0
        mov r0,r4
        mov r1,#1
        bl 0x2041b80
        pop {r6,pc}
    """,LIST)
    for a,reg,owner in ((HELPER,'r2','r4'),(ACCEPT,'r5','r7')):
        yield a,asm(f"""
            ldr {reg},[r0,#0x950]
            ldrb ip,[{owner},#0x23]
            cmp ip,#1
            bxne lr
            push {{r3,lr}}
            bl {SECOND}
            cmp ip,#0
            movne {reg},ip
            pop {{r3,pc}}
        """,a)
    yield REFRESH,asm("""
        ldrb ip,[r7,#0x23]
        strb r0,[r7,#0x23]
        cmp ip,r0
        bxeq lr
        push {r0-r3,ip,lr}
        mov r0,r4
        mov r1,r7
        bl 0x2179cdc
        pop {r0-r3,ip,pc}
    """,REFRESH)
    # The native co-op check re-reads the main vocation. Resolve by the
    # committed action, not the current cursor. Its own rules stay intact.
    yield COMBO,asm(f"""
        push {{r1,lr}}
        bl {SECOND}
        cmp ip,#0
        beq primary
        lsl r1,ip,#1
        ldrh r1,[sl,r1]
        cmp r1,r2
        moveq r0,ip
        popeq {{r1,pc}}
      primary:
        ldr r0,[r0,#0x950]
        pop {{r1,pc}}
    """,COMBO)

    yield ROWS,asm(f"""
        bl 0x200f398
        ldr r1,[sb,#0x4c]
        bl 0x200fe00
        cmp r0,#0
        beq done
        bl 0x2053c7c
        cmp r0,#0
        beq done
        bl {SECOND}
        cmp ip,#0
        movne r4,#2
        movne r6,#2
      done:
        b 0x217ae00
    """,ROWS)

    # A targeted service raises a single native card. On the compact HUD
    # followers without a native slot used to mirror the last animated row.
    # In the service overlay follow the lowest occupied card instead. All
    # cards still slide together when the entire party is being displayed.
    yield RAISE,asm("""
        mov r1,#20
        cmp r5,#4
        ldrblo r2,[r6,r5]
        cmplo r2,#4
        blo normal
        ldr r2,=0x23d9ffc
        ldr r2,[r2]
        cmp r2,#3
        bne normal
        push {r3,r4,r7,lr}
        ldr r2,=0x20fdc70
        mov r3,#0
        mov r4,#0
      loop:
        ldrb r7,[r6,r3]
        cmp r7,#4
        bhs skip
        ldr r7,[r2]
        cmp r7,r4
        movhi r4,r7
        movhi r0,r3
      skip:
        add r2,r2,#20
        add r3,r3,#1
        cmp r3,#4
        blo loop
        pop {r3,r4,r7,lr}
      normal:
        b 0x27a94c4
        .ltorg
    """,RAISE)

    # X closes before the queued portable alchemy task starts. Consult the
    # actual field task list (also during hand-off), never a saved flag.
    yield POT,asm("""
        ldr ip,=0x20f33d8
        ldr ip,[ip]
        cmp ip,#0
        bxeq lr
        add ip,ip,#0x3000
        ldr r1,[ip,#0x6fc]
        cmp r1,#0
        moveq ip,#0
        bxeq lr
        ldr r2,[ip,#0xb44]
        ldr ip,[r1]
      next:
        cmp ip,#0
        bxeq lr
        cmp ip,r2
        ldrne ip,[ip,#4]
        bne next
        ldrb r1,[ip]
        cmp r1,#43
        ldrbeq r1,[ip,#0x49]
        cmpeq r1,#2
        movne ip,#0
        bx lr
        .ltorg
    """,POT)
    # Skip only the roaming-monster search. Keep walking, animations,
    # spawning and the inn / recipe book exactly as in the original game.
    yield DETECT,asm(f"""
        push {{r0,lr}}
        bl {POT}
        cmp ip,#0
        pop {{r0,lr}}
        beq 0x20790bc
        bx lr
    """,DETECT)
    yield HANDOFF,asm(f"""
        push {{r0,lr}}
        bl {POT}
        cmp ip,#0
        pop {{r0,lr}}
        beq 0x20397d0
        mov r1,#1
        b 0x20397dc
    """,HANDOFF)

    # Keep the original format for short lists. A full Abilities page
    # uses 13 tiles of height, leaving the help window all ten of its tiles.
    yield PAGES,asm("""
        mov r5,#0
      count:
        add r5,r5,#1
        subs r0,r0,#7
        bgt count
        b 0x217acd8
    """,PAGES)
    yield PAIR_Y,asm("""
        ldrb ip,[r4,#0xc4]
        cmp ip,#16
        bne 0x23d1f40
        ldrsh ip,[r4,#0xaa]
        cmp ip,#13
        bne 0x23d1f40
        ldrsh ip,[r4,#0xae]
        cmp ip,#6
        movlo ip,#0
        movhs ip,#11
        strh ip,[r4,#0xae]
        movlo r3,#13
        movhs r3,#1
        strh r2,[r0,#0xac]
        b 0x217628c
    """,PAIR_Y)
    yield GLYPH,asm("""
        cmp r4,#9
        beq 0x27902d8
        cmp r4,#13
        ldrbeq ip,[r0,#0xc4]
        cmpeq ip,#16
        b 0x27902d8
    """,GLYPH)
    yield HEIGHT,asm("""
        cmp r0,#4
        movgt ip,#13
        strhgt ip,[r5,#0xa2]
        movgt ip,#7
        strhgt ip,[r5,#0xaa]
        cmp r0,#7
        b 0x21790a4
    """,HEIGHT)

def page_hooks():
    return [(0x217aca0,'cmp r0,#4','cmp r0,#7'),
            (0x217acb0,'mov r4,#4','mov r4,#7'),
            (0x217acb8,'add r1,r0,#3',f'b {PAGES}'),
            (0x21790a0,'cmp r0,#4',f'b {HEIGHT}'),
            (0x2176288,'b 0x23d1f40',f'b {PAIR_Y}')]

def hooks105():
    return [
        (0x217ade8,'b 0x217ae00',f'b {ROWS}'),
        (0x2176598,'cmp r6,#0',f'b {INK}'),
        (0x2170af0,'bl 0x205ac50','mov r0,r0'),
        (0x2179f24,'ldr r7,[r0,#0x950]',f'bl {PAIR}'),
        (0x2179f84,'mov r1,r6','mov r1,#0'),
        (0x2179f88,'bl 0x2041b80',f'bl {LIST}'),
        (0x2179d3c,'ldr r2,[r0,#0x950]',f'bl {HELPER}'),
        (0x217be98,'ldr r5,[r0,#0x950]',f'bl {ACCEPT}'),
        (0x217be2c,'strb r0,[r7,#0x23]',f'bl {REFRESH}'),
        (0x2175ac8,'ldr r0,[r0,#0x950]',f'bl {COMBO}')]


def ability_star():
    # 10x10 inline ability glyph only. The lettering palette already has
    # white, yellow and amber in active and disabled form. No OBJ changes.
    rows=('0000dd0000',
          '0000dd0000',
          '000bddb000',
          'ddddffdddd',
          '0bddffddb0',
          '00bddddb00',
          '00ddbbdd00',
          '0bdd00ddb0',
          '0db0000bd0',
          '0000000000')
    return bytes(int(row[j:j+2][::-1],16) for row in rows for j in range(0,10,2))

def wind():
    # Green and white air currents taper down to a single tip.
    rows=('0055555500',
          '55ffffff55',
          '5f500005f5',
          '0555fff550',
          '0005555000',
          '005ff55500',
          '0005550000',
          '0005f50000',
          '0000500000',
          '0005000000')
    return bytes(int(row[j:j+2][::-1],16) for row in rows for j in range(0,10,2))

def edits(source):
    assert sha(source)==V104 and sha(original())==ORIGINAL_SHA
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
        end=INK
        for a,b in sections105():
            assert end<=a and a+len(b)<=min(0x27cc000,sect.ramAddress+len(sect.data)),(hex(a),len(b))
            put(pos+a,bytes(len(b)),b)
            end=a+len(b)
        # Installed v85 routines. Both the spawn and copy hooks call
        # 027b6ea4. A separate path sets HP for transformations. The old
        # v79 bodies are unreachable. Keep zone, bosses, roll and MP intact.
        for at,reg in [(0x27b6ec0,'r0'),(0x27b698c,'r3')]:
            put(pos+at,asm(f'moveq {reg},#175',at),asm(f'moveq {reg},#150',at))
        mark,tail=r.spans[r.fs.idOf(MARK)]
        assert tail-mark==0x30000
        old=bytes.fromhex(expected_hex(50, "024e92202cf0dfbcf0b36c1311b1d8fd998655b338ae488c0e4170a8fb483757"))
        put(mark+0x2f400+500,old,ability_star())
        old=bytes.fromhex(expected_hex(50, "57612253ba5b8147aac12bf9014ebe3b4175b9e2c7720b4e40093e9ce924de35"))
        put(mark+0x2f400+750,old,wind())
        site=0x27902d4
        put(mark+site-0x2780000,asm('cmpeq r4,#9',site),asm(f'beq {GLYPH}',site))
        site=0x27a94c0
        put(mark+site-0x2780000,asm('mov r1,#20',site),asm(f'b {RAISE}',site))
        site=0x2076bc4
        put(off+site-0x2000000,asm('bl 0x20790bc',site),asm(f'bl {DETECT}',site))
        for idx in (0,17):
            table=U(r.head,80)+32*idx
            inf=struct.unpack('<8I',fetch(f,table,32))
            lo,hi=r.spans[inf[6]]
            raw=fetch(f,lo,hi-lo)
            compressed=inf[7]>>24
            assert compressed==int(idx==0)
            data=bytearray(ndspy.codeCompression.decompress(raw) if compressed else raw)
            assert len(data)==inf[2]
            hooks=hooks105()+page_hooks() if idx==0 else [
                (a,'bl 0x20397d0',f'bl {HANDOFF}') for a in (0x21a588c,0x21a58f8)]
            for at,old,new in hooks:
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
