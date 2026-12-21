# Historical Water’s Edition patch source. See README.md in this directory.
"""Journal preview. Keep the existing five native widgets per character.
The preview reads the validated load buffer only. No live actor is needed."""
from build_mod import asm
import struct
def journal93(s):
    a=0x216bca0
    src="""
        mov r5,#0
        mov r6,#0
        cmp r4,#0
        beq done
    loop:
        add r8,r5,r5,lsl #1
        add r6,r6,#19
    """
    for col,x in (('r8,#0x70',5),('r8,#0x71',55),('r8,#0x72',95),('r5,#0x47',135),('r5,#0x88',175)):
        src+=f"""
        ldr r0,=999
        str r0,[sp]
        mov r0,#{x}
        str r0,[sp,#4]
        str r6,[sp,#8]
        mov r0,#10
        str r0,[sp,#12]
        mov r0,#1
        str r0,[sp,#16]
        mov r0,r9
        add r1,{col}
        mov r2,#2
        mov r3,#0xd3
        bl 0x216afb0
        """
    src+="""
        sub r6,r6,#7
        cmp r5,#0
        bne next
        cmp r4,#2
        addeq r6,r6,#2
        cmp r4,#3
        addeq r6,r6,#1
    next:
        add r5,r5,#1
        cmp r5,r4
        blo loop
    done:
        b 0x216bf7c
        .ltorg"""
    data=asm(src,a)
    assert a+len(data)<=0x216be18,len(data)
    yield a,data
    # Stable decimal strings for two levels per row in the preview.
    # Three bytes suffice for 0..99 plus a terminating zero.
    a=0x216c21c
    src="""
        mov r8,#0
        mov r10,#0
        ldr r0,=0x2146340
        ldr r1,=0x6f78
        add r2,r0,r1
        ldr r1,[r2]
        ldr r3,=0x57395144
        cmp r1,r3
        bne vanilla
        ldr r1,[r2,#4]
        ldr r3,=0x31565336
        cmp r1,r3
        bne vanilla
        ldrb r1,[r2,#15]
        cmp r1,#1
        bne vanilla
        ldrb r1,[r2,#14]
        cmp r1,r4
        bne vanilla
        add r1,r2,r6
        ldrb r1,[r1,#8]
        cmp r1,#233
        addeq r0,r2,#32
        beq check
        cmp r1,#234
        addeq r0,r2,#0x26c
        beq check
        cmp r1,#4
        bhs absent
        mov r1,#0
        mov r3,#0
      count:
        cmp r3,r6
        bhs native
        add r8,r2,r3
        ldrb r8,[r8,#8]
        cmp r8,#4
        addlo r1,r1,#1
        add r3,r3,#1
        b count
      vanilla:
        mov r1,r6
        cmp r1,#4
        bhs absent
      native:
        mov r8,#0
        mov r3,#0x23c
        mla r0,r1,r3,r0
      check:
        ldr r1,[r0,#0x50]
        mov r3,#52
        mla r2,r6,r3,r7
        ldrb r3,[r2,#48]
        cmp r3,r1
        bne absent
        add r3,r0,r1
        ldrb r3,[r3,#2]
        ldrh r2,[r2,#50]
        cmp r3,r2
        bne absent
        ldrh r2,[r0,#0x56]
        ldr r3,=0x79d0
        sub r2,r2,r3
        cmp r2,r1
        beq absent
        sub r3,r2,#1
        cmp r3,#12
        bhs absent
        add r0,r0,r2
        ldrb r10,[r0,#2]
        sub r3,r10,#1
        cmp r3,#99
        movhs r10,#0
        addlo r8,r2,#6
      absent:
        b 0x216be18
        .ltorg"""
    data=asm(src,a)
    assert a+len(data)<=0x216c34c,len(data)
    yield a,data
    # Remaining code fits inside the old, replaced layout function.
    a=0x216be18
    yield a,asm(f"""
        mov r0,r9
        mov r1,r6
        mov r2,#52
        mla r2,r6,r2,r7
        cmp r8,#6
        subhi r8,r8,#6
        movls r8,#0
        orr r3,r10,r8,lsl #16
        bl {s['row93']}
        b 0x216c34c
    """,a)
