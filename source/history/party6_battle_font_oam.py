# Historical Water’s Edition patch source. See README.md in this directory.
"""Allocate only the native 32-pixel text sprites which contain glyphs.

Vanilla emits four sprites (128px) for every label, including three-pixel
names. Six summaries then exhaust the hardware's 128 OBJ slots. Keep native
font pixels, tiles and palette, omitting only wholly empty trailing sprites.
The battle bundle restores both native functions on leaving combat.
"""
from build_mod import asm

DRAW=0
RESERVE=0x200
WRAPS=0x300
PEAK=WRAPS+4

def compiled(base):
    draw=asm('''
        push {r3-r8,lr}; ldrsh r7,[r0,#0x22]; ldrb r8,[r0,#0x21];
        add r8,r8,#31; mov r8,r8,lsr #5; cmp r8,#4; movhi r8,#4;
        ldr r4,[sp,#28]; ldr r6,[sp,#32]; cmp r7,#0;
        movlt r0,#0; movlt r2,#0; poplt {r3-r8,pc};
        and r4,r4,#255; orr r5,r4,#0x4000; mov r0,#0;
        orr r5,r5,#0x80000000; mov r4,r6,lsl #28; mov ip,r2,lsl #30; b bound;
      sprite:
        mov r2,r3,lsl #23; orr r6,r5,r2,lsr #7; orr lr,r7,ip,lsr #20;
        add r2,r7,#2; mov r2,r2,lsl #16; str r6,[r1];
        orr lr,lr,r4,lsr #16; strh lr,[r1,#4]; add r1,r1,#8;
        add r3,r3,#32; mov r7,r2,asr #16; add r0,r0,#1;
      bound:
        cmp r0,r8; blt sprite; mov r2,r0; pop {r3-r8,pc};
    ''',base)
    assert len(draw)<=RESERVE
    reserve=asm(f'''
        push {{r0,r2,r3,ip}};
        ldrb r1,[r0,#0x21]; add r1,r1,#31; mov r1,r1,lsr #5;
        cmp r1,#4; movhi r1,#4; add r1,r1,lr; cmp r1,#128; bls ready;
        mov lr,#0; add r1,r4,#0x500; strh lr,[r1,#0x10];
        ldr r1,={base+WRAPS}; ldr r0,[r1]; add r0,r0,#1; str r0,[r1];
      ready:
        pop {{r0,r2,r3,ip}}; push {{r0,r2}};
        ldrb r2,[r0,#0x21]; add r2,r2,#31; mov r2,r2,lsr #5;
        cmp r2,#4; movhi r2,#4; add r2,r2,lr;
        ldr r1,={base+PEAK}; ldr r0,[r1]; cmp r2,r0; strhi r2,[r1];
        pop {{r0,r2}}; add r1,ip,lr,lsl #3; b 0x203c534; .ltorg
    ''',base+RESERVE)
    assert len(reserve)<=WRAPS-RESERVE
    return [(base,draw),(base+RESERVE,reserve)]

def patches(base):
    specs=[(0x203c06c,f'b {base}','push {r3-r7,lr}'),
           (0x203c530,f'b {base+RESERVE}','add r1,ip,lr,lsl #3'),
           (0x203c540,'add r1,r1,r2','add r1,r1,#4')]
    return [(a,asm(n,a),asm(o,a)) for a,n,o in specs]

def data(base):return [(base+WRAPS,bytes(8))]
