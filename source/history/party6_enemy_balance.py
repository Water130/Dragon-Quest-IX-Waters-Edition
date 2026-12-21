# Historical Water’s Edition patch source. See README.md in this directory.
"""Enemy-only first balance pass, with the opening region kept vanilla.

No tables, rewards, player coefficients, saves or random draws are changed.
Code resides in overlay 0's existing partition, below overlay 17. Overlay 24
calls it only while the battle overlay 0 is resident.
"""
from build_mod import ROOT, asm

BASE = 0x02185000
END = BASE + 0x600
GATE = BASE
INIT = BASE + 0x100
AMOUNT = BASE + 0x200
HP_CALLS = (0x215eed0, 0x21618b8, 0x21619f4, 0x2161ff8, 0x216237c)
DAMAGE_CALL = 0x21e7b28


def compiled():
    code = []

    def emit(at, source, size):
        data = asm(source + '; .ltorg', at)
        assert len(data) <= size, (hex(at), len(data), size)
        code.append((at, data))

    # The last outdoor field is native, serialized live+566. It survives the
    # switch to a 30xxx battle stage. F01/20001 is Angel Falls; F02/20002 is
    # Western Stornway. Do not gate on story major >=3: the Stornway inn
    # already has events at 2.7. The requested rule is geographical.
    # Keep F01 vanilla also on a later return. No new flag or save migration.
    emit(GATE, '''
        push {r4,lr}; bl 0x0200f398; mov r4,r0;
        cmp r0,#0; beq off;
        ldr r1,[r0,#0x3ac]; bl 0x0200fd80; cmp r0,#0; beq off;
        ldr r0,[r0,#0x150]; cmp r0,#0; beq off;
        add r0,r0,#0x500; ldrh r0,[r0,#0x66];
        ldr r1,=20002; cmp r0,r1; blo off;
        ldr r1,=20099; cmp r0,r1; bhi off;
        mov r0,#1; pop {r4,pc};
      off: mov r0,#0; pop {r4,pc}
    ''', 0x100)
    # All five original callers initialize a monster status from pristine
    # parameters. Scale once after the native initialization (including RNG).
    # Preserve the initializer's original return value and every callee-save.
    emit(INIT, f'''
        push {{r4-r6,lr}}; mov r4,r0; bl 0x02089640; mov r5,r0;
        bl {GATE}; cmp r0,#0; beq done;
        ldrh r0,[r4,#4]; add r0,r0,r0,lsl #1; add r0,r0,#1; lsr r0,r0,#1;
        ldr r1,=65535; cmp r0,r1; movhi r0,r1;
        strh r0,[r4,#4]; strh r0,[r4];
      done: mov r0,r5; pop {{r4-r6,pc}}
    ''', 0x100)
    # Native final-damage inputs: r9=source ID, r11=target ID, r8=action.
    # Monsters occupy 192..199; guests (206) and extras (233/234) never qualify.
    # Invoke the displaced float->int conversion once before rounding our
    # rational factor, and leave the native action cap afterwards intact.
    emit(AMOUNT, f'''
        push {{r4-r6,lr}}; bl 0x0200c5fc; mov r4,r0;
        cmp r9,#192; blo done; cmp r9,#199; bhi done;
        cmp r4,#0; ble done;
        bl {GATE}; cmp r0,#0; beq done;
        ldr r0,[r8,#0x18]; mov r0,r0,lsr #5; and r0,r0,#127;
        cmp r0,#2; beq healing;
        cmp r0,#1; bne done;
        cmp r11,#4; blo party_target;
        cmp r11,#233; cmpne r11,#234; cmpne r11,#206; bne done;
      party_target:
        ldr r0,[r8,#0x14]; mov r0,r0,lsr #28;
        cmp r0,#3; cmpne r0,#4; bne single;
        ldr r0,[r8,#0x1c]; mov r0,r0,lsr #14; ands r0,r0,#31; beq done;
      single:
        add r0,r4,r4,lsl #2; add r0,r0,#2; lsr r4,r0,#2; b done;
      healing:
        cmp r11,#192; blo done; cmp r11,#199; bhi done;
        add r0,r4,r4,lsl #1; add r0,r0,#1; lsr r4,r0,#1;
      done: mov r0,r4; pop {{r4-r6,pc}}
    ''', 0x300)
    return code


def patches():
    return [(0, at, asm(f'bl {INIT}', at), asm('bl 0x02089640', at)) for at in HP_CALLS] + [
        (24, DAMAGE_CALL, asm(f'bl {AMOUNT}', DAMAGE_CALL), asm('bl 0x0200c5fc', DAMAGE_CALL))]
