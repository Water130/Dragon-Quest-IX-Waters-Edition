# Historical Water’s Edition patch source. See README.md in this directory.
"""Water's Edition v107. Journal sync and faster transitions without changing game data."""
from build_v106 import *
from build_v82 import resident
V106='78943f5cf2292f16017727eb402c30a61ecd9484022ea1ff272abd893ae7d794'
OUT=safe_dir(STAGE/'v107')
QA=safe_dir(STAGE/'qa'/'v107')
CANDIDATE=OUT/TARGET.name
MANIFEST=OUT/'candidate.json'
REPORT=ROOT/'build/party6/v107_release'
PREV=ROOT/'build/rollback/Dragon Quest IX - Water Mod v106.nds'
PRIOR=ROOT/'build/party6/v106_release/manifest.json'
SOURCES=['build_v107.py','build_v106.py','build_v82.py','party6_palette_pool.py']
# Tail of the resident v93 segment, below the v93 relay block at 027c6000.
JOURNAL=0x27c3200
FIND=0x27c3260
SORT=0x27c33a0
FONT=0x27c3500
ENTRY_IDX=FONT
ENTRY_PTR=FONT+8
READ=0x27c3700
SAVE=0x27c3740
INDEX=0x27c3780
COPY=0x27c3840
FONT_MEM=0x27c3900
RECIPE_MEM=0x27c3c00
SORT_MEM=0x27c4100
VALID=0x27c4900
# Gap after the palette pool. Stop below water/qmark.bin.
SECTORS=0x2706000
RUNS=[(0x9fb400,464),(0x125000,243),(0x659c00,261)]
assert SECTORS+sum(n for _,n in RUNS)*512<=0x2780000
def routines():
    # The journal's footer (sprite 2) is drawn throughout the fade.
    # The old trigger was the cursor, enabled only when input starts.
    # Leave all non-journal paths on the existing v64 VPC filter.
    yield JOURNAL,FIND,f"""
        ldrb ip,[r1,#0x22]
        cmp ip,#2
        ldreq ip,[r1,#0x18]
        cmpeq ip,#0x24000
        bne 0x23d918c
        ldr ip,=0x23d9ffc
        ldr ip,[ip]
        cmp ip,#4
        beq 0x27c2978
        b 0x23d918c
    """
    # Build an index of the actual recipe IDs once. Accesses must still
    # match the requested ID in the live record. The original scan handles
    # misses, smaller tables and nonstandard IDs without changing their order.
    yield FIND,SORT,f"""
        ldrh r2,[r0,#10]
        sub r3,r2,#0x1d0
        cmp r3,#6
        bne slow
        cmp r1,#512
        bhs slow
        push {{r4-r7}}
        ldr r4,={RECIPE_MEM}
        ldr r5,[r0,#4]
        ldr r3,[r4]
        cmp r3,r5
        beq verify
        mov r3,#0
        mov r6,#1024
      zero:
        str r3,[r4,r6]
        subs r6,r6,#4
        bne zero
      loop:
        subs r2,r2,#1
        add r6,r5,r2,lsl #5
        ldrh r7,[r6]
        cmp r7,#512
        addlo r7,r4,r7,lsl #1
        addlo r6,r2,#1
        strhlo r6,[r7,#4]
        cmp r2,#0
        bne loop
        str r5,[r4]
      verify:
        add r6,r4,r1,lsl #1
        ldrh r6,[r6,#4]
        subs r6,r6,#1
        blo miss
        add r6,r5,r6,lsl #5
        ldrsh r7,[r6]
        cmp r1,r7
        moveq r0,r6
        pop {{r4-r7}}
        bxeq lr
        b slow
      miss:
        pop {{r4-r7}}
        cmp r1,#0
        moveq r0,#0
        bxeq lr
      slow:
        push {{r3,lr}}
        b 0x2071d74
    """
    # Native 0207215c links eligible recipes by increasing signed key.
    # Iterate backwards so ties select the first row as in 0207219c.
    # Only touch the native links once every key has been checked.
    yield SORT,FONT,f"""
        push {{r3-r8,ip,lr}}
        ldrh r1,[r0,#10]
        sub r2,r1,#0x1d0
        cmp r2,#6
        bne slow
        ldr r2,[r0,#4]
        ldr r3,={SORT_MEM}
        mov r4,#0
        mov r5,#0x800
      clear:
        subs r5,r5,#4
        str r4,[r3,r5]
        bne clear
      loop:
        sub r1,r1,#1
        add r6,r2,r1,lsl #5
        ldr r7,[r6,#16]
        tst r7,#0x200000
        beq next
        ldrsh r7,[r6,#22]
        cmp r7,#0
        bgt next
        ldrsh r7,[r6,#24]
        cmp r7,#0
        blt next
        cmp r7,#512
        bhs slow
        str r6,[r3,r7,lsl #2]
      next:
        cmp r1,#0
        bne loop
        mov r1,#512
      link:
        subs r1,r1,#1
        ldr r6,[r3,r1,lsl #2]
        cmp r6,#0
        strne r4,[r6,#28]
        movne r4,r6
        cmp r1,#0
        bne link
        str r4,[r0]
        mov r0,#0
        pop {{r3-r8,ip,pc}}
      slow:
        pop {{r3-r8,ip,lr}}
        push {{r3-r5,lr}}
        b 0x2072160
    """
    # One ordered chain per initial byte or tag prefix. Both text APIs
    # still use the game's own comparison and first-match semantics.
    yield FONT,READ,f"""
        mov ip,#0
        b begin
        mov ip,#1
      begin:
        cmp r0,#0
        cmpne r1,#0
        bne fallback
        cmp r0,#0
        beq fallback
        ldr r2,=0x210782c
        ldr r2,[r2]
        ldr r3,[r2,#4]
        cmp r3,#245
        bne fallback
        push {{r4-r10,lr}}
        mov r10,ip
        mov r8,r0
        ldr r4,[r2,#16]
        ldr r5,={FONT_MEM}
        ldr r6,[r5]
        cmp r6,r4
        beq lookup
        mov r0,#0
        str r0,[r5]
        mov r1,#256
      clear:
        str r0,[r5,r1]
        subs r1,r1,#4
        bne clear
        add r7,r5,#0x104
      index:
        sub r3,r3,#1
        add r6,r4,r3,lsl #3
        ldrb r2,[r6,#5]
        and r2,r2,#63
        sub r2,r2,#1
        cmp r2,#31
        bhs bad
        ldr r0,[r6]
        ldrb r1,[r0]
        cmp r1,#60
        bne bucket
        cmp r2,#0
        beq bad
        ldrb r1,[r0,#1]
        orr r1,r1,#128
      bucket:
        add r1,r1,#4
        ldrb r0,[r5,r1]
        strb r0,[r7,r3]
        add r0,r3,#1
        strb r0,[r5,r1]
        cmp r3,#0
        bne index
        str r4,[r5]
      lookup:
        ldrb r1,[r8]
        cmp r1,#60
        ldrbeq r1,[r8,#1]
        orreq r1,r1,#128
        add r1,r1,#4
        ldrb r6,[r5,r1]
        add r7,r5,#0x104
      try:
        subs r6,r6,#1
        blo none
        add r9,r4,r6,lsl #3
        ldrb r2,[r9,#5]
        and r2,r2,#63
        ldr r0,[r9]
        mov r1,r8
        bl 0x2001aec
        cmp r0,#0
        ldrbne r6,[r7,r6]
        bne try
        cmp r10,#0
        moveq r0,r6
        movne r0,r9
        pop {{r4-r10,pc}}
      none:
        sub r0,r10,#1
        pop {{r4-r10,pc}}
      bad:
        mov ip,r10
        mov r0,r8
        mov r1,#0
        pop {{r4-r10,lr}}
      fallback:
        cmp ip,#0
        pusheq {{r4-r6,lr}}
        beq 0x20424f8
        push {{r3-r7,lr}}
        b 0x2042560
    """
    # Cache only the fixed combat and alchemy music and overlay 0.
    # Preserve the SDK's own partial-sector buffer, its lock and all
    # accounting. Save only after the hardware transfer has finished.
    yield READ,SAVE,f"""
        push {{r0-r3,r7,lr}}
        bl {INDEX}
        cmp r0,#0
        beq miss
        ldrb r3,[r1]
        cmp r3,#1
        bne miss
        mov r1,r5
        bl {COPY}
        pop {{r0-r3,r7,lr}}
        ldr r0,[r4,#32]
        b 0x20d0c90
      miss:
        pop {{r0-r3,r7,lr}}
        lsr r0,r2,#8
        b 0x20d0c40
    """
    yield SAVE,INDEX,f"""
        push {{r0-r3,r7,lr}}
        ldr r2,[r4,#28]
        lsr r2,r2,#9
        lsl r2,r2,#9
        bl {INDEX}
        cmp r0,#0
        beq done
        mov r7,r1
        mov r1,r0
        mov r0,r5
        bl {COPY}
        mov r3,#1
        strb r3,[r7]
      done:
        pop {{r0-r3,r7,lr}}
        b {COPY+0x40}
    """
    src='lsr r2,r2,#9; mov r0,#0;'
    for lo,n in RUNS:
        src+=f'ldr r1,={lo//512};sub r3,r2,r1;ldr r1,={n};cmp r3,r1;blo hit;add r0,r0,r1;'
    yield INDEX,COPY,src+f"""
      no:
        mov r0,#0
        bx lr
      hit:
        ldr r1,=0x2400010
        ldr r1,[r1]
        cmp r1,#8
        bne no
        add r0,r0,r3
        ldr r1,={VALID}
        add r1,r1,r0
        ldr r2,={SECTORS}
        add r0,r2,r0,lsl #9
        bx lr
    """
    yield COPY,COPY+0x40,"""
        push {r4-r10}
        mov ip,#16
      loop:
        ldmia r0!,{r2-r9}
        stmia r1!,{r2-r9}
        subs ip,ip,#1
        bne loop
        pop {r4-r10}
        bx lr
    """
    yield COPY+0x40,FONT_MEM,"ldr r0,[r4,#32]; b 0x20d0c90"

    # The palette pool only inserts at the first free slot and resets
    # its allocation count together with its entire table. At most N slots
    # have been used after N allocations. Include a spare slot for insertion.
    # Skip a contiguous occupied prefix before entering the old first-fit loop.
    yield 0x27c4d00,0x27c4d80,"""
        ldr r10,[r4,#-16]
        cmp r10,#1024
        addlo r10,r10,#1
        movhs r10,#1024
        add r10,r4,r10,lsl #4
        mov r8,r4
      prefix:
        cmp r8,r10
        bhs 0x23d525c
        ldr r2,[r8,#8]
        cmp r2,#0
        beq 0x23d525c
        ldr r1,[r8,#4]
        cmp r1,r7
        bne 0x23d525c
        add r7,r7,r2
        add r7,r7,#15
        bic r7,r7,#15
        add r8,r8,#16
        b prefix
    """
    yield 0x27c4d80,0x27c4dc0,"""
        ldr r4,[r2,#-16]
        cmp r4,#1024
        movhs r4,#1024
        cmp r4,#0
        beq 0x23d5760
        add r4,r2,r4,lsl #4
        b 0x23d5718
    """

    # FS_GetPath on the battle archive repeatedly enumerates all earlier
    # directories for each asset. Only accelerate this immutable in-memory
    # NARC. Leave the native path formatter, file I/O and checks in place.
    yield 0x27c4e00,0x27c4e40,"""
        bl 0x27c4e80
        cmp r0,#0
        moveq r7,#0
        beq 0x20cb7d0
        ldrb sb,[r0,#2]
        ldrb r1,[r0,#3]
        str r1,[sp,#0x5c]
        b 0x20cb874
    """
    yield 0x27c4e40,0x27c4e80,"""
        bl 0x27c4e80
        cmp r0,#0
        ldrbne r1,[r0,#2]
        cmpne r1,sb
        bne original
        cmp r0,#0
        beq original
        ldrh r1,[r0]
        ldr r2,[sp]
        ldr r2,[r2,#0x34]
        add r1,r1,r2
        str r1,[sp,#0x2c]
        strh r6,[sp,#0x2a]
      original:
        add r3,sp,#0x4c
        b 0x20cb9e4
    """
    yield 0x27c4e80,0x27c5000,"""
        mov r0,#0
        cmp r6,#154
        bxhs lr
        ldr r1,[sl,#8]
        ldr r2,[r1]
        ldr r3,=0x637261
        cmp r2,r3
        bxne lr
        ldr r2,[r1,#0x30]
        cmp r2,#0x4d0
        ldreq r2,[r1,#0x38]
        cmpeq r2,#0xd80
        bxne lr
        ldr r2,[r1,#0x50]
        ldr r3,=0x20cbc28
        cmp r2,r3
        bxne lr
        ldr r2,[r1,#0x28]
        ldr r3,[r1,#0x34]
        add r2,r2,r3
        ldr r3,=0x2000000
        cmp r2,r3
        bxlo lr
        ldr r3,=0x27ff280
        cmp r2,r3
        bxhi lr
        ldr r3,[r2]
        cmp r3,#0x48
        ldreq r3,[r2,#4]
        cmpeq r3,#0x90000
        ldreq r3,[r2,#8]
        cmpeq r3,#0x380
        bxne lr
        ldr r0,=0x27c5000
        add r0,r0,r6,lsl #2
        ldrh ip,[r0]
        ldrb r3,[r2,ip]
        ldrb ip,[r0,#3]
        cmp r3,ip
        movne r0,#0
        bx lr
    """

def battle_offsets(r):
    data=r.getFileByName('data/bin/btarc.nsarc')
    assert data[:4]==b'NARC' and data[0x4ec:0x4f0]==b'BTNF' and data[0x1274:0x1278]==b'GMIF'
    table=data[0x4f4:0x1274]
    assert struct.unpack_from('<3I',table)==(72,0x90000,0x380)
    entries={}
    for d in range(9):
        p,idx,parent=struct.unpack_from('<IHH',table,d*8)
        while table[p]:
            length=table[p]
            if length&128:p+=3+(length&127)
            else:
                assert idx not in entries
                entries[idx]=struct.pack('<HBB',p,d,length)
                p+=1+length
                idx+=1
    assert set(entries)==set(range(154))
    return b''.join(entries[i] for i in range(154))

def speed_hooks():
    yield 0x20cb7cc,'mov r7,#0','b 0x27c4e00'
    yield 0x20cb9e0,'add r3,sp,#0x4c','b 0x27c4e40'
    yield 0x205ae94,'bl 0x27c2978','bl 0x205ac50'
    yield 0x2071d70,'push {r3,lr}',f'b {FIND}'
    yield 0x207215c,'push {r3-r5,lr}',f'b {SORT}'
    yield 0x20424f4,'push {r4-r6,lr}',f'b {ENTRY_IDX}'
    yield 0x204255c,'push {r3-r7,lr}',f'b {ENTRY_PTR}'
    yield 0x20d0c3c,'lsr r0,r2,#8',f'b {READ}'
    yield 0x20d0c8c,'ldr r0,[r4,#32]',f'b {SAVE}'

def edits(source):
    assert sha(source)==V106 and sha(original())==ORIGINAL_SHA
    changes=[]
    with source.open('rb') as f:
        r=Reader(f)
        pos,block=resident(f,r)
        def put(at,old,new):
            assert fetch(f,at,len(old))==old and old!=new and len(new)==len(old)>0,hex(at)
            changes.append((at,len(old),new))
        def hook(start,a,old,new):
            put(start+a,asm(old,a),asm(new,a))
        assert not any(block[JOURNAL-BASE:0x27c5300-BASE])
        for a,end,code in routines():
            data=asm(code+'; .ltorg',a)
            assert a+len(data)<=end,(hex(a),len(data),end-a)
            put(pos+a-BASE,bytes(len(data)),data)
        lookup=battle_offsets(r)
        put(pos+0x27c5000-BASE,bytes(len(lookup)),lookup)
        rel=U(r.head,32)-0x2000000
        for site,old,new in speed_hooks():hook(rel,site,old,new)
        from party6_palette_pool import compiled as palette_code
        pool=dict(palette_code())
        armstart=U(r.head,32)
        arm=fetch(f,armstart,U(r.head,44))
        for addr,delta,end in [(0x23d5200,0x58,0x27c4d00),(0x23d5700,0x14,0x27c4d80)]:
            data=pool[addr]
            if addr==0x23d5200:
                # The two extra v92 job palettes already occupy this tail.
                assert U(data,0x144)==0x3fe0
                data=data[:0x144]+pack32(0x3fa0)+data[0x148:]
            assert arm.count(data)==1
            put(armstart+arm.index(data)+delta,data[delta:delta+4],asm(f'b {end}',addr+delta))
        # Reuse the original journal renderer, including its palette checks
        # and validated party count, from the first visible frame.
        hook(pos-BASE,0x27c29ac,'cmp r0,#3','cmp r0,#2')
        # Language-dependent X (206 FR, 211 EN). Y is common to both.
        hook(pos-BASE,0x27c29b0,'ldreq r0,[r5,#0x14]','ldreq r0,[r5,#0x18]')
        hook(pos-BASE,0x27c29b4,'cmpeq r0,#0x4000','cmpeq r0,#0x24000')
        ov=struct.unpack('<8I',fetch(f,U(r.head,0x50)+32*23,32))
        lo,hi=r.spans[ov[6]]
        assert hi-lo==ov[2]==ov[7]
        hook(lo-ov[1],0x21fb010,'bl 0x23d918c',f'bl {JOURNAL}')
        # Direct signed coordinate loads in the hot nearest-point loop.
        # Keep the existing fixed-point conversion and strict tie rule.
        a=0x20285bc
        data=asm("""
            add r1,r7,sb,lsl #4
            ldrsh r0,[r1,#8]
            ldrsh r2,[r1,#4]
            ldrsh r3,[r1,#6]
            subs r0,r0,r6,asr #16
            rsbmi r0,r0,#0
            subs r2,r2,r4,asr #16
            rsbmi r2,r2,#0
            subs r3,r3,r5,asr #16
            rsbmi r3,r3,#0
            add r0,r0,r2
            add r0,r0,r3
            b 0x2028604
        """,a)
        assert fetch(f,rel+a,4)==asm('add r1,r7,sb,lsl #4',a)
        put(rel+a,fetch(f,rel+a,len(data)),data)
    return sorted(changes)
