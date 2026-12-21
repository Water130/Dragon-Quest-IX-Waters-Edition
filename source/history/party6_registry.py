# Historical Water’s Edition patch source. See README.md in this directory.
"""Relocatable ARM prototype: six permanent identities plus a separate guest.

NOT installed in a ROM. Object creation, rendering, save integration and UI
hooks still need implementing. This module prevents the prototype from treating
the native four-byte order array as spare storage or stealing the guest role.

128-byte registry: header (16), seven records (16 each).
Record: u16 object ID (FFFF absent), u8 active/fallen/guest flags, u8 save-record
index (FF for guest), twelve reserved zero bytes. Physical object IDs are supplied
by the caller: logical positions never presume that game objects 4/5 are free.
"""
from build_mod import asm

SIZE=128
SLOTS=7
ACTIVE=1
FALLEN=2
GUEST=4


def compile_core(base):
    code=bytearray(); entry={}
    def add(name,source):
        entry[name]=base+len(code)
        code.extend(asm(source,entry[name]))
    add('init','''
        mov r1,#0
        mov r2,#128
      clear:
        subs r2,r2,#4
        str r1,[r0,r2]
        bne clear
        ldr r1,magic
        str r1,[r0]
        mov r1,#1
        str r1,[r0,#4]
        add r1,r0,#16
        mov r2,#7
        mvn r3,#0
      absent:
        strh r3,[r1]
        strb r3,[r1,#3]
        add r1,r1,#16
        subs r2,r2,#1
        bne absent
        mov r1,#4
        strb r1,[r0,#114]
        bx lr
      magic: .word 0x36505144
    ''')
    # bind(state, logical slot, physical object ID, saved record ID) -> bool.
    # Rebinding the same logical slot is allowed; stealing another slot is not.
    add('bind','''
        cmp r1,#7
        movhs r0,#0
        bxhs lr
        cmp r2,#233
        movhs r0,#0
        bxhs lr
        cmp r1,#6
        beq guest_record
        cmp r3,#13
        movhs r0,#0
        bxhs lr
        b valid_record
      guest_record:
        cmp r3,#255
        movne r0,#0
        bxne lr
      valid_record:
        push {r4,r5,r6,lr}
        mov r4,#0
        add r5,r0,#16
      duplicates:
        cmp r4,r1
        beq next
        ldrb r6,[r5,#2]
        tst r6,#1
        beq next
        ldrh r6,[r5]
        cmp r6,r2
        beq fail
        cmp r1,#6
        beq next
        ldrb r6,[r5,#3]
        cmp r6,r3
        beq fail
      next:
        add r5,r5,#16
        add r4,r4,#1
        cmp r4,#7
        blo duplicates
        add r5,r0,#16
        add r5,r5,r1,lsl #4
        strh r2,[r5]
        strb r3,[r5,#3]
        mov r6,#1
        cmp r1,#6
        orreq r6,r6,#4
        strb r6,[r5,#2]
        mov r0,#1
        pop {r4,r5,r6,pc}
      fail:
        mov r0,#0
        pop {r4,r5,r6,pc}
    ''')
    add('unbind','''
        cmp r1,#7
        movhs r0,#0
        bxhs lr
        add r0,r0,#16
        add r0,r0,r1,lsl #4
        mov r2,#0
        str r2,[r0,#4]
        str r2,[r0,#8]
        str r2,[r0,#12]
        cmp r1,#6
        moveq r2,#4
        strb r2,[r0,#2]
        mvn r2,#0
        strh r2,[r0]
        strb r2,[r0,#3]
        mov r0,#1
        bx lr
    ''')
    # set_fallen(state, logical slot, bool) keeps identity and guest flag.
    add('set_fallen','''
        cmp r1,#7
        movhs r0,#0
        bxhs lr
        add r0,r0,#16
        add r0,r0,r1,lsl #4
        ldrb r3,[r0,#2]
        tst r3,#1
        moveq r0,#0
        bxeq lr
        bic r3,r3,#2
        cmp r2,#0
        orrne r3,r3,#2
        strb r3,[r0,#2]
        mov r0,#1
        bx lr
    ''')
    # project(state, output[7], include_guest, living_only) -> count.
    # Stable logical order, living first; native four-byte list is untouched.
    add('project','''
        push {r4,r5,r6,r7,r8,r9,r10,lr}
        mov r4,r0
        mov r5,r1
        cmp r2,#0
        mov r6,#6
        movne r6,#7
        mov r7,r3
        mov r8,#0
        mov r9,#0
        mvn r0,#0
        mov r1,#0
      empty:
        strb r0,[r5,r1]
        add r1,r1,#1
        cmp r1,#7
        blo empty
      pass:
        mov r10,#0
      scan:
        add r0,r4,#16
        add r0,r0,r10,lsl #4
        ldrb r1,[r0,#2]
        tst r1,#1
        beq skip
        and r1,r1,#2
        cmp r1,r9
        bne skip
        ldrh r1,[r0]
        strb r1,[r5,r8]
        add r8,r8,#1
      skip:
        add r10,r10,#1
        cmp r10,r6
        blo scan
        cmp r9,#2
        beq done
        cmp r7,#0
        bne done
        mov r9,#2
        b pass
      done:
        mov r0,r8
        pop {r4,r5,r6,r7,r8,r9,r10,pc}
    ''')
    return bytes(code),entry
