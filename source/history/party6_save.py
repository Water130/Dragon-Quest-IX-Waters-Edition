# Historical Water’s Edition patch source. See README.md in this directory.
"""Private six-member save extension, inside both native integrity domains.

Bank 0x7000..0x74e3 extends the native payload checksum; the original 0x0000..
0x6fe3 layout stays intact. Legacy saves retain their original checksum span.
The scratch bank is moved from +0x2901c to +0x28000 before widening it, so it
stays inside g_fileScratchSpace[0x30000]. Never widen the old buffer in place.
"""
import json,struct
from build_mod import ROOT,asm
from party6_order import SIDE
from party6_object_probe import LIVES
from party6_save_format import MAGIC,EXT,END

BASE=0x023da000
PENDING=BASE+0xf00 # one-shot order, survives GameState::ClearAllObjects
ENTRY=dict(save=BASE,load=BASE+0x300,crc=BASE+0x600,
           save_hook=BASE+0x680,load_hook=BASE+0x6c0,
           field_source=BASE+0x740,field_order=BASE+0x7c0)
meta=json.loads((ROOT/'analysis/rom_inventory.json').read_text())
ovbase=next(o['ramAddress'] for o in meta['overlays'] if o['id']==17)
raw={'arm9':(ROOT/'analysis/arm9.bin').read_bytes(),
     'overlay17':(ROOT/'analysis/overlay_017.bin').read_bytes()}
def original(module,a,n=4):
    base=0x02000000 if module=='arm9' else ovbase
    return raw[module][a-base:a-base+n]

def compiled():
    result=[]
    def emit(name,code,limit):
        data=asm(code,ENTRY[name]);assert len(data)<=limit,(name,len(data))
        result.append((ENTRY[name],data))
    lo,hi=struct.unpack('<2I',MAGIC)
    emit('save',f'''
        push {{r4-r10,lr}}
        add r4,r0,#0x7000
        mov r0,r4
        mov r1,#0
        ldr r2,={END-EXT}
        bl 0x02001aac
        ldr r0,={lo}
        str r0,[r4]
        ldr r0,={hi}
        str r0,[r4,#4]
        ldr r5,={SIDE}
        ldrb r0,[r5,#7]
        cmp r0,#1
        bne done
        add r0,r4,#8
        mov r1,r5
        mov r2,#8
        bl 0x02001a40
        mov r6,#0
        mov r10,#0
      slot:
        add r7,r6,#233
        mov r8,#0
        ldrb r9,[r5,#6]
      find:
        cmp r8,r9
        bge next
        ldrb r0,[r5,r8]
        cmp r0,r7
        beq found
        add r8,r8,#1
        b find
      found:
        mov r0,#1
        orr r10,r10,r0,lsl r6
        cmp r6,#0
        ldreq r8,={LIVES[0]}
        ldrne r8,={LIVES[1]}
        ldr r0,=0x24c
        mul r0,r6,r0
        add r9,r4,#0x20
        add r9,r9,r0
        mov r0,r8
        mov r1,r9
        bl 0x020830dc
        add r0,r9,#0x23c
        add r1,r8,#0x400
        add r1,r1,#0x54
        mov r2,#16
        bl 0x02001a40
      next:
        add r6,r6,#1
        cmp r6,#2
        blt slot
        strb r10,[r4,#0x10]
      done:
        pop {{r4-r10,pc}}
        .ltorg
    ''',0x300)
    emit('load',f'''
        push {{r4-r10,lr}}
        ldr r1,={EXT-0x88}
        add r4,r0,r1
        ldr r5,={SIDE}
        mov r0,#0
        strb r0,[r5,#7]
        ldr r1,={PENDING}
        strb r0,[r1,#7]
        ldr r0,={LIVES[0]}
        mov r1,#0
        ldr r2,=0x964
        bl 0x02001aac
        ldr r0,={LIVES[1]}
        mov r1,#0
        ldr r2,=0x964
        bl 0x02001aac
        mvn r0,#0
        ldr r1,={LIVES[0]+0x568}
        strh r0,[r1]
        ldr r1,={LIVES[1]+0x568}
        strh r0,[r1]
        ldr r0,[r4]
        ldr r1,={lo}
        cmp r0,r1
        bne done
        ldr r0,[r4,#4]
        ldr r1,={hi}
        cmp r0,r1
        bne done
        ldrb r0,[r4,#0xf]
        cmp r0,#1
        bne done
        ldrb r0,[r4,#0xe]
        cmp r0,#6
        bhi done
        cmp r0,#1
        blo done
        mov r6,#0
        ldrb r10,[r4,#0x10]
      slot:
        mov r0,#1
        tst r10,r0,lsl r6
        beq next
        cmp r6,#0
        ldreq r8,={LIVES[0]}
        ldrne r8,={LIVES[1]}
        mov r0,r8
        bl 0x02086390
        ldr r0,=0x24c
        mul r0,r6,r0
        add r9,r4,#0x20
        add r9,r9,r0
        mov r0,r8
        mov r1,r9
        bl 0x02082d7c
        add r0,r8,#0x500
        add r1,r6,#233
        strh r1,[r0,#0x68]
        add r0,r8,#0x400
        add r0,r0,#0x54
        add r1,r9,#0x23c
        mov r2,#16
        bl 0x02001a40
        mov r0,r8
        ldr r1,=0x5612
        bl 0x020838d4
      next:
        add r6,r6,#1
        cmp r6,#2
        blt slot
        mov r0,r5
        add r1,r4,#8
        mov r2,#8
        bl 0x02001a40
        ldr r0,={PENDING}
        add r1,r4,#8
        mov r2,#8
        bl 0x02001a40
      done:
        pop {{r4-r10,pc}}
        .ltorg
    ''',0x300)
    # All callers pass bank+0x88 and the original checksum length. This tail
    # call preserves the native CRC implementation and legacy compatibility.
    emit('crc',f'''
        ldr r2,={EXT-0x88}
        add r2,r0,r2
        ldr r3,[r2]
        ldr r12,={lo}
        cmp r3,r12
        bne native
        ldr r3,[r2,#4]
        ldr r12,={hi}
        cmp r3,r12
        ldreq r1,={END-0x88}
      native:
        b 0x01ff85b8
        .ltorg
    ''',0x80)
    emit('save_hook',f'''
        ldr r0,[sp]
        push {{r0-r3,r12,lr}}
        ldr r0,[r0,#4]
        cmp r0,#0
        blne {ENTRY['save']}
        pop {{r0-r3,r12,lr}}
        b 0x020aacc0
    ''',0x40)
    emit('load_hook',f'''
        push {{r4,lr}}
        mov r4,r0
        bl native
        mov r0,r4
        bl {ENTRY['load']}
        mov r0,#1
        pop {{r4,pc}}
      native:
        push {{r4-r11,lr}}
        b 0x020a95b8
    ''',0x80)
    emit('field_source',f'''
        ldr r0,={PENDING}
        ldrb r1,[r0,#7]
        cmp r1,#1
        bne current
        mov r6,r0
        mov r1,#0
        strb r1,[r0,#7]
        ldrb r0,[r0,#6]
        str r0,[sp,#0x38]
        b 0x0218bea4
      current:
        ldr r0,={SIDE}
        ldrb r1,[r0,#7]
        cmp r1,#1
        moveq r6,r0
        ldrbeq r0,[r0,#6]
        streq r0,[sp,#0x38]
        b 0x0218bea4
        .ltorg
    ''',0x80)
    emit('field_order','''
        push {r0-r3,r12,lr}
        mov r0,r4
        mov r1,r8
        bl 0x0200ff68
        cmp r0,#0
        movne r1,r7
        blne 0x020546c4
        pop {r0-r3,r12,lr}
        mov r1,r8
        b 0x0218be6c
    ''',0x60)
    return result

def patches():
    out=[]
    def code(module,a,new):out.append((module,a,asm(new,a),original(module,a)))
    def value(a,old,new):
        assert original('arm9',a)==struct.pack('<I',old),hex(a)
        out.append(('arm9',a,struct.pack('<I',new),original('arm9',a)))
    code('arm9',0x020aacbc,f'b {ENTRY["save_hook"]}')
    code('arm9',0x020a95b4,f'b {ENTRY["load_hook"]}')
    for a in (0x020aacd4,0x020ab03c,0x020ab424,0x020ab8f0):
        assert original('arm9',a)==asm('bl 0x01ff85b8',a)
        code('arm9',a,f'bl {ENTRY["crc"]}')
    # Main load and quicksave load read the extended body, still in the
    # existing 0x8000-byte tail of the 0x30000-byte file scratch space.
    for a in (0x020ab318,0x020ab5d8):value(a,0x6f60,END-0x84)
    # Native save and bank-repair routines start at scratch+0x28000.
    code('arm9',0x020aadd0,'mov r1,r1')
    code('arm9',0x020aadd4,'add r1,r1,#0x28000')
    code('arm9',0x020ab808,'mov r0,r0')
    code('arm9',0x020ab80c,'add r0,r0,#0x28000')
    for a in (0x020aaf88,0x020ab9c4):value(a,0x6fe4,END)
    code('overlay17',0x0218bdac,f'b {ENTRY["field_source"]}')
    code('overlay17',0x0218be68,f'b {ENTRY["field_order"]}')
    return out
