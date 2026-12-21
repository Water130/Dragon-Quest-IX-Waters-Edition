# Historical Water’s Edition patch source. See README.md in this directory.
"""v5: HP +50%, other native enemy stats +20%, fixed spell bases +20%.

Per-slot base copies preserve bonuses through buffs/debuffs without modifying
shared monster records. All current monster charm/might/mending fields are zero;
spell bases therefore have a separate, explicit adaptation. Native accuracy,
resistances, rewards, RNG draws and guest/player coefficients are unchanged.
"""
from build_mod import ROOT, asm
import party6_enemy_balance as old

BASE=0x2186000
SCALE=BASE; MP=BASE+0x60; PACK=BASE+0xa0; COPY=BASE+0x140
BIND=BASE+0x280; INIT=BASE+0x300; FORM=BASE+0x400
STORE_A=BASE+0x500; STORE_B=BASE+0x580
MAGIC_GATE=BASE+0x600; MAGIC_FLOAT=BASE+0x700
FIELD_A=BASE+0x800; FIELD_B=BASE+0x880
CLONES=BASE+0xa00; END=CLONES+8*0x58


def compiled():
    code=[]
    def emit(at,source,size):
        data=asm(source+'; .ltorg',at)
        assert len(data)<=size,(hex(at),len(data),size)
        code.append((at,data))
    emit(SCALE,'''push {r4,lr}; mov r4,r1;
        add r0,r0,r0,lsl #1; lsl r0,r0,#1; add r0,r0,#2;
        mov r1,#5; bl 0x200cf44; cmp r0,r4; movhi r0,r4; pop {r4,pc}''',0x60)
    # Native monster MP >=255 means unlimited. Never turn a finite pool into
    # unlimited MP, nor turn the sentinel into an artificial finite amount.
    emit(MP,f'''cmp r0,#255; bxhs lr; mov r1,#254; b {SCALE}''',0x40)
    emit(PACK,f'''push {{r4-r8,lr}}; mov r4,r0; mov r5,#0; mov r6,#0;
        ldr r8,=1023;
      loop: mov r0,r4,lsr r6; and r0,r0,r8; mov r1,r8; bl {SCALE};
        orr r5,r5,r0,lsl r6; add r6,r6,#10; cmp r6,#30; blt loop;
        and r0,r4,#0xc0000000; orr r0,r0,r5; pop {{r4-r8,pc}}''',0xa0)
    emit(COPY,f'''push {{r4-r8,lr}}; mov r4,r1; mov r5,r0; mov r2,#0;
      copy: ldr r3,[r5,r2]; str r3,[r4,r2]; add r2,r2,#4; cmp r2,#0x58; blo copy;
        ldrh r0,[r4,#0x30]; add r0,r0,r0,lsl #1; add r0,r0,#1; lsr r0,r0,#1;
        ldr r7,=65535; cmp r0,r7; movhi r0,r7; strh r0,[r4,#0x30];
        ldrh r0,[r4,#0x32]; bl {MP}; strh r0,[r4,#0x32];
        mov r6,#0x34;
      stats: ldrh r0,[r4,r6]; mov r1,r7; bl {SCALE}; strh r0,[r4,r6];
        add r6,r6,#2; cmp r6,#0x38; bls stats;
        ldr r0,[r4,#0x3c]; bl {PACK}; str r0,[r4,#0x3c];
        mov r0,r4; pop {{r4-r8,pc}}''',0x140)
    emit(BIND,f'''push {{r4-r6,lr}}; mov r4,r0; mov r5,r1; mov r6,r2;
        cmp r6,#8; bhs native; bl {old.GATE}; cmp r0,#0; beq native;
        mov r1,#0x58; mul r2,r6,r1; ldr r1,={CLONES}; add r1,r1,r2;
        mov r0,r5; bl {COPY}; str r0,[r4,#0x134]; pop {{r4-r6,pc}};
      native: str r5,[r4,#0x134]; pop {{r4-r6,pc}}''',0x80)
    emit(INIT,f'''push {{r4-r8,lr}}; mov r4,r0; bl {old.INIT}; mov r5,r0;
        bl {old.GATE}; cmp r0,#0; beq done;
        ldrh r0,[r4,#6]; bl {MP}; strh r0,[r4,#6]; strh r0,[r4,#2];
        mov r6,#8; ldr r7,=65535;
      stats: ldrh r0,[r4,r6]; mov r1,r7; cmp r6,#12; ldreq r1,=999;
        bl {SCALE}; strh r0,[r4,r6]; add r6,r6,#2; cmp r6,#12; bls stats;
        ldr r0,[r4,#0x10]; bl {PACK}; str r0,[r4,#0x10];
      done: mov r0,r5; pop {{r4-r8,pc}}''',0x100)
    # Summon/transform paths overwrite HP/MP from actor+188/+18a after INIT.
    # Scale those fresh native rolls once, and rebind the new form's base data.
    emit(FORM,f'''push {{r4-r8,lr}}; mov r4,r0; mov r5,r1;
        bl 0x2048944; mov r6,r0; bl {old.GATE}; cmp r0,#0; beq done;
        add r7,r4,#0x100; ldrh r0,[r7,#0x88];
        add r0,r0,r0,lsl #1; add r0,r0,#1; lsr r0,r0,#1;
        ldr r1,=65535; cmp r0,r1; movhi r0,r1; strh r0,[r7,#0x88];
        ldrh r0,[r7,#0x8a]; bl {MP}; strh r0,[r7,#0x8a];
        ldr r0,[r4,#0x134]; ldr r1,={CLONES}; sub r0,r0,r1;
        cmp r0,#0x2c0; bhs done; mov r1,#0x58; bl 0x200cf44;
        mov r2,r0; mov r0,r4; add r1,r5,#0x2c; bl {BIND};
      done: mov r0,r6; pop {{r4-r8,pc}}''',0x100)
    for at,actor,slot,resume in ((STORE_A,'r5','r11',0x2161a1c),(STORE_B,'r7','r6',0x21623a4)):
        emit(at,f'''push {{r0-r3,ip,lr}}; mrs ip,cpsr; push {{ip,lr}};
            mov r1,r0; mov r0,{actor}; mov r2,{slot}; bl {BIND};
            pop {{ip,lr}}; msr cpsr_f,ip; pop {{r0-r3,ip,lr}}; b {resume}''',0x80)
    # Only the monster fixed-range branch reaches this site. Its former target
    # ID in r9 is dead after this branch; outer function restores the saved r9.
    emit(MAGIC_GATE,f'''push {{r0-r3,ip,lr}}; mov r9,#0;
        cmp r4,#192; blo done; cmp r4,#199; bhi done;
        ldr r0,[r8,#0x18]; lsr r0,r0,#5; and r0,r0,#127;
        cmp r0,#1; cmpne r0,#2; bne done;
        ldr r0,[r8,#0x10]; tst r0,#0xc000; bne eligible;
        ldr r0,[r8,#0x20]; lsl r0,r0,#12; lsr r0,r0,#22;
        cmp r0,#46; bne done;
      eligible: bl {old.GATE}; mov r9,r0;
      done: pop {{r0-r3,ip,lr}}; ldr r0,[r7]; b 0x21e8008''',0x100)
    emit(MAGIC_FLOAT,'''push {r4,lr}; bl 0x200c6b8;
        cmp r9,#0; beq done; ldr r1,=0x3f99999a; bl 0x200c7d4;
      done: pop {r4,pc}''',0x100)
    # Ordinary encounters construct battle actors from roaming field models,
    # assigning base stats in ARM9 rather than either overlay-0 store above.
    for at,slot in ((FIELD_A,'sub r6,r6,#192'),(FIELD_B,'mov r6,r5')):
        emit(at,f'''push {{r4-r6,lr}}; mov r4,r1; {slot};
            bl 0x2048598; mov r5,r0; mov r0,r4;
            ldr r1,[r4,#0x134]; mov r2,r6; bl {BIND};
            mov r0,r5; pop {{r4-r6,pc}}''',0x80)
    return code


def patches():
    p=[(0,a,asm(f'bl {INIT}',a),asm(f'bl {old.INIT}',a)) for a in old.HP_CALLS]
    p += [(24,old.DAMAGE_CALL,asm('bl 0x200c5fc',old.DAMAGE_CALL),asm(f'bl {old.AMOUNT}',old.DAMAGE_CALL))]
    p += [(0,a,asm(f'bl {FORM}',a),asm('bl 0x2048944',a)) for a in (0x216188c,0x2161a34,0x2162048,0x21623e0)]
    p += [(0,a,asm(f'bl {target}',a),asm('bl 0x2048598',a)) for a,target in ((0x2161d10,FIELD_A),(0x2166618,FIELD_B))]
    p += [(0,0x2161a18,asm(f'b {STORE_A}',0x2161a18),asm('str r0,[r5,#0x134]',0x2161a18)),
          (0,0x21623a0,asm(f'b {STORE_B}',0x21623a0),asm('str r0,[r7,#0x134]',0x21623a0)),
          (24,0x21e8004,asm(f'b {MAGIC_GATE}',0x21e8004),asm('ldr r0,[r7]',0x21e8004)),
          (24,0x21e8050,asm(f'bl {MAGIC_FLOAT}',0x21e8050),asm('bl 0x200c6b8',0x21e8050))]
    return p
