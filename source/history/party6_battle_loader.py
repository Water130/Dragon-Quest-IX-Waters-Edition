# Historical Water’s Edition patch source. See README.md in this directory.
"""Resident owner for the candidate's file-backed battle addon (--battle)."""
from build_mod import asm
from party6_battle_bundle import MAGIC,NOMINAL
from party6_battle_entry_probe import BATTLE_PARTY

LOAD=0x23d6880
STATE=0x23d6a88
PATHS=0x23d6ab0
RELOCATE=0x23dad90
FREE=0x23dac60

def compiled(load_address=LOAD,all_guest_sizes=False,allocator=0x02012d98,all_party_sizes=False):
    from party6_world_hud import STATE as WORLD_STATE
    out=[]
    def emit(at,source,limit):
        b=asm(source+'; .ltorg',at);assert len(b)<=limit,(hex(at),len(b),limit)
        out.append((at,b))
    gate='tst r0,#0x3000; beq done;'
    if all_guest_sizes:
        from party6_battle_guest import STATE as GUEST_STATE
        gate=f'''tst r0,#0x3000; bne participating;
            ldr ip,={GUEST_STATE}; ldr ip,[ip,#12]; cmp ip,#1; bne done;
          participating:'''
    if all_party_sizes:
        gate='and ip,r0,#255; cmp ip,#1; blo done; cmp ip,#6; bhi done;'
    emit(load_address,f'''
        push {{r4-r8,lr}}; mov r8,r4; ldr r4,={STATE};
        ldr r0,[r4]; cmp r0,#0; bne done;
        ldr r0,={BATTLE_PARTY}; ldrh r0,[r0]; {gate}
        and r6,r0,#255;
        ldr r0,=0x02114e20; mov r1,#0x8000; bl {allocator};
        movs r5,r0; beq failed;
        str r5,[r4];
        bl 0x0200f398; bl 0x0200fb10;
        cmp r0,#2; ldr r0,={PATHS}; addeq r0,r0,#20;
        add r6,r6,#48; strb r6,[r0,#9];
        mov r1,r5; add r2,r4,#24; bl 0x020750a8;
        cmp r0,r5; bne release_failed;
        mov r0,r5; ldr r1,[r4,#24]; bl {RELOCATE};
        cmp r0,#1; bne release_failed;
        mov r0,r5; ldr r1,[r4,#24]; bl 0x020c8300;
        ldr ip,[r5,#16]; mov r0,r8; blx ip;
        cmp r0,#1; bne release_failed;
        mov r0,#2; str r0,[r4,#4]; ldr r0,[r4,#16]; add r0,r0,#1; str r0,[r4,#16];
        b done;
      release_failed:
        ldr r0,=0x02114e20; mov r1,r5; bl 0x02012db4;
        mov r0,#0; str r0,[r4];
      failed:
        mov r0,#1; str r0,[r4,#4]; ldr r0,[r4,#20]; add r0,r0,#1; str r0,[r4,#20];
      done:
        pop {{r4-r8,lr}}; mov r0,#1; b 0x02173584;
    ''',0x140 if all_guest_sizes else 0x108)
    # File is an authored ROM resource, but malformed offsets still fail
    # before any relocation writes. All entries are checked in the first pass.
    lo=int.from_bytes(MAGIC[:4],'little');hi=int.from_bytes(MAGIC[4:],'little')
    emit(RELOCATE,f'''
        push {{r4-r8,lr}}; mov r4,r0; mov r8,r1;
        cmp r8,#0x100; blo invalid; cmp r8,#0x8000; bhi invalid;
        ldr r0,[r4]; ldr r1,={lo}; cmp r0,r1; bne invalid;
        ldr r0,[r4,#4]; ldr r1,={hi}; cmp r0,r1; bne invalid;
        ldr r0,[r4,#48]; cmp r0,r8; bne invalid;
        ldr r5,[r4,#40]; ldr r6,[r4,#44];
        cmp r5,r8; bhi invalid; cmp r6,r8,lsr #2; bhi invalid;
        add r0,r5,r6,lsl #2; cmp r0,r8; bhi invalid;
        ldr r7,[r4,#8]; cmp r7,r5; bhi invalid;
        add r5,r4,r5; mov r2,#0;
      check:
        cmp r2,r6; bhs validated;
        ldr r0,[r5,r2,lsl #2]; mov r1,r0,lsr #30; cmp r1,#2; bhi invalid;
        bic r0,r0,#0xc0000000; tst r0,#3; bne invalid;
        cmp r0,r7; bhs invalid; add r2,r2,#1; b check;
      validated:
        ldr r7,[r4,#12]; sub r7,r4,r7; mov r2,#0;
      change:
        cmp r2,r6; bhs success;
        ldr r0,[r5,r2,lsl #2]; mov r1,r0,lsr #30;
        bic r0,r0,#0xc0000000; add r0,r4,r0; ldr r3,[r0];
        cmp r1,#0; addeq r3,r3,r7; beq store;
        mov r8,r3,lsr #24; bic r3,r3,#0xff000000;
        cmp r1,#1; subeq r3,r3,r7,asr #2; addne r3,r3,r7,asr #2;
        bic r3,r3,#0xff000000; orr r3,r3,r8,lsl #24;
      store:
        str r3,[r0]; add r2,r2,#1; b change;
      success:
        mov r0,#1; pop {{r4-r8,pc}};
      invalid:
        mov r0,#0; pop {{r4-r8,pc}};
    ''',0x170)
    emit(FREE,f'''
        push {{r0-r6,lr}}; bl 0x020d9180; str r0,[sp];
        ldr r4,={STATE}; ldr r5,[r4]; cmp r5,#0; beq done;
        ldr r0,[r4,#4]; cmp r0,#2; bne free;
        ldr ip,[r5,#52]; blx ip;
      free:
        ldr r0,=0x02114e20; mov r1,r5; bl 0x02012db4;
        str r5,[r4,#12]; mov r0,#0; str r0,[r4]; str r0,[r4,#8];
        mov r0,#3; str r0,[r4,#4];
      done:
        ldr r0,={WORLD_STATE}; mov r1,#0; str r1,[r0,#20];
        pop {{r0-r6,lr}}; b 0x02169740;
    ''',0xa0)
    out.append((STATE,bytes(32)))
    out.append((PATHS,b'water/btl6_en.bin\0'.ljust(20,b'\0')+b'water/btl6_fr.bin\0'.ljust(20,b'\0')))
    return out

def patches():
    return [('overlay0',0x2173578,asm(f'b {LOAD}',0x2173578),asm('mov r0,#1',0x2173578)),
            # UI destruction precedes the field-return actor reconstruction.
            # Keep the addon alive until the successful return epilogue;
            # 2169740 alone is also reached while waiting for async resources.
            ('overlay0',0x216973c,asm(f'b {FREE}',0x216973c),asm('bl 0x20d9180',0x216973c))]
