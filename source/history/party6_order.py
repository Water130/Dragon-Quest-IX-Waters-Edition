# Historical Water’s Edition patch source. See README.md in this directory.
"""Relocated native field formation algorithm with six permanent slots.

Every temporary formation/position array is expanded. Only the extended writer
calls this function: unrelated callers still own four-entry output buffers.
The legacy order is a bounded compatibility projection until UI migration.
The native automatic companion CE is still configured after the last permanent.
"""
import json,struct
from build_mod import ROOT,asm
from capstone import Cs,CS_ARCH_ARM,CS_MODE_ARM

CODE_BASE=0x023db000
SIDE=0x023dbf00 # six byte IDs, count, valid; generation word at +8
ENTRY=dict(order=CODE_BASE,writer=CODE_BASE+0x900,publish=CODE_BASE+0xa40,
           members=CODE_BASE+0xb00,decrement=CODE_BASE+0xb80,
           assign_advance=CODE_BASE+0xba0,field_read=CODE_BASE+0xbc0,
           field_count=CODE_BASE+0xc00)
OLD_ORDER=0x02190884;OLD_END=0x02191108
OLD_WRITER=0x02191108;WRITER_END=0x02191234
meta=json.loads((ROOT/'analysis/rom_inventory.json').read_text())
OVBASE=next(o['ramAddress'] for o in meta['overlays'] if o['id']==17)
raw=(ROOT/'analysis/overlay_017.bin').read_bytes()
cs=Cs(CS_ARCH_ARM,CS_MODE_ARM)
def original(a,n=4):return raw[a-OVBASE:a-OVBASE+n]

def relocate(start,end,dest,overrides):
    code=bytearray(original(start,end-start));pool={}
    for off in range(0,len(code),4):
        old=start+off;new=dest+off;op=struct.unpack_from('<I',code,off)[0]
        if old in overrides:
            data=overrides[old](new) if callable(overrides[old]) else asm(overrides[old],new)
            assert len(data)==4,(hex(old),data.hex())
            code[off:off+4]=data;continue
        # ARM branch/BL, preserving condition and link bits.
        if op&0x0e000000==0x0a000000:
            rel=op&0xffffff
            if rel&0x800000:rel-=0x1000000
            target=old+8+rel*4
            if start<=target<end:target=dest+target-start
            delta=(target-new-8)//4
            assert -(1<<23)<=delta<(1<<23)
            struct.pack_into('<I',code,off,(op&0xff000000)|(delta&0xffffff))
        elif op&0x0f7f0000==0x051f0000: # LDR literal [pc, +/- immediate]
            literal=old+8+(1 if op&0x800000 else -1)*(op&0xfff)
            value=struct.unpack('<I',original(literal))[0]
            pool.setdefault(value,[]).append(off)
        else:
            ins=list(cs.disasm(code[off:off+4],old))
            # Review any other PC-dependent instruction before moving it.
            if ins and 'pc' in ins[0].op_str:
                assert ins[0].mnemonic.startswith('pop'),(hex(old),ins[0].mnemonic,ins[0].op_str)
    for value,uses in pool.items():
        at=len(code);code+=struct.pack('<I',value)
        for off in uses:
            delta=at-off-8;assert 0<=delta<4096
            op=struct.unpack_from('<I',code,off)[0]
            struct.pack_into('<I',code,off,(op&~0xfff)|0x800000|delta)
    return bytes(code)

def compiled():
    ov={}
    # All stack-dependent instructions were decoded from the EU binary. The
    # local buffers are: IDs7@45, IDs6@4C, headings6@54, positions6@6C,
    # sorted12@B4, fallen6@E4, living6@FC, arguments@140/144.
    offsets={0xd0:0x118,0xf8:0x140,0xfc:0x144,0x4a:0x4c,
             0x50:0x54,0x60:0x6c,0x90:0xb4,0xa0:0xcc,0xb0:0xe4,0xc0:0xfc}
    for a in range(OLD_ORDER,0x021910f8,4):
        ins=list(cs.disasm(original(a),a))
        if not ins:continue
        i=ins[0]
        if 'sp' in i.op_str and i.mnemonic not in ('push','pop'):
            for old,new in offsets.items():
                token=f'#0x{old:x}'
                if token in i.op_str:
                    ov[a]=i.mnemonic+' '+i.op_str.replace(token,f'#0x{new:x}')
    # Native slot 3..0 scan becomes 234,233,3,2,1,0 without touching any
    # intervening vanilla object or changing the owner/scene checks.
    ov[0x021909c4]='mov r5,#234'
    ov[0x02190a3c]=f'b {ENTRY["decrement"]}'
    fill=['mov r0,#0','str r0,[sp,#0x40]','add r11,sp,#0xb4',
          'str r11,[sp,#0x2c]','mvn r0,#0','mov r1,#12',
          'str r0,[r11],#4','subs r1,r1,#1',
          f'bne {ENTRY["order"]+0x02190a60-OLD_ORDER}']
    for a,s in zip(range(0x02190a48,0x02190a6c,4),fill):ov[a]=s
    ov[0x02190ae4]='addne r0,r0,#6'
    ov[0x02190b34]='cmp r2,#12'
    ov[0x02190c14]=f'bl {ENTRY["members"]}'
    # Writer gets two extra words of local output and adjusts its caller arg.
    wr={0x0219110c:'sub sp,sp,#0x24',0x0219122c:'add sp,sp,#0x24',
        0x021911d8:'ldr r0,[sp,#0x40]',0x02191184:f'bl {ENTRY["order"]}',
        0x021911f0:'mov r0,r6',0x021911f4:'add r1,sp,#0xc',
        0x021911f8:'ldr r2,[sp,#8]',0x021911fc:f'bl {ENTRY["publish"]}',
        0x02191200:lambda a:asm(f'b {ENTRY["writer"]+0x02191224-OLD_WRITER}',a)}
    result=[(ENTRY['order'],relocate(OLD_ORDER,OLD_END,ENTRY['order'],ov)),
            (ENTRY['writer'],relocate(OLD_WRITER,WRITER_END,ENTRY['writer'],wr))]
    def emit(n,s,maxlen):
        code=asm(s,ENTRY[n]);assert len(code)<=maxlen,(n,len(code));result.append((ENTRY[n],code))
    emit('publish',f'''
        cmp r2,#6
        bxhi lr
        push {{r4-r6,lr}}
        mov r4,r0
        ldr r3,={SIDE}
        mov r5,#0
        mvn r6,#0
      clear:
        strb r6,[r3,r5]
        add r5,r5,#1
        cmp r5,#6
        blo clear
        mov r5,#0
      loop:
        cmp r5,r2
        bhs done
        ldr r6,[r1,r5,lsl #2]
        strb r6,[r3,r5]
        cmp r5,#4
        addlo r0,r4,#0x3000
        addlo r0,r0,r5
        strblo r6,[r0,#0x97c]
        add r5,r5,#1
        b loop
      done:
        strb r2,[r3,#6]
        mov r1,#1
        strb r1,[r3,#7]
        cmp r2,#4
        movhi r2,#4
        add r0,r4,#0x3000
        strb r2,[r0,#0x980]
        ldr r0,[r3,#8]
        add r0,r0,#1
        str r0,[r3,#8]
        pop {{r4-r6,pc}}
        .ltorg
    ''',0xc0)
    emit('members','''
        push {r4-r8,lr}
        mov r4,r0
        mov r5,r1
        mov r6,#0
        mov r7,#1
        strb r6,[r5]
        mov r6,#1
      loop:
        mov r0,r4
        mov r1,r6
        bl 0x0200ff68
        cmp r0,#0
        strbne r6,[r5,r7]
        addne r7,r7,#1
        cmp r6,#3
        moveq r6,#233
        addne r6,r6,#1
        cmp r6,#235
        blo loop
        mov r0,r7
        pop {r4-r8,pc}
    ''',0x80)
    emit('decrement',f'''
        cmp r5,#233
        moveq r5,#3
        subne r5,r5,#1
        b {ENTRY['order']+0x02190a40-OLD_ORDER}
    ''',0x20)
    emit('assign_advance','''
        cmp r6,#3
        moveq r6,#233
        addne r6,r6,#1
        b 0x02192584
    ''',0x20)
    emit('field_read',f'''
        ldr r12,={SIDE}
        ldrb r2,[r12,#7]
        cmp r2,#1
        ldrbeq r0,[r12,r8]
        ldrbne r0,[r0,#0xf78]
        b 0x0218e758
        .ltorg
    ''',0x40)
    emit('field_count',f'''
        ldr r12,={SIDE}
        ldrb r0,[r12,#7]
        cmp r0,#1
        ldrbeq r0,[r12,#6]
        ldrbne r0,[r4,#0xf7c]
        b 0x0218e774
        .ltorg
    ''',0x40)
    ranges=sorted((a,a+len(data)) for a,data in result)
    assert all(a[1]<=b[0] for a,b in zip(ranges,ranges[1:])),ranges
    assert ranges[-1][1]<SIDE
    return result

def patches():
    values=[(OLD_WRITER,f'b {ENTRY["writer"]}',original(OLD_WRITER)),
            (0x0218e754,f'b {ENTRY["field_read"]}',original(0x0218e754)),
            (0x0218e770,f'b {ENTRY["field_count"]}',original(0x0218e770)),
            (0x02192580,f'b {ENTRY["assign_advance"]}',original(0x02192580)),
            (0x02192584,'cmp r6,#235',original(0x02192584))]
    return [(a,asm(s,a),old) for a,s,old in values]
