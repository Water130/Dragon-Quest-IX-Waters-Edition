# Historical Water’s Edition patch source. See README.md in this directory.
"""Experimental native resource extension. Does not yet extend the party list.

Persistent ARM9 autoload section; all extra arenas use the game's allocator.
Only a private candidate ROM receives these hooks. Never a count-only patch.
"""
import struct
from build_mod import asm

BASE = 0x023dc000
CODE_BASE = BASE # Fit within existing resident storage; preserve the root heap.
END = 0x023e0000
STATE = BASE + 0x1400
BLOCKS = [BASE + 0x1500, BASE + 0x1b00]
SAFES = [BASE + 0x2100, BASE + 0x2120]
DESCS = [BASE + 0x2200, BASE + 0x2280]
ARENA_SIZE = 0x116b0
ROOT_ALLOC = 0x02114e20
ENTRY = dict(init=BASE, deferred_init=BASE+8, ensure_ready=BASE+0x1d8,
             failure=BASE+0x1028, texture_failure=BASE+0x1030,
             destroy=BASE+0x600, init_tail=BASE+0x800,
             destroy_head=BASE+0x840, free_block=BASE+0x900,
             by_index=BASE+0xa00, remap=BASE+0xb00,
             normal=BASE+0xc00, light=BASE+0xc40,
             descriptor=BASE+0xc80,reset_index=BASE+0xd00)


def compile_runtime():
    payload = bytearray(END-CODE_BASE)
    occupied=[]
    def emit(name, source, maximum):
        address=ENTRY[name]
        code=asm(source,address)
        assert len(code)<=maximum,(name,len(code),maximum)
        payload[address-CODE_BASE:address-CODE_BASE+len(code)]=code
        occupied.append((name,address,len(code)))
    emit('init',f'''
        mov r1,#0
        b common
      deferred:
        mov r1,#1
      common:
        push {{r4-r11,lr}}
        sub sp,sp,#4
        mov r11,r1
        mov r10,r0
        ldr r4,={STATE}
        ldr r1,[r4,#4]
        cmp r1,#2
        beq done
        cmp r1,#4
        moveq r11,#2
        beq allocate
        str r0,[r4]
        mov r0,#1
        str r0,[r4,#4]
        mov r0,#0
        str r0,[r4,#8]
        add r0,r4,#0x80
        bl 0x020bb710
        add r0,r4,#0xa8
        bl 0x020bb920
        ldr r0,={DESCS[0]}
        mov r1,#0x4000
        mov r2,#0x600
        bl 0x0207de58
        ldr r0,={DESCS[1]}
        mov r1,#0x4000
        mov r2,#0x600
        bl 0x0207de58
        ldr r0,={DESCS[0]}
        ldr r1,[r0,#0x54]
        cmp r1,#0x4000
        bne {ENTRY['texture_failure']}
        ldr r1,[r0,#0x6c]
        cmp r1,#0x600
        bne {ENTRY['texture_failure']}
        ldr r0,={DESCS[1]}
        ldr r1,[r0,#0x54]
        cmp r1,#0x4000
        bne {ENTRY['texture_failure']}
        ldr r1,[r0,#0x6c]
        cmp r1,#0x600
        bne {ENTRY['texture_failure']}
        mov r0,#4
        str r0,[r4,#4]
        cmp r11,#1
        beq done
      allocate:
        @ Preserve the CURRENT map VRAM cursor when materializing later.
        add r0,r4,#0x40
        bl 0x020bb710
        add r0,r4,#0x68
        bl 0x020bb920
        ldr r5,={ROOT_ALLOC}
        mov r0,r5
        ldr r1,={ARENA_SIZE}
        bl 0x02012d98
        str r0,[r4,#0x10]
        cmp r0,#0
        beq {ENTRY['failure']}
        mov r0,r5
        ldr r1,={ARENA_SIZE}
        bl 0x02012d98
        str r0,[r4,#0x14]
        cmp r0,#0
        beq {ENTRY['failure']}
        mov r6,#0
      loop:
        ldr r7,={BLOCKS[0]}
        add r7,r7,r6,lsl #10
        add r7,r7,r6,lsl #9
        ldr r8,={SAFES[0]}
        add r8,r8,r6,lsl #5
        ldr r9,={DESCS[0]}
        add r9,r9,r6,lsl #7
        mov r0,r8
        bl 0x0203248c
        add r1,r4,#0x10
        ldr r1,[r1,r6,lsl #2]
        mov r0,r8
        ldr r2,={ARENA_SIZE}
        bl 0x02032500
        mov r0,r7
        bl 0x02054290
        mov r0,r7
        mov r1,r8
        mov r2,r9
        bl 0x020542c4
        add r0,r6,#4
        strh r0,[r7,#2]
        add r6,r6,#1
        str r6,[r4,#0xc]
        cmp r6,#2
        blo loop
        add r0,r4,#0x40
        bl 0x020bb750
        add r0,r4,#0x68
        bl 0x020bb93c
        mov r0,#2
        str r0,[r4,#4]
        ldr r0,[r4,#0x18]
        add r0,r0,#1
        str r0,[r4,#0x18]
      done:
        ldr r0,[r4,#4]
        add sp,sp,#4
        pop {{r4-r11,pc}}
        .ltorg
    ''',0x1d8)
    # Called with the validated owner in r0 and STATE in r2. Return phase in
    # r3 and Z=(phase == 2), preserving arguments and the caller's saved LR.
    emit('ensure_ready',f'''
        push {{r0-r2,lr}}
        ldr r3,[r2,#4]
        cmp r3,#4
        bne ready
        bl {ENTRY['init']}
        ldr r2,={STATE}
      ready:
        ldr r3,[r2,#4]
        cmp r3,#2
        pop {{r0-r2,pc}}
        .ltorg
    ''',0x28)
    emit('failure',f'''
        mov r6,#1
        b cleanup
      texture:
        mov r6,#2
      cleanup:
        tst r11,#2
        bne keep_reserved
        add r0,r4,#0x80
        bl 0x020bb750
        add r0,r4,#0xa8
        bl 0x020bb93c
      keep_reserved:
        str r6,[r4,#8]
        bl {ENTRY['destroy']}
        tst r11,#2
        strne r10,[r4]
        mov r0,#3
        movne r0,#4
        str r0,[r4,#4]
        ldr r0,[r4,#4]
        add sp,sp,#4
        pop {{r4-r11,pc}}
        .ltorg
    ''',0x58) # Verified gap between live_by_slot and set_object.
    emit('destroy',f'''
        push {{r4-r8,lr}}
        ldr r4,={STATE}
        mov r5,#0
      loop:
        ldr r0,[r4,#0xc]
        cmp r5,r0
        bhs no_subheaps
        ldr r0,={BLOCKS[0]}
        add r0,r0,r5,lsl #10
        add r0,r0,r5,lsl #9
        bl 0x020545c8
        ldr r0,={SAFES[0]}
        add r0,r0,r5,lsl #5
        bl 0x02032740
      no_subheaps:
        add r6,r4,#0x10
        ldr r1,[r6,r5,lsl #2]
        cmp r1,#0
        beq next
        ldr r0,={ROOT_ALLOC}
        bl 0x02012db4
        mov r0,#0
        str r0,[r6,r5,lsl #2]
      next:
        add r5,r5,#1
        cmp r5,#2
        blo loop
        mov r0,#0
        str r0,[r4,#4]
        str r0,[r4,#0xc]
        str r0,[r4]
        pop {{r4-r8,pc}}
        .ltorg
    ''',0x200)
    # Reserve BEFORE the map's remaining-VRAM snapshot (021a03e4), as well as
    # before per-character subdivision. Otherwise maps reuse the extra ranges.
    from party6_startup_memory import compiled as startup_gate
    gate = startup_gate()
    payload[ENTRY['init_tail']-CODE_BASE:ENTRY['init_tail']-CODE_BASE+len(gate)] = gate
    occupied.append(('init_tail', ENTRY['init_tail'], len(gate)))
    emit('destroy_head',f'''
        push {{r0-r3,r12,lr}}
        bl {ENTRY['destroy']}
        pop {{r0-r3,r12,lr}}
        push {{r4-r10,lr}}
        b 0x021a0474
    ''',0xc0)
    emit('free_block',f'''
        add r2,r0,#0x1200
        add r2,r2,#0xc8
        mov r3,#0
        ldr r12,=0x5ec
      scan:
        ldrsh r1,[r2]
        cmp r1,#0
        movlt r0,r2
        bxlt lr
        add r2,r2,r12
        add r3,r3,#1
        cmp r3,#4
        blo scan
        ldr r2,={STATE}
        ldr r1,[r2]
        cmp r0,r1
        bne unavailable
        push {{r3,lr}}
        bl {ENTRY['ensure_ready']}
        pop {{r3,lr}}
        bne unavailable
        ldr r2,={BLOCKS[0]}
        ldrsh r1,[r2]
        cmp r1,#0
        movlt r0,r2
        bxlt lr
        ldr r2,={BLOCKS[1]}
        ldrsh r1,[r2]
        cmp r1,#0
        movlt r0,r2
        bxlt lr
      unavailable:
        mov r0,#0
        bx lr
        .ltorg
    ''',0x90) # Guest activation starts immediately afterwards.
    emit('by_index',f'''
        cmp r1,#4
        blo native
        cmp r1,#5
        bhi invalid
        ldr r2,={STATE}
        ldr r3,[r2]
        cmp r0,r3
        bne invalid
        push {{r4,lr}}
        bl {ENTRY['ensure_ready']}
        pop {{r4,lr}}
        bne invalid
        sub r1,r1,#4
        ldr r0,={BLOCKS[0]}
        add r0,r0,r1,lsl #10
        add r0,r0,r1,lsl #9
        bx lr
      native:
        add r0,r0,#0x1200
        add r0,r0,#0xc8
        ldr r2,=0x5ec
        mla r0,r1,r2,r0
        bx lr
      invalid:
        mov r0,#0
        bx lr
        .ltorg
    ''',0x6c) # Guest allocation starts immediately afterwards.
    emit('remap',f'''
        ldr r12,={BLOCKS[0]}
        cmp r0,r12
        ldreq r1,={SAFES[0]}
        ldreq r2,={DESCS[0]}
        bxeq lr
        ldr r12,={BLOCKS[1]}
        cmp r0,r12
        ldreq r1,={SAFES[1]}
        ldreq r2,={DESCS[1]}
        bx lr
        .ltorg
    ''',0x100)
    for name,address in [('normal',0x020542c4),('light',0x02054474)]:
        emit(name,f'''
            push {{r3-r11,lr}}
            bl {ENTRY['remap']}
            b {address+4}
        ''',0x40)
    # The asynchronous model loader also resets texture descriptors directly,
    # bypassing the parent-arena initializer. Its fallback descriptor belongs
    # to another native object type for IDs outside 0..3.
    emit('descriptor',f'''
        push {{r4-r10,lr}}
        ldr r12,={BLOCKS[0]}
        cmp r0,r12
        ldreq r1,={DESCS[0]}
        ldr r12,={BLOCKS[1]}
        cmp r0,r12
        ldreq r1,={DESCS[1]}
        b 0x02054400
        .ltorg
    ''',0x80)
    emit('reset_index',f'''
        cmp r1,#4
        blo native
        push {{r4,lr}}
        bl {ENTRY['by_index']}
        cmp r0,#0
        popeq {{r4,pc}}
        bl {ENTRY['remap']}
        bl 0x020542c4
        pop {{r4,pc}}
      native:
        push {{r4-r6,lr}}
        b 0x021a117c
    ''',0x100)
    payload[-16:]=b'PARTY6-GUARD-END'
    return payload,occupied


def patch(arm, overlay, ovbase):
    patches=[]
    def put(data,base,address,new,old,label):
        off=address-base
        actual=bytes(data[off:off+len(new)])
        assert actual==bytes.fromhex(old),(hex(address),actual.hex(),old)
        data[off:off+len(new)]=new
        patches.append(dict(address=hex(address),module='arm9' if base==0x02000000 else 'overlay17',
                            before=old,after=new.hex(),purpose=label))
    put(arm,0x02000000,0x020c861c,struct.pack('<I',BASE),'00003e02','Reserve persistent code and state above main arena')
    for address,name,old in [(0x020542c4,'normal','f84f2de9'),(0x02054474,'light','f84f2de9'),
                             (0x020543fc,'descriptor','f0472de9')]:
        put(arm,0x02000000,address,asm(f'b {ENTRY[name]}',address),old,'Remap extra resource parents')
    for address,name,old in [(0x021a03e4,'init_tail','aa0f8ae2'),(0x021a0470,'destroy_head','f0472de9'),
        (0x021a11b4,'free_block','b20f80e2'),(0x021a11f4,'by_index','b20f80e2'),
        (0x021a1178,'reset_index','70402de9')]:
        put(overlay,ovbase,address,asm(f'b {ENTRY[name]}',address),old,name)
    return patches
