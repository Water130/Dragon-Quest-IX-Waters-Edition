# Historical Water’s Edition patch source. See README.md in this directory.
"""Use the otherwise idle texture in the prologue, only for cut43_cloud_n.
The native frame allocator and both model descriptors keep their cursors.
The texture key is already owned by the sixth model's 16 KiB block, which
has no model until phase 2. cut43 is torn down before the end of the opening.
"""
from build_mod import asm
import struct
SITE=0x0207e540
CODE=0x027b4800
LIMIT=CODE+0x100
NAME=b'cut43_cloud_n\0\0\0'
def patches():
    # r7 points at a TEX0 record for the normal (non-4x4) allocation.
    # Return the original comparison flags for both failure and success.
    tests='\n'.join(f'ldr r1,[r7,#{0x58+4*i}];ldr r2,={word};cmp r1,r2;bne done' for i,word in enumerate(struct.unpack('<4I',NAME)))
    code=asm(f"""
        cmp r0,#0
        bne {SITE+4}
        push {{r1,r2}}
        ldr r1,[sp,#20]
        cmp r1,#0x4000
        bne done
        ldr r1,[r7,#4]
        ldr r2,=0x40b0
        cmp r1,r2
        bne done
        ldr r1,[r7,#0x14]
        cmp r1,#0x90
        bne done
        {tests}
        ldr r1,=0x023dd400
        ldr r2,[r1,#4]
        cmp r2,#4
        bne done
        ldr r2,[r1,#12]
        cmp r2,#0
        bne done
        ldr r2,=0x023dbf06
        ldrb r2,[r2]
        cmp r2,#1
        bne done
        ldr r2,[r1,#0xed4]
        cmp r2,#0x4000
        bne done
        ldr r1,[r1,#0xed0]
        ldr r2,=0x04007000
        cmp r1,r2
        moveq r0,r1
    done:
        pop {{r1,r2}}
        cmp r0,#0
        b {SITE+4}
        .ltorg
    """,CODE)
    assert len(code)<=LIMIT-CODE
    return [(SITE,asm('cmp r0,#0',SITE),asm(f'b {CODE}',SITE)),(CODE,bytes(len(code)),code)]
