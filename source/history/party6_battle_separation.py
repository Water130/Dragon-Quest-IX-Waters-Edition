# Historical Water’s Edition patch source. See README.md in this directory.
"""Candidate ally spacing at the native world-position copy boundary.

Native paths/actions retain their timing. An occupied square makes the new
position slide along its edge using the previous side, rather than crossing
the ally's body. Command-line poses are untouched. Owned and restored by the
battle bundle; native QA and animated mesh review remain separate evidence.
"""
from build_mod import asm

HOOK=0x2013b64
COUNTERS=0x600
RADIUS=0x1400

def compiled(base):
    code=asm(f'''
        push {{r0-r12,lr}}; mrs r2,cpsr; push {{r2,r3}}; sub sp,sp,#32;
        mov r4,r0; mov r5,r1; mov r6,#0;
        ldr r0,[sp,#92]; ldr r1,=0x2048dc8; cmp r0,r1; beq original;
        ldr r1,=0x2049df8; cmp r0,r1; beq original;
        ldr r1,=0x2049e80; cmp r0,r1; beq original;
        ldr r1,=0x2168d0c; cmp r0,r1; beq original;
        add r1,r1,#0x38; cmp r0,r1; beq original;
      identify:
        mov r0,r6; bl lookup; cmp r0,#0; beq identify_next;
        add r1,r0,#0x44; cmp r1,r4; beq found;
      identify_next:
        add r6,r6,#1; cmp r6,#7; blo identify; b original;
      found:
        mov r7,r0; ldr r0,[r7,#0x13c]; cmp r0,#0; beq original;
        ldr r0,[r0,#0x20]; tst r0,#2; bne original;
        ldr r0,[r4]; ldr r2,[r5]; sub r1,r2,r0;
        add r1,r1,#0x4000; cmp r1,#0x8000; bhi original;
        ldr r1,[r4,#8]; ldr r3,[r5,#8]; sub ip,r3,r1;
        add ip,ip,#0x4000; cmp ip,#0x8000; bhi original;
        stm sp,{{r0,r1,r2}}; ldr r0,[r5,#4]; str r0,[sp,#12];
        str r3,[sp,#16]; str r3,[sp,#20]; mov r8,#0;
      iteration:
        mov r6,#0; mov r9,#0;
      actor:
        mov r0,r6; bl lookup; cmp r0,#0; cmpne r0,r7; beq next;
        ldr r1,[r0,#0x13c]; cmp r1,#0; beq next;
        ldr r1,[r1,#0x20]; tst r1,#2; bne next;
        ldr r10,[r0,#0x44]; ldr r11,[r0,#0x4c];
        ldr r0,[sp,#8]; sub r0,r0,r10;
        ldr r1,[sp,#16]; sub r1,r1,r11;
        ldr r2,[sp]; sub r2,r2,r10; ldr r3,[sp,#4]; sub r3,r3,r11;
        cmp r2,#{RADIUS}; cmpge r0,#{RADIUS}; bge next;
        cmn r2,#{RADIUS}; cmnle r0,#{RADIUS}; ble next;
        cmp r3,#{RADIUS}; cmpge r1,#{RADIUS}; bge next;
        cmn r3,#{RADIUS}; cmnle r1,#{RADIUS}; ble next;
        orrs ip,r2,r3; moveq r2,r0; moveq r3,r1;
        cmp r2,#0; rsblt r0,r2,#0; movge r0,r2;
        cmp r3,#0; rsblt r1,r3,#0; movge r1,r3;
        cmp r0,r1; blt separate_z;
        cmp r2,#0; addge r0,r10,#{RADIUS}; sublt r0,r10,#{RADIUS};
        str r0,[sp,#8]; b separated;
      separate_z:
        cmp r3,#0; addge r0,r11,#{RADIUS}; sublt r0,r11,#{RADIUS};
        str r0,[sp,#16];
      separated:
        mov r9,#1; ldr r1,={base+COUNTERS}; ldr r0,[r1]; add r0,r0,#1; str r0,[r1];
      next:
        add r6,r6,#1; cmp r6,#7; blo actor;
        add r8,r8,#1; cmp r8,#4; bhs commit; cmp r9,#0; bne iteration;
      commit:
        add ip,sp,#8; ldm ip,{{r0,r1,r2,r3}}; stm r4,{{r0,r1,r2}};
        str r3,[sp,#44]; str r0,[sp,#48];
        add sp,sp,#32; pop {{r2,r3}}; msr cpsr_f,r2; pop {{r0-r12,pc}};
      original:
        add sp,sp,#32; pop {{r2,r3}}; msr cpsr_f,r2; pop {{r0-r12,lr}};
        ldr r2,[r1]; b {HOOK+4};
      lookup:
        ldr r1,=0x200f3a0; ldr r1,[r1]; add r1,r1,#8;
        cmp r0,#4; ldrlo r0,[r1,r0,lsl #2]; bxlo lr;
        cmp r0,#6; ldreq r0,[r1,#824]; bxeq lr;
        sub r0,r0,#4; ldr r1,=0x23dfa60; ldr r0,[r1,r0,lsl #2]; bx lr;
        .ltorg
    ''',base)
    assert len(code)<=COUNTERS,len(code)
    return [(base,code)]

def patches(base):return [(HOOK,asm(f'b {base}',HOOK),asm('ldr r2,[r1]',HOOK))]
def data(base):return [(base+COUNTERS,bytes(4))]
