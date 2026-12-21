# Historical Water’s Edition patch source. See README.md in this directory.
"""Complete local command resets, including native enemy surprise turns.

Loaded only while the six-member battle bundle is owned. Network peer lists
remain separate. Guest commands participate in resets; AI remains native.
"""
from build_mod import asm
from party6_order import SIDE
from party6_battle_ui_selection import BASE as SELECTION,ORDER_OFFSET
from party6_battle_request import ENTRY as REQUEST_ENTRY

RETURN_IDS=0x700
RETURN_HOOKS=(
    (0x2169004,'r6','add r6,sp,#0x4c'),
    (0x21690cc,'r7','add r7,sp,#0x4c'),
    (0x2169138,'r7','add r7,sp,#0x4c'),
)
LOCAL_ORDER=((0x2168b7c,'r1'),(0x2168e2c,'r1'),(0x2168e48,'r0'))

# Each loop was reviewed through its terminating branch: the iterator is
# solely a physical ally ID, and the original lookup already handles absence.
WALKS=(
    (0x218141c,'r5'), (0x218145c,'r6'), (0x21814ac,'r5'),
    (0x2181634,'r4'), (0x21816c4,'r5'), (0x2181718,'r5'),
    (0x2181764,'r5'),
    (0x21d95cc,'r9'), (0x21d99ec,'r9'),
    (0x2168e0c,'r8'), (0x21693f0,'r7'),
)
# These loops use compact record indices rather than physical identities.
SCANS=((0x21804cc,'r1','r12','r4',0x21804f4),
       (0x2180540,'r2','lr','r0',0x218055c),
       (0x21814e8,'r0','r6','r7',0x2181548))

def walk_entry(base,i,native):
    return base+0x800+i*0x40 if native in (0x218145c,0x2181764) else base+i*0x20

def compiled(base):
    out=[]
    for i,(native,reg) in enumerate(WALKS):
        at=walk_entry(base,i,native)
        if native in (0x2168e0c,0x21693f0):
            advance=f'cmp {reg},#3; moveq {reg},#233; addne {reg},{reg},#1;'
        else:
            advance=f'cmp {reg},#3; moveq {reg},#206; beq done; cmp {reg},#206; moveq {reg},#233; addne {reg},{reg},#1; done:'
        if native in (0x218145c,0x2181764):
            advance='push {ip}; mrs ip,cpsr; '+advance+' msr cpsr_f,ip; pop {ip};'
        out.append((at,asm(advance+' bx lr',at)))
    # 2181364 is the native local-party "skip this turn" path. Its caller
    # deliberately disables the command window for an enemy surprise turn.
    # Keeping extras at command 13 made readiness wait forever in that case.
    out.append((base+0x200,asm(f'''
        ldr r5,={SIDE}; ldrb r6,[r5,#6]; sub r5,r5,#0xf00;
        sub r5,r5,#0x78; b 0x0218137c; .ltorg
    ''',base+0x200)))
    for i,(at,dst,index,parent,bound) in enumerate(SCANS):
        a=base+0x240+i*0x20
        out.append((a,asm(f'ldr {dst},={SELECTION+ORDER_OFFSET-0x6c}; add {dst},{dst},{index}; b {at+4}; .ltorg',a)))
    # The native request collector writes at most four shorts to sp+4C.
    # Keep that stack area intact and give all three consumers a private,
    # bounded seven-short list instead (also valid for the dedicated guest).
    out.append((base+0x300,asm(f'''ldr r1,={base+RETURN_IDS}; mov r2,#7;
        bl {REQUEST_ENTRY['collect']}; b 0x2168b3c; .ltorg''',base+0x300)))
    for i,(at,reg,old) in enumerate(RETURN_HOOKS):
        a=base+0x340+0x20*i
        out.append((a,asm(f'ldr {reg},={base+RETURN_IDS}; b {at+4}; .ltorg',a)))
    out.append((base+0x400,asm(f'''ldr r0,={SIDE}; ldrb ip,[r0,#6]; mov r3,#0;
      loop: cmp r3,ip; bhs absent; ldrb r2,[r0,r3]; cmp r1,r2;
        moveq r0,#1; bxeq lr; add r3,r3,#1; b loop;
      absent: mov r0,#0; bx lr; .ltorg''',base+0x400)))
    for i,(at,reg) in enumerate(LOCAL_ORDER):
        a=base+0x480+0x20*i
        out.append((a,asm(f'ldr {reg},={SIDE-0xf78}; add {reg},{reg},r8; b {at+4}; .ltorg',a)))
    for i,at in enumerate((0x2168bc4,0x2168e64)):
        a=base+0x4e0+i*0x20
        out.append((a,asm(f'ldr r0,={SIDE+6}; ldrb r0,[r0]; b {at+4}; .ltorg',a)))
    return out

def patches(base):
    out=[]
    for i,(at,reg) in enumerate(WALKS):
        out.append((at,asm(f'bl {walk_entry(base,i,at)}',at),asm(f'add {reg},{reg},#1',at)))
        # Two loops have conditional writes between the increment and bound.
        bound=at+12 if at in (0x218145c,0x2181764) else at+4
        out.append((bound,asm(f'cmp {reg},#235',bound),asm(f'cmp {reg},#4',bound)))
    out.append((0x2181374,asm(f'b {base+0x200}',0x2181374),asm('mov r5,r0',0x2181374)))
    # Skip the following native count load: SIDE has its own separate count.
    for i,(at,dst,index,parent,bound) in enumerate(SCANS):
        out.append((at,asm(f'b {base+0x240+i*0x20}',at),asm(f'add {dst},{parent},{index}',at)))
        out.append((bound,asm(f'cmp {index},#7',bound),asm(f'cmp {index},#4',bound)))
    specs=[(0x2168b34,f'b {base+0x300}','add r1,sp,#0x4c')]
    specs.extend((at,f'b {base+0x340+i*0x20}',old) for i,(at,reg,old) in enumerate(RETURN_HOOKS))
    specs.extend((at,f'bl {base+0x400}','bl 0x2086f00') for at in (0x2168b68,0x2168ccc))
    specs.extend((at,f'b {base+0x480+i*0x20}',f'add {reg},r6,r8') for i,(at,reg) in enumerate(LOCAL_ORDER))
    specs.extend((at,f'b {base+0x4e0+i*0x20}','ldrb r0,[r6,#0xf7c]') for i,at in enumerate((0x2168bc4,0x2168e64)))
    out.extend((at,asm(new,at),asm(old,at)) for at,new,old in specs)
    return out

def data(base):return [(base+RETURN_IDS,bytes(16))]
