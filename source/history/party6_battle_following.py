# Historical Water’s Edition patch source. See README.md in this directory.
"""Keep a faster ally from walking through a moving ally ahead of it.

The native grid reserves destinations, but does not regulate following speed
along its interpolated paths. Preview one native step before committing it.
Only a closing follower waits; the leading actor retains its native motion.
Native flag 4 also permits ambient circling outside the reserved grid cell.
A walking actor waits for that moving obstacle instead of crossing its body.
This does not replace the grid planner or claim to solve every mesh collision.
Storage belongs to the battle bundle and is discarded on native field return.
"""
from build_mod import asm

PREVIEW=0
AMBIENT=0xa0
CHECK=0x100
CACHE=0x600
COUNTERS=CACHE+7*32
HOOK=0x204924c
AMBIENT_HOOK=0x20499a8

def compiled(base):
    # 56 bytes of registers + 8 bytes of flags/alignment + 16 scratch bytes.
    # The original point array sp+70 is therefore at sp+C0 here.
    preview=asm(f'''
        push {{r0-r12,lr}}; mrs r0,cpsr; push {{r0,r1}}; sub sp,sp,#16;
        cmp r9,#4; add r1,sp,#0xc0; ble endpoint;
        mov r0,sp; mov r2,r6; bl 0x21ee488; b check;
      endpoint:
        mov r0,#12; mla r1,r11,r0,r1;
        ldm r1,{{r0-r2}}; stm sp,{{r0-r2}};
      check:
        mov r0,r10; mov r1,sp; mov r2,#0; bl {base+CHECK}; cmp r0,#0; bne wait;
        add sp,sp,#16; pop {{r0,r1}}; msr cpsr_f,r0; pop {{r0-r12,lr}};
        str r3,[r4,#0x38]; b {HOOK+4};
      wait:
        add sp,sp,#16; pop {{r0,r1}}; msr cpsr_f,r0; pop {{r0-r12,lr}};
        b 0x2049370; .ltorg
    ''',base)
    assert len(preview)<=AMBIENT
    ambient=asm(f'''
        push {{r0-r12,lr}}; mrs r0,cpsr; push {{r0,r1}};
        ldr r0,[sp,#8]; sub r0,r0,#0x44; ldr r1,[sp,#12]; mov r2,#1;
        bl {base+CHECK}; cmp r0,#0; bne wait;
        pop {{r0,r1}}; msr cpsr_f,r0; pop {{r0-r12,lr}}; b 0x2013b64;
      wait:
        pop {{r0,r1}}; msr cpsr_f,r0; pop {{r0-r12,lr}}; bx lr;
    ''',base+AMBIENT)
    assert len(ambient)<=CHECK-AMBIENT
    check=asm(f'''
        push {{r4-r11,lr}}; sub sp,sp,#4; str r2,[sp]; mov r4,r0; mov r5,r1;
        ldrh r0,[r4,#4]; cmp r0,#4; blo index;
        cmp r0,#233; moveq r0,#4; beq index;
        cmp r0,#234; moveq r0,#5; beq index;
        cmp r0,#206; moveq r0,#6; bne allow;
      index:
        ldr r6,={base+CACHE}; add r6,r6,r0,lsl #5;
        ldr r1,[r4,#0x13c]; cmp r1,#0; beq allow;
        ldr r1,[r1,#0x20]; tst r1,#2; beq moving;
        mov r0,#0; str r0,[r6]; b allow;
      moving:
        ldr r1,[r4,#0x44]; ldr r2,[r4,#0x4c]; ldr r0,[r6]; cmp r0,r4;
        bne new_actor;
        ldr r3,[r6,#4]; sub r3,r1,r3; ldr r0,[r6,#8]; sub r0,r2,r0;
        orrs ip,r3,r0; beq cached;
        cmp r3,#0x1000; bgt new_actor; cmn r3,#0x1000; blt new_actor;
        cmp r0,#0x1000; bgt new_actor; cmn r0,#0x1000; blt new_actor;
        str r3,[r6,#12]; str r0,[r6,#16]; b cached;
      new_actor:
        mov r0,#0; str r0,[r6,#12]; str r0,[r6,#16];
      cached:
        str r4,[r6]; str r1,[r6,#4]; str r2,[r6,#8];
        mov r7,#0; ldr r11,={base+CACHE};
      loop:
        ldr r0,=0x200f3a0; ldr r0,[r0]; add r0,r0,#8;
        cmp r7,#4; ldrlo r8,[r0,r7,lsl #2]; blo actor;
        cmp r7,#6; ldreq r8,[r0,#824]; beq actor;
        ldr r0,=0x23dfa60; sub r1,r7,#4; ldr r8,[r0,r1,lsl #2];
      actor:
        cmp r8,#0; cmpne r8,r4; beq next;
        ldr r0,[r8,#0x13c]; cmp r0,#0; beq next;
        ldr r0,[r0,#0x20]; tst r0,#2; bne next;
        ldr r1,[sp]; cmp r1,#1; beq distance;
        tst r0,#0x14; beq next;
      distance:
        ldr r0,[r5]; ldr r1,[r8,#0x44]; sub r9,r0,r1; mov r9,r9,asr #4;
        ldr r0,[r5,#8]; ldr r1,[r8,#0x4c]; sub r10,r0,r1; mov r10,r10,asr #4;
        cmp r9,#320; bgt next; cmn r9,#320; blt next;
        cmp r10,#320; bgt next; cmn r10,#320; blt next;
        mul r0,r9,r9; mla r0,r10,r10,r0; cmp r0,#102400; bhs next;
        ldr r1,[r4,#0x44]; ldr r2,[r8,#0x44]; sub r9,r1,r2;
        ldr r1,[r4,#0x4c]; ldr r2,[r8,#0x4c]; sub r10,r1,r2;
        mov r9,r9,asr #4; mov r10,r10,asr #4;
        mul r1,r9,r9; mla r1,r10,r10,r1; cmp r0,r1; bhs next;
        ldr r0,[sp]; cmp r0,#1; beq defer;
        ldr r0,[r8,#0x13c]; ldr r0,[r0,#0x20]; tst r0,#4; bne defer;
        ldr r0,[r11]; cmp r0,r8; bne next;
        ldr r0,[r8,#0x44]; ldr r1,[r11,#4]; sub r0,r0,r1;
        ldr r2,[r8,#0x4c]; ldr r1,[r11,#8]; sub r2,r2,r1;
        orrs r1,r0,r2; ldreq r0,[r11,#12]; ldreq r2,[r11,#16];
        cmp r0,#0x1000; bgt next; cmn r0,#0x1000; blt next;
        cmp r2,#0x1000; bgt next; cmn r2,#0x1000; blt next;
        mul r1,r9,r0; mla r1,r10,r2,r1; cmp r1,#0; bge next;
        ldr r1,[r5]; ldr r3,[r4,#0x44]; sub r1,r1,r3; mov r1,r1,asr #4;
        ldr r3,[r5,#8]; ldr ip,[r4,#0x4c]; sub r3,r3,ip; mov r3,r3,asr #4;
        mul r1,r0,r1; mla r1,r2,r3,r1; cmp r1,#0; ble next;
      defer:
        ldr r1,={base+COUNTERS}; ldr r0,[r1]; add r0,r0,#1; str r0,[r1];
        mov r0,#1; b done;
      next:
        add r7,r7,#1; add r11,r11,#32; cmp r7,#7; blo loop;
      allow:
        mov r0,#0;
      done:
        add sp,sp,#4; pop {{r4-r11,pc}}; .ltorg
    ''',base+CHECK)
    assert len(check)<=CACHE-CHECK,len(check)
    return [(base,preview),(base+AMBIENT,ambient),(base+CHECK,check)]

def patches(base):
    return [(HOOK,asm(f'b {base}',HOOK),asm('str r3,[r4,#0x38]',HOOK)),
            (AMBIENT_HOOK,asm(f'bl {base+AMBIENT}',AMBIENT_HOOK),asm('bl 0x2013b64',AMBIENT_HOOK))]

def data(base):return [(base+CACHE,bytes(7*32+4))]
