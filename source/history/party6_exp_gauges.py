# Historical Water’s Edition patch source. See README.md in this directory.
"""Read-only animated EXP presentation in the native reward window.

8 KiB resident reservation below the v9 palette page. Uses the window's
existing green palette index 5; no palette/VRAM allocation or gameplay write.
Thresholds are copied exactly from the authored level tables at build time.
"""
import json,struct
from build_mod import ROOT,asm
BASE=0x23d3000
SIZE=0x2000
INIT=BASE
ROW=BASE+0x200
TICK=BASE+0x480
ADVANCE=BASE+0x680
POSITION=BASE+0x880
TABLE=BASE+0x900
STATE=BASE+0x1c00
STRIDE=32
WIDTH=72

def compiled():
    out=[]
    def emit(at,s,limit):
        b=asm(s+'; .ltorg',at);assert len(b)<=limit,(hex(at),len(b),limit)
        out.append((at,b))
    emit(INIT,f'''
        push {{r4-r10,lr}}; mov r4,r0; ldr r5,={STATE};
        mov r1,#0; mov r2,#0x100; mov r0,r5; bl 0x02001aac;
        str r4,[r5]; mov r6,#0; ldrb r7,[r4,#0x14a]; cmp r7,#6; movhi r7,#6;
        str r7,[r5,#8]; add r5,r5,#0x20;
      loop:
        cmp r6,r7; bhs done;
        add r1,r4,#0x144; ldrb r1,[r1,r6]; mov r0,r4; bl 0x021d994c;
        cmp r0,#0; beq next;
        ldrb r1,[r0,#1]; cmp r1,#1; blo next; cmp r1,#12; bhi next;
        sub r1,r1,#1; mov r2,#396; mul r1,r2,r1;
        ldr r2,={TABLE}; add r8,r2,r1; str r8,[r5,#12];
        ldrb r9,[r0,#2]; cmp r9,#1; movlo r9,#1; cmp r9,#99; movhi r9,#99;
        str r9,[r5,#16]; ldr r10,[r0,#4];
        add r1,r4,r6,lsl #2; ldr r1,[r1,#0x12c];
        subs r0,r10,r1; movlo r0,#0; str r0,[r5]; str r0,[r5,#4]; str r10,[r5,#8];
        add r0,r1,#59; mov r1,#60; bl 0x0200cf44;
        cmp r0,#1; movlo r0,#1; str r0,[r5,#20];
        mov r0,r5; mov r1,#0; bl {ADVANCE};
      next:
        add r5,r5,#{STRIDE}; add r6,r6,#1; b loop;
      done: pop {{r4-r10,pc}}
    ''',0x200)
    # Native SDRC command: colour, x, y, width, height. Coordinates are local
    # to the window and do not alter the text cursor or font palette.
    emit(ROW,f'''
        push {{r4-r7,lr}}; sub sp,sp,#12; mov r4,r0; mov r5,r1;
        mov r6,#20; mul r6,r5,r6; add r6,r6,#22;
        mov r0,r4; mov r1,#3; mov r2,#84; mov r3,r6;
        mov r7,#74; str r7,[sp]; mov r7,#5; str r7,[sp,#4]; bl 0x02041bbc;
        mov r0,r4; mov r1,#1; mov r2,#85; add r3,r6,#1;
        mov r7,#{WIDTH}; str r7,[sp]; mov r7,#3; str r7,[sp,#4]; bl 0x02041bbc;
        ldr r0,={STATE+0x20}; add r0,r0,r5,lsl #5; ldr r7,[r0,#24];
        cmp r7,#0; beq done; cmp r7,#{WIDTH}; movhi r7,#{WIDTH};
        str r7,[sp]; mov r7,#3; str r7,[sp,#4];
        mov r0,r4; mov r1,#5; mov r2,#85; add r3,r6,#1; bl 0x02041bbc;
      done: add sp,sp,#12; pop {{r4-r7,pc}}
    ''',0x280)
    emit(TICK,f'''
        push {{r4-r8,lr}}; sub sp,sp,#8; mov r4,r0;
        ldr r5,={STATE}; ldr r0,[r5]; cmp r0,r4; bne done;
        ldrb r0,[r4,#0x11a]; cmp r0,#1; bne done;
        ldrb r0,[r4,#0x11c]; cmp r0,#2; bne done;
        ldr r0,[r5,#4]; add r0,r0,#1; str r0,[r5,#4];
        cmp r0,#20; blo done; tst r0,#1; bne done;
        mov r0,#1; str r0,[r5,#12];
        ldr r7,[r5,#8]; mov r6,#0; add r8,r5,#0x20;
      loop: cmp r6,r7; bhs redraw;
        mov r0,r8; mov r1,#1; bl {ADVANCE};
        cmp r0,#0; streq r0,[r5,#12];
        add r8,r8,#{STRIDE}; add r6,r6,#1; b loop;
      redraw:
        ldr r0,[r4,#4]; mov r1,#0; mov r2,#0x960; bl 0x02001aac;
        mov r0,r4; ldr r1,[r4,#4]; mov r2,r7; bl 0x021d9290;
        mov r0,#0; str r0,[sp]; add r0,r4,#0x20; mov r1,#0;
        ldr r2,[r4,#4]; mov r3,#1; bl 0x0205d5e0;
        ldr r0,[r5,#12]; cmp r0,#0; movne r0,#3; strbne r0,[r4,#0x11c];
      done: add sp,sp,#8; pop {{r4-r8,pc}}
    ''',0x200)
    # Pure state step, independently exercised under ARM emulation.
    # A level boundary is displayed full for six updates, then wraps. At 99
    # the bar stays full. XP/state is presentation only, never actor memory.
    emit(ADVANCE,f'''
        push {{r4-r9,lr}}; sub sp,sp,#4; mov r9,r1;
        mov r4,r0; ldr r5,[r4,#4]; ldr r6,[r4,#8];
        ldr r7,[r4,#12]; cmp r7,#0; moveq r0,#1; beq done; ldr r8,[r4,#16];
        cmp r1,#0; beq width;
        ldr r0,[r4,#28]; cmp r0,#0; beq increment;
        ldr r1,[r4,#24]; cmp r1,#{WIDTH}; blo full;
        sub r0,r0,#1; str r0,[r4,#28]; cmp r0,#0; bne full;
        add r8,r8,#1; str r8,[r4,#16]; mov r0,#0; str r0,[r4,#24]; b width;
      increment:
        cmp r8,#99; bhs full; cmp r5,r6; bhs width;
        ldr r0,[r4,#20]; add r5,r5,r0; cmp r5,r6; movhi r5,r6;
        ldr r0,[r7,r8,lsl #2]; cmp r5,r0; blo store;
        mov r5,r0; mov r0,#6; str r0,[r4,#28]; str r5,[r4,#4]; b full;
      store: str r5,[r4,#4];
      width:
        cmp r8,#99; bhs full;
        add r0,r7,r8,lsl #2; ldr r1,[r0]; ldr r2,[r0,#-4];
        subs r0,r5,r2; movlo r0,#0; sub r1,r1,r2;
        cmp r1,#0; beq full; mov r2,#{WIDTH}; mul r0,r2,r0;
        bl 0x0200cf44; cmp r0,#{WIDTH}; movhi r0,#{WIDTH}; b save;
      full: mov r0,#{WIDTH};
      save:
        mov r2,r0;
        cmp r9,#0; beq store_width;
        ldr r1,[r4,#24]; add r1,r1,#4; cmp r0,r1; movhi r0,r1;
      store_width: str r0,[r4,#24];
        cmp r0,r2; movne r0,#0; bne done;
        cmp r8,#99; movhs r0,#1; bhs done;
        cmp r5,r6; movlo r0,#0; blo done;
        ldr r0,[r4,#28]; cmp r0,#0; moveq r0,#1; movne r0,#0;
      done: add sp,sp,#4; pop {{r4-r9,pc}}
    ''',0x200)
    emit(POSITION,'''
        push {r0-r3,lr}; sub sp,sp,#4;
        mov r2,#20; mul r2,r6,r2; add r2,r2,#20;
        mov r0,r9; mov r1,#8; bl 0x02041aa0;
        add sp,sp,#4; pop {r0-r3,lr}; mov r0,r9; b 0x021d9464
    ''',0x80)
    return out

def image():
    b=bytearray(SIZE)
    for at,blob in compiled():b[at-BASE:at-BASE+len(blob)]=blob
    tables=json.loads((ROOT/'analysis/tables.json').read_text())
    for v in range(1,13):
        xp=[r['values'][0] for r in tables['level'+str(v)]['records'] if r['tag']==102]
        assert len(xp)==99 and xp[0]==0 and all(a<c for a,c in zip(xp,xp[1:]))
        struct.pack_into('<99I',b,TABLE-BASE+(v-1)*396,*xp)
    return bytes(b)
