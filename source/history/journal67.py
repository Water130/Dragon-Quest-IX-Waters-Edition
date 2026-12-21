# Historical Water’s Edition patch source. See README.md in this directory.
"""Show the validated save preview in six native journal rows. No save writes."""
import struct
from build_mod import asm
from party6_save_format import MAGIC
JOURNAL=0x2790e50
ROWS=JOURNAL+0x200
SIZES=JOURNAL+0x340
GATE=0x23da260
MARKER=0x27afffc
def journal(put,empty):
    # The vanilla preview has four 52-byte rows then time/location metadata.
    # Preserve the native GS object and build new rows in separate memory.
    # Header +88 is in the relocated verified load scratch space, directly
    # after its CRC. The first four records are already in display order.
    lo,hi=struct.unpack('<II',MAGIC)
    redirect=asm(f'''ldr r4,={MARKER}; ldr r4,[r4]; cmp r4,#0x64000000
        beq {JOURNAL}; ldrb r4,[r7,#0xd4]; b 0x216ba8c; .ltorg''',GATE)
    assert len(redirect)<=32
    empty(GATE,redirect)
    src=f'''
        push {{r5-r11,lr}}
        sub sp,sp,#0x30
        ldrb r4,[r7,#0xd4]
        ldr r0,=0x2146340
        ldr r1,=0x6f78
        add r6,r0,r1
        ldr r0,[r6]; ldr r1,={lo}; cmp r0,r1; bne old
        ldr r0,[r6,#4]; ldr r1,={hi}; cmp r0,r1; bne old
        ldrb r0,[r6,#15]; cmp r0,#1; bne old
        ldrb r8,[r6,#14]; cmp r8,#1; blo old; cmp r8,#6; bhi old
        ldrb r0,[r6,#16]; cmp r0,#0; beq old; cmp r0,#3; bhi old
        ldr r5,={ROWS}
        mov r9,#0
        mov r10,#0
        mov r11,#0
      loop:
        add r0,r6,r9
        ldrb r0,[r0,#8]
        cmp r0,#4
        bhs extra
        cmp r10,r4
        bhs old
        mov r2,#0x34
        mla r1,r10,r2,r7
        mov r0,r5
        bl 0x2001a40
        add r10,r10,#1
        b next
      extra:
        sub r0,r0,#233
        cmp r0,#1
        bhi old
        mov r1,#1
        tst r11,r1,lsl r0
        bne old
        orr r11,r11,r1,lsl r0
        cmp r0,#0
        addeq r1,r6,#0x20
        addne r1,r6,#0x26c
        ldr r0,[r1,#0x50]
        cmp r0,#1
        blo old
        cmp r0,#12
        bhi old
        strb r0,[r5,#0x30]
        add r2,r1,r0
        ldrb r0,[r2,#0xf]
        strb r0,[r5,#0x31]
        ldrb r0,[r2,#2]
        strh r0,[r5,#0x32]
        add r1,r1,#0x140
        str r1,[sp]
        mov r0,r5
        mov r1,#0x30
        bl 0x200f374
        ldr r0,[sp]
        mov r1,r5
        mov r2,#1
        bl 0x2042774
      next:
        add r9,r9,#1
        add r5,r5,#0x34
        cmp r9,r8
        blo loop
        ldrb r0,[r6,#16]; cmp r11,r0; bne old
        cmp r10,r4; bne old
        mov r4,r8
        add sp,sp,#0x30
        pop {{r5-r11,lr}}
        ldr r7,={ROWS}
        b 0x216ba8c
      old:
        add sp,sp,#0x30
        pop {{r5-r11,lr}}
        b 0x216ba8c
        .ltorg'''
    code=asm(src,JOURNAL)
    assert len(code)<=ROWS-JOURNAL
    empty(JOURNAL,code)
    empty(ROWS,bytes(6*52))
    empty(SIZES,struct.pack('<12h',16,8,14,10,13,11,12,12,10,14,9,15))
    def edit(at,old,new):put(at,asm(old,at),asm(new,at),4)
    edit(0x216ba88,'ldrb r4,[r7,#0xd4]',f'b {GATE}')
    # Keep footer access tied to the real GS, including on legacy banks.
    footer=GATE+32
    extra=asm('''bl 0x200f398; add r0,r0,#0x3e80; add r0,r0,#0x4000
        ldr r0,[r0,#0xd0]; b 0x216c35c''',footer)
    empty(footer,extra)
    edit(0x216c358,'ldr r0,[r7,#0xd0]',f'b {footer}')
    # Shift all participant IDs away from timer 0x44 and map 0x45/46.
    for at,k in [(0x216bccc,0x38),(0x216bd08,0x39),(0x216bd48,0x3a),(0x216bd60,0x3a)]:
        edit(at,f'mov r1,#{k}',f'mov r1,#{k+0x38}')
    for at,k in [(0x216be50,0x38),(0x216be88,0x39),(0x216bebc,0x3a),(0x216bed4,0x3a)]:
        edit(at,f'add r1,r8,#{k}',f'add r1,r8,#{k+0x38}')
    for at,k in [(0x216c1a4,0x38),(0x216c200,0x39)]:
        edit(at,f'add r1,fp,#{k}',f'add r1,fp,#{k+0x38}')
    edit(0x216c258,'add sl,r0,#0x39','add sl,r0,#0x71')
    edit(0x216bde0,'mov r1,#0x96','mov r1,#0x88')
    edit(0x216bf54,'add r1,r5,#0x96','add r1,r5,#0x88')
    edit(0x216c32c,'add r1,r6,#0x96','add r1,r6,#0x88')
    edit(0x216bf78,'subeq r6,r6,#1','subhs r6,r6,#1')
    edit(0x216c6ac,'cmp r4,#4','cmp r4,#6')
    # Table lookup falls back to original dimensions without the resource.
    table=GATE+56
    st=asm(f'''ldr r4,={MARKER}; ldr r4,[r4]; cmp r4,#0x64000000
        ldreq r4,={SIZES}; ldrne r4,=0x217017a; b 0x216c6bc; .ltorg''',table)
    assert table+len(st)<=GATE+100
    empty(table,st)
    edit(0x216c6b8,'ldr r4,[pc,#0x8c]',f'b {table}')
