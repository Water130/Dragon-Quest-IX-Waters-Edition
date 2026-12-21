# Historical Water’s Edition patch source. See README.md in this directory.
"""Private field-update extension; recruitment, saves and battle remain separate.

The ordered native list is still at most four. The fallback update visits two
external actors too; the seen array must accommodate their physical IDs.
Automatic NPC CE keeps the original update path after the permanent actors.
"""
from party6_runtime import BASE,asm
from party6_object_probe import IDS

ADVANCE=BASE+0x380
GUEST_PATH=BASE+0x3c0
REST_COUNT=BASE+0x400
REST_MEMBER=BASE+0x480
def compiled():
    return [(ADVANCE,asm(f'''
        cmp r9,#3
        moveq r9,#{IDS[0]}
        addne r9,r9,#1
        b 0x0218e86c
    ''',ADVANCE)),(GUEST_PATH,asm('''
        b 0x021c1fb8
    ''',GUEST_PATH)),(REST_COUNT,asm('''
        ldr r12,=0x023dbf00
        ldrb r3,[r12,#7]
        cmp r3,#1
        ldrbeq r5,[r12,#6]
        ldrbne r5,[r1,#0xf7c]
        moveq r1,r12
        addne r1,r1,#0xf00
        addne r1,r1,#0x78
        mov r12,#0
        add r3,sp,#0x10
      copy_order:
        cmp r12,r5
        bhs copied
        ldrb r2,[r1,r12]
        strb r2,[r3,r12]
        add r12,r12,#1
        b copy_order
      copied:
        b 0x0218d324
        .ltorg
    ''',REST_COUNT)),(REST_MEMBER,asm('''
        add r12,sp,#0x10
        ldrb r8,[r12,r6]
        b 0x0218d360
    ''',REST_MEMBER))]

def patches():
    values=[(0x0218e678,'sub sp,sp,#0x3b0','sub sp,sp,#0x10'),
            (0x0218e6ac,'mov r1,#0x3b0','mov r1,#0x10'),
            (0x0218e8bc,'add sp,sp,#0x3b0','add sp,sp,#0x10'),
            (0x0218e868,f'b {ADVANCE}','add r9,r9,#1'),
            (0x0218e86c,f'cmp r9,#{IDS[-1]+1}','cmp r9,#4'),
            # Attending fighters otherwise instantiate into actor 3 and erase
            # a permanent. Use the existing dedicated NPC allocator/model path
            # at every permanent-party size. A smaller party may subsequently
            # recruit into slot 3; that must never replace a story guest (or
            # vice versa after a map transfer). The native fighter initializer
            # at 021c2148 still receives the guest's unchanged record/flags.
            # Battle conversion remains to be expanded.
            (0x021c1f74,f'b {GUEST_PATH}','beq 0x021c1fb8'),
            # Snapshot the six IDs: the native writer reorders the living and
            # fallen after EACH member. Reading that changing list can skip a
            # living member when the first one was dead. Eight extra stack
            # bytes hold the stable list without disturbing the caller frame.
            (0x0218d2f4,'sub sp,sp,#0x18','sub sp,sp,#0x10'),
            (0x0218d4ac,'add sp,sp,#0x18','add sp,sp,#0x10'),
            (0x0218d320,f'b {REST_COUNT}','ldrb r5,[r1,#0xf7c]'),
            (0x0218d35c,f'b {REST_MEMBER}','ldrsb r8,[r0,#0x78]')]
    return [(a,asm(new,a),asm(old,a)) for a,new,old in values]
