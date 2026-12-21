# Historical Water’s Edition patch source. See README.md in this directory.
"""Menu-only rendering. Never inject tags into spell names used by the game."""
import struct,json
from build_mod import ROOT,asm
from glyphs67 import icons,SPELLS,GROUPS
from build_v64 import hkey
MENU=0x27902a0
STATUS=0x2790630
PAINT=0x2790940
HASH=0x2791200
ART=0x27af400
LOOK=MENU+0xf0
GRAY=PAINT+0x150
JOBS={15:1,16:2,17:3,18:4,19:5,20:6,21:7,22:8,23:9,24:11,25:12,26:10}
def labels():
    L=json.loads((ROOT/'analysis/skill_text/localized.json').read_text('utf8'))
    names={}
    def add(s,icon):
        raw=s.encode().lower()
        assert 1<=len(raw)<80 and 0<=icon<12+len(SPELLS)
        key=hkey(raw)
        assert names.setdefault(key,(raw,icon))==(raw,icon),(s,icon,names[key])
    for lang in ['fr','en']:
        spells=L[f'str_sta_{lang}.bin']
        assert set(GROUPS)==set(range(63,128))-{124}
        for index,family in GROUPS.items():
            add(spells[str(index)],12+list(SPELLS).index(family))
        n=0
        for index,entry in L[f'sklname_{lang}.bin'].items():
            if entry['tree'] not in JOBS or not entry['ability']:continue
            add(L[f'sta_skl_{lang}.bin'][index],JOBS[entry['tree']]-1)
            n+=1
        assert n==65
    return names
def actions(put,empty,blob):
    art=icons()
    assert len(art)==50*(12+len(SPELLS)) and ART+len(art)<0x27afffc
    empty(ART,art)
    names=labels()
    order=sorted(names)
    data=b''.join(struct.pack('<I',z) for z in order)+bytes(names[z][1] for z in order)
    assert HASH+len(data)<=0x2791800
    empty(HASH,data)
    def hook(a,old,new):put(a,asm(old,a),asm(new,a))
    # Preserve the weapons already embedded in battle text (ICN tag).
    # Caller's palette argument is still available on the original stack.
    hook(0x2790000,'push {r4-r11,lr}',f'b {MENU}')
    entry=asm(f'''
        cmp r2,#12; bne no
        ldrb ip,[r1,#1]; cmp ip,#78; bne no
        ldrh ip,[r0,#0xa8]; cmp ip,#16; bne no
        push {{r0-r6,lr}}
        ldrh r4,[r0,#0xaa]; ldr r5,=0x23d9ffc; ldr r5,[r5]
        cmp r5,#0; cmpeq r4,#9; beq begin
        cmp r5,#2; cmpeq r4,#16; bne restore
      begin:
        add r1,r1,#3
        mov r4,#4
      tag:
        ldrb r5,[r1],#1
        cmp r5,#62; beq next
        subs r4,r4,#1; bne tag; b restore
      next:
        ldrb r5,[r1]
        cmp r5,#60; bne match
        ldrb r5,[r1,#1]; cmp r5,#73; beq restore
        cmp r5,#80; moveq r4,#10; beq tag
      match:
        bl {LOOK}
        cmp r0,#0; blt restore
        mov r3,r0; ldr r0,[sp]; ldr r1,[sp,#8]; ldr r2,[sp,#12]
        sub r1,r1,#1; add r2,r2,#1
        ldr r4,[sp,#0x78]; and r4,r4,#15; str r4,[sp,#4]
        bl {PAINT}
        ldr r0,[sp,#8]; add r0,r0,#10
        add sp,sp,#16; pop {{r4-r6,pc}}
      restore:
        pop {{r0-r6,lr}}
      no:
        push {{r4-r11,lr}}; b 0x2790004
        .ltorg''',MENU)
    assert len(entry)<=LOOK-MENU
    empty(MENU,entry)
    # Bounded label hash, independent of order and active vocation.
    lookup=asm(f'''
        push {{r4-r8,lr}}
        ldr r2,=2166136261; ldr r3,=16777619; mov r4,#80
      char:
        ldrb r5,[r1],#1; cmp r5,#0; beq done
        cmp r5,#60; ldrbeq r6,[r1]; cmpeq r6,#47; beq done
        sub r6,r5,#65; cmp r6,#26; addlo r5,r5,#32
        eor r5,r5,r2; mul r2,r3,r5
        subs r4,r4,#1; bne char
        b none
      done:
        ldr r3,={HASH}; mov r4,#0; ldr r5,={len(order)}
      search:
        cmp r4,r5; bhs none
        add r6,r4,r5; lsr r6,r6,#1
        ldr r7,[r3,r6,lsl#2]; cmp r7,r2
        addlo r4,r6,#1; movhi r5,r6; bne search
        add r3,r3,r6; ldrb r0,[r3,#{4*len(order)}]
        pop {{r4-r8,pc}}
      none: mvn r0,#0; pop {{r4-r8,pc}}; .ltorg''',LOOK)
    assert LOOK+len(lookup)<0x2790600
    empty(LOOK,lookup)
    # Stats pages use direct labels and have a left margin per column.
    hook(0x2790800,'push {r4-r7,fp,lr}',f'b {STATUS}')
    status=asm(f'''
        cmp r3,#0; beq no
        ldrh ip,[r0,#0xa8]; cmp ip,#32; bne no
        ldrh ip,[r0,#0xaa]; cmp ip,#22; bne no
        ldr ip,=0x23d9ffc; ldr ip,[ip]; cmp ip,#4; bne no
        cmp r2,#21; blo no
        cmp r1,#15; cmpne r1,#125; cmpne r1,#18; cmpne r1,#145; bne no
        push {{r0-r6,lr}}
        mov r1,r3; bl {LOOK}; cmp r0,#0; blt finish
        mov r3,r0; ldr r0,[sp]; ldr r1,[sp,#4]; ldr r2,[sp,#8]
        sub r1,r1,#11; add r2,r2,#1
        mov r4,#15; str r4,[sp,#4]
        mov r5,r1; bl {PAINT}; add r0,r5,#11
        add sp,sp,#16; pop {{r4-r6,pc}}
      finish: pop {{r0-r6,lr}}
      no: push {{r4-r7,fp,lr}}; b 0x2790804; .ltorg''',STATUS)
    assert STATUS+len(status)<=0x2790800
    empty(STATUS,status)
    # Clone v64's bounded 10x10 rasterizer with its own artwork base.
    paint=bytearray(blob[0xd0c:0xe44])
    assert len(paint)==312 and paint[-8:-4]==asm('b 0x2790d54',0x2790e3c)
    assert paint[0xe8:0xec]==asm('add r5,fp,r4',PAINT+0xe8)
    paint[0xe8:0xec]=asm(f'b {GRAY}',PAINT+0xe8)
    paint[-4:]=struct.pack('<I',ART)
    empty(PAINT,paint)
    grey=asm(f'''ldr r5,[sp,#0x3c]; cmp r5,#3; moveq r3,#3
        add r5,fp,r4; b {PAINT+0xec}''',GRAY)
    empty(GRAY,grey)
    print('glyphs',len(art)//50,'keys',len(order),'jobs/spells 65/64 per language')
