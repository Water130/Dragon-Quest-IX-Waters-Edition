# Historical Water’s Edition patch source. See README.md in this directory.
"""Owned field-overlay fallback for the native 6 KiB item-description bitmap.

Six field actors leave less than 6 KiB in the root allocator. Use the native
borrowed-buffer API only after allocation fails, and only while overlay 2 and
our guarded buffer are resident. The native destructor then skips freeing it.
Other screens retain normal allocation, ownership and failure behavior.
"""
from build_mod import asm
from party6_field_hud_rom import ACTIVE
from party6_object_probe import canonical
BASE=0x022000c0
END=0x02200160
BUFFER=0x0217b3c0
BUFFER_SIZE=0x1800
SIZE=0x1820
GUARD_ADDRESS=BUFFER+BUFFER_SIZE
GUARD=b'P6-ITEM-TEXT-END'


def build():
    code=asm(f'''push {{r4,lr}}; bl 0x02012d98; cmp r0,#0; bne done
        ldr r1,={ACTIVE}; ldr r1,[r1]; cmp r1,#2; bne done
        ldr r1,={GUARD_ADDRESS}; ldr r1,[r1]
        ldr r2,={int.from_bytes(GUARD[:4],'little')}; cmp r1,r2; bne done
        mov r0,r5; ldr r1,={BUFFER}; bl 0x021dbfa8
        ldr r0,={BUFFER}
      done:
        pop {{r4,pc}}; .ltorg''',BASE)
    # The native item panel uses signed 0x77a as "no selected actor".
    # E9/EA are real party members and must enter the actor comparison branch.
    alias=BASE+len(code)
    adapter=asm(f'''push {{ip}}; mrs ip,cpsr; ldrsb r0,[r0,#0x7a];
        {canonical('r0')} msr cpsr_f,ip; pop {{ip}}; bx lr''',alias)
    preview=alias+len(adapter)
    preview_code=asm('''cmp r1,#233; cmpne r1,#234; bne 0x20dd8c4
        push {r4,r5,r6,lr}; mov r6,r0; b 0x20dd8ec''',preview)
    assert preview+len(preview_code)<=END
    patch=[('overlay23',0x021dd5dc,
        asm(f'bl {BASE}',0x021dd5dc),asm('bl 0x02012d98',0x021dd5dc))]
    for at in (0x21ddf98,0x21de8b8):
        patch.append(('overlay23',at,asm(f'bl {alias}',at),asm('ldrsb r0,[r0,#0x7a]',at)))
    # Both reads are dominated by the normalized nonnegative actor branch.
    for at,reg in ((0x21de410,'r5'),(0x21de8d8,'r6')):
        patch.append(('overlay23',at,asm(f'ldrb {reg},[r0,#0x7a]',at),asm(f'ldrsb {reg},[r0,#0x7a]',at)))
    patch.append(('overlay23',0x21dbc84,asm(f'bl {preview}',0x21dbc84),asm('bl 0x20dd8c4',0x21dbc84)))
    return [(BASE,code),(alias,adapter),(preview,preview_code)],patch


def payload():
    data=bytearray(SIZE);data[BUFFER_SIZE:BUFFER_SIZE+len(GUARD)]=GUARD
    return data


def run(emu):
    def read(a,n):return bytes(emu.memory.read(a,a+n,1,False))
    def write(a,b):emu.memory.write(a,a+len(b),1,b)
    code,patch=build()
    for _,a,new,old in patch:assert read(a,len(old))==old,hex(a)
    write(BUFFER,payload())
    for a,b in code:write(a,b)
    for _,a,new,old in patch:write(a,new)
