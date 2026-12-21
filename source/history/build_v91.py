# Historical Water’s Edition patch source. See README.md in this directory.
"""Water's Edition v91. Explain vocation-level limits and center both dialogue badges."""
from build_v90 import *
V90='c5b26b8913bc3e3a5e1ee50c161f4238989be2df07c8f627c4f29e4f09590c42'
OUT=safe_dir(STAGE/'v91')
QA=safe_dir(STAGE/'qa'/'v91')
CANDIDATE=OUT/TARGET.name
MANIFEST=OUT/'candidate.json'
REPORT=ROOT/'build/party6/v91_release'
PREV=ROOT/'build/rollback/Dragon Quest IX - Water Mod v90.nds'
PRIOR=ROOT/'build/party6/v90_release/manifest.json'
SOURCES=['build_v91.py','build_v90.py','build_v89.py','build_v80.py','party6_vocation_icon_colours.py']
from build_v80 import encode
MESSAGE={
    'fr':"Vous ne pouvez pas améliorer davantage\ncette compétence au niveau actuel\nde la vocation sélectionnée.",
    'en':"You cannot raise this skill any further\nat this vocation's current level.",
}
# Reserved tail of the resident vocation menu. Avoid both v89 arithmetic stubs.
BLOCKED=0x27ba840
NOTICE=0x27ba900
SCALE=0x27ba960
FR=0x27baa00
EN=0x27bab00
TOKEN=0x27bb490
BADGES=0x27bac00
DRAW=0x27ba9a0
def badges():
    from party6_vocation_icon_colours import resources,pixel
    data=resources()[1]
    result=bytearray(12*64)
    for job in range(1,13):
        tile=data[job*128:(job+1)*128]
        for y in range(7):
            for x in range(7):
                if x in (0,6) and y in (0,6):continue
                colors={}
                for j in range(12*y//7,(12*y+11)//7+1):
                    for i in range(12*x//7,(12*x+11)//7+1):
                        idx=pixel(tile,i,j)
                        w=min((x+1)*12,(i+1)*7)-max(x*12,i*7)
                        h=min((y+1)*12,(j+1)*7)-max(y*12,j*7)
                        if idx>1:colors[idx]=colors.get(idx,0)+w*h
                val=1
                if sum(colors.values())>=58:
                    val=max(colors,key=lambda c:colors[c]*(3 if c in (5,11,13,4,8) else 5))
                result[(job-1)*64+y*8+x]=val
    # Keep narrow strokes legible after sampling (staff, blade, note, etc.).
    # Palette indices come from the same material ramp as the source tile.
    hints={
        1:[(3,3,4),(2,4,6),(1,5,6),(4,1,4),(3,2,4),(2,3,4),(4,3,1),(5,3,1),(6,1,1)],
        2:[(4,4,13),(2,5,13),(1,6,1),(1,5,12),(5,5,12),(0,5,1),(3,1,12),(3,2,12)],
        3:[(5,2,10),(1,2,10),(2,1,1),(4,1,1),(3,1,9),(3,2,10),(4,2,9)],
        4:[(0,4,1),(6,4,1),(3,2,7),(2,3,7),(4,3,7)],
        5:[(2,5,4),(3,4,4),(1,5,3),(2,4,4),(3,3,4),(4,3,10),(5,2,7)],
        6:[(4,4,10),(5,4,1),(4,2,1),(3,5,9),(1,5,10),(2,6,1)],
        7:[(1,1,4),(5,1,4),(1,4,4),(5,4,4),(3,6,1)],
        8:[(3,0,10),(2,1,10),(2,5,10),(3,6,10),(3,2,12),(4,4,12)],
        9:[(2,2,12),(3,2,13),(3,3,13),(3,4,13)],
        10:[(2,3,10),(2,4,1),(3,4,1)],
        11:[(1,3,15),(3,1,15),(5,3,15),(2,5,3),(4,5,3)],
        12:[(4,1,10),(4,2,4),(3,3,4),(2,4,4),(3,5,9),(5,4,9)],
    }
    for job,points in hints.items():
        for x,y,c in points:result[(job-1)*64+y*8+x]=c
    return bytes(result)

def plan(source):
    import ndspy.codeCompression as blz
    assert sha(source)==V90 and sha(original())==ORIGINAL_SHA
    previous=read(PRIOR)
    assert previous['installed'] and previous['sha256']==V90
    syms=previous['navigation']
    edits=[]
    with source.open('rb') as f:
        reader=Reader(f)
        start,end=reader.spans[13]
        packed=fetch(f,start,end-start)
        ov=bytearray(blz.decompress(packed))
        assert len(ov)==0x4440 and blz.compress(bytes(ov))==packed
        offset,block=resident(f,reader)
        def fix(a,old,new):
            x=asm(old,a);y=asm(new,a)
            pos=(offset+a-BASE if a>=BASE else U(reader.head,32)+a-0x2000000)
            assert len(x)==len(y) and fetch(f,pos,len(x))==x,hex(a)
            edits.append((pos,len(x),y))
        def add(a,data,limit):
            if isinstance(data,str):data=asm(data+'; .ltorg',a)
            assert a+len(data)<=limit and not any(block[a-BASE:a-BASE+len(data)])
            edits.append((offset+a-BASE,len(data),data))
        # check87 is polled even while idle. Enter native acknowledgement
        # state 2 only on an actual '+' action (button or touchscreen).
        # Never interfere with confirmation, a locked row or full mastery.
        assert U(ov,0x21864ec-VA)==0x611
        fix(0x27ba6dc,'beq 0x21863f4',f'beq {BLOCKED}')
        add(BLOCKED,f'''
            cmp r0,#100
            bhs 0x21863f4
            cmp r6,#0
            bge 0x21863f4
            ldr r0,[r8,#0x65c]
            add r0,r8,r0
            ldrb r0,[r0,#0x69c]
            cmp r0,#0
            bne 0x21863f4
            ldr r0,=0x2114e30
            ldr r1,=0x611
            bl 0x201249c
            cmp r0,#0
            bne warn
            add r0,r8,#0x38
            mov r1,#11
            bl 0x21842a0
            cmp r0,#0
            beq 0x21863f4
        warn:
            ldr r0,={TOKEN}
            add r1,r8,#0x620
            str r1,[r0]
            mov r6,#2
            b 0x21863f4
        ''',NOTICE)
        # Match and consume only our own pending window. Retain all other
        # native message lookups, including both confirmation questions.
        assert not any(block[TOKEN-BASE:TOKEN-BASE+4])
        add(NOTICE,f'''
            ldr r2,={TOKEN}
            ldr r3,[r2]
            cmp r0,r3
            bne 0x20e0444
            mov r3,#0
            str r3,[r2]
            ldr r2,=0x27bb40c
            ldr r2,[r2]
            cmp r2,#1
            ldreq r0,={FR}
            ldrne r0,={EN}
            bx lr
        ''',SCALE)
        for a in (0x21857f0,0x2185974):
            k=a-VA
            assert ov[k:k+4]==asm('bl 0x20e0444',a)
            ov[k:k+4]=asm(f'bl {NOTICE}',a)
        add(FR,encode(MESSAGE['fr'])+b'\0',EN)
        add(EN,encode(MESSAGE['en'])+b'\0',LIMIT-40)
        # The existing glyph87 hook recognizes just the two badges. Its
        # comparison flags are still live at the model scale instructions.
        # Keep the 8x8 texture slot, scale only X/Y, leave depth and all
        # ordinary glyphs at 1:1, and compensate the position per line.
        fix(0x27ba708,'addeq r0,r0,#2;addeq r2,r2,#2','addeq r0,r0,#0;addeq r2,r2,#1')
        fix(0x2041824,'mov r2,#0x1000',f'b {SCALE}')
        add(SCALE,'''
            moveq r2,#0x1c00
            movne r2,#0x1000
            str r2,[ip,#0x28]
            str r2,[ip,#0x28]
            mov r2,#0x1000
            b 0x2041830
        ''',FR)
        # Reuse glyph87's checked job and selected palette. Build directly
        # from the 12px source, skipping the earlier 12 -> 9 -> 7 sampling.
        fix(0x27b9a0c,'add r6,r4,#1',f'b {DRAW}')
        add(DRAW,f'''
            ldr r1,=0x27ae880
            sub r0,r0,r1
            ldr r1,={BADGES}
            add r0,r1,r0,lsr #1
            mov r4,#64
        loop:
            ldrb r5,[r0],#1
            cmp r5,#0
            addne r6,r3,r5,lsl #1
            ldrhne r5,[r6]
            orrne r5,r5,sb
            strh r5,[r2],#2
            subs r4,r4,#1
            bne loop
            b 0x27b9aa8
        ''',FR)
        add(BADGES,badges(),LIMIT-40)
        new=blz.compress(bytes(ov))
        size=len(new)
        span=max(size,len(packed))
        assert blz.decompress(new)==ov and start+span<=reader.spans[14][0]
        assert fetch(f,end,span-len(packed))==b'\xff'*(span-len(packed))
        fat=U(reader.head,0x48)+13*8+4
        overlay=U(reader.head,0x50)+13*32+28
        assert fetch(f,fat,4)==pack32(end)
        assert fetch(f,overlay,4)==pack32(0x1000000+len(packed))
        if size!=len(packed):
            edits.extend([(fat,4,pack32(start+size)),(overlay,4,pack32(0x1000000+size))])
        edits.append((start,span,new.ljust(span,b'\xff')))
    return sorted(edits),dict(syms,blocked91=BLOCKED,notice91=NOTICE,scale91=SCALE,draw91=DRAW,badges91=BADGES)
