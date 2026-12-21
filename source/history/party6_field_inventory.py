# Historical Water’s Edition patch source. See README.md in this directory.
"""Private native inventory-owner selector with six physical IDs plus bag.

Uses the equipment selector's bounded order cache for owner, use, transfer
and organizer menus. All-target effect contexts remain a separate conversion.
"""
from build_mod import ROOT,asm
from party6_object_probe import canonical
import party6_field_selectors as select

BASE=0x21793c0
SIZE=0x2000
SELECT_BASE=0x216d3c0
ORDER=SELECT_BASE+select.ORDER
COUNT=SELECT_BASE+select.COUNT
FILTERED=BASE+0x1c00
FILTER_COUNT=FILTERED+8
GUARD=b'P6-INVENTORY-END'


def build():
    code=[];patch=[];cursor=BASE
    def direct(at,old,new):patch.append(('overlay2',at,asm(new,at),asm(old,at)))
    def hook(at,old,body,condition=''):
        nonlocal cursor
        data=asm(body+f'; b {at+4}; .ltorg',cursor)
        code.append((cursor,data));direct(at,old,f'b{condition} {cursor}');cursor+=len(data)
    def count(at,old,reg):
        hook(at,old,f'ldr {reg},={COUNT}; ldrb {reg},[{reg}]')
    def canon(at,old,reg):
        hook(at,old,f'''{old}; push {{ip}}; mrs ip,cpsr
            {canonical(reg)}; msr cpsr_f,ip; pop {{ip}}''')
    def filtered_id(at,old,reg,ptr,parent,condition=''):
        hook(at,old,f'''push {{ip}}; sub ip,{ptr},{parent}; sub ip,ip,#0x1000
            ldr {reg},={FILTERED}; ldrb {reg},[{reg},ip]; pop {{ip}}''',condition)
    hook(0x2162964,'push {r4,r5,r6,lr}',f'''push {{r0-r12,lr}}; bl {SELECT_BASE+0x800}
        pop {{r0-r12,lr}}; push {{r4,r5,r6,lr}}''')
    hook(0x215c7b0,'add r6,r0,#0x1c00',f'ldr r6,={ORDER}')
    direct(0x215c7c0,'ldrsb r1,[r6,r8]','ldrb r1,[r6,r8]')
    direct(0x215c7dc,'ldrsb r1,[r6,r8]','ldrb r1,[r6,r8]')
    for at,reg,ptr in [(0x215c82c,'r0','r4'),(0x2161e48,'r2','r0'),
        (0x2161ea0,'r0','r0'),(0x2161eb8,'r1','r1'),(0x2162a70,'r2','r3'),
        (0x2162a88,'r2','r2'),(0x2162b5c,'r0','r1'),(0x2162b9c,'r1','r1'),
        (0x2162c44,'r3','r1'),(0x2162d94,'r0','r1'),(0x2163018,'r0','r1')]:
        count(at,f'ldrsb {reg},[{ptr},#0x73]',reg)
    # Native list indices for the bag and organizer may temporarily index the
    # two padding bytes; their actual sentinel identities are assigned next.
    for at,dest,ptr,parent in [(0x2161e90,'r3','r0','r9'),(0x2162a60,'r5','r1','r6')]:
        hook(at,f'ldrsb {dest},[{ptr},#0x6e]',f'''push {{ip}}
            sub ip,{ptr},{parent}; sub ip,ip,#0x1c00
            ldr {dest},={ORDER}; ldrb {dest},[{dest},ip]; pop {{ip}}''')
    # Preserve -1 as the organizer sentinel. Only -23/-22 are canonicalized.
    for at,reg,ptr in [(0x2161ed8,'r1','r0'),(0x2162a54,'r0','r3'),
        (0x2162aa8,'r1','r1'),(0x2162ac8,'r0','r0'),(0x2162d08,'r1','r1'),
        (0x2162d30,'r0','r0'),(0x215ca10,'r6','r0')]:
        old=f'ldrsb {reg},[{ptr},#0x20]'
        hook(at,old,old+'; '+canonical(reg))
    hook(0x215ca14,'cmp r6,#0','cmp r6,#233; cmpne r6,#234; moveq r0,#1; beq 0x215ca2c; cmp r6,#0')
    hook(0x2162d38,'cmp r0,#0','cmp r0,#233; cmpne r0,#234; moveq r1,#1; beq 0x2162d48; cmp r0,#0')
    # The following MI return still consumes MOVS r5,r1's item-index flags.
    hook(0x2157088,'mov r4,r2',f'''mov r4,r2; push {{ip}}; mrs ip,cpsr
        {canonical('r4')}; msr cpsr_f,ip; pop {{ip}}''')
    canon(0x215710c,'mov r5,r1','r5')
    canon(0x215a7b8,'mov r7,r1','r7')
    canon(0x21570e0,'ldrsb r1,[r1,#0x20]','r1')
    # Item execution keeps physical identities, including the two extra owners.
    for at,reg,ptr in [(0x2157a34,'r8','r0'),(0x2157a38,'fp','r0'),
                       (0x2157c64,'r1','r0')]:
        off=0x21 if at==0x2157a38 else 0x20
        old=f'ldrsb {reg},[{ptr},#{off}]'
        hook(at,old,old+'; '+canonical(reg))
    hook(0x2157a40,'cmp r8,#0','cmp r8,#233; cmpne r8,#234; moveq r0,#1; beq 0x2157a58; cmp r8,#0')
    # Effect contexts store physical IDs as bytes; retain FF as the sentinel.
    for at,reg,ptr,off in [(0x2153d50,'r7','r0',4),(0x2153d6c,'r2','sb',2),
            (0x2153df0,'r3','sb',2),(0x2153f20,'r8','r0',4),
            (0x2153f3c,'r2','sb',2),(0x21540c0,'r7','r0',4),
            (0x21540e0,'r2','sb',2),(0x215414c,'r3','sb',2),
            (0x21542d4,'r7','r0',4),(0x21542f0,'r2','sl',2),
            (0x21543a4,'r2','sl',2),(0x2154584,'r7','r0',4),
            (0x21545a0,'r2','sb',2),(0x2154624,'r3','sb',2),
            (0x2154744,'sb','r0',4),(0x2154748,'r2','sl',2)]:
        old=f'ldrsb {reg},[{ptr},#{off}]'
        hook(at,old,f'''{old}; push {{ip}}; mrs ip,cpsr
            {canonical(reg)}; msr cpsr_f,ip; pop {{ip}}''')
    # Keep the original presence list and four animated caches untouched. Build
    # a separate six-byte list, plus the native bag sentinel, for expanded users.
    hook(0x2155018,'mov r0,#0',f'''push {{r1-r4,ip,lr}}; mov r0,r9
        bl {SELECT_BASE+0x800}; ldr r1,={ORDER}; ldr r2,={COUNT}; ldrb r2,[r2]
        ldr r3,={FILTERED}; mov r4,#0
      copy:
        cmp r4,r2; bhs end
        ldrb ip,[r1,r4]; strb ip,[r3,r4]; add r4,r4,#1; b copy
      end:
        mov ip,#4; strb ip,[r3,r4]; strb r2,[r3,#8]
        pop {{r1-r4,ip,lr}}; mov r0,#0''')
    for at,reg,old,cond in [
        (0x215d164,'r6','ldrb r6,[r1,#0xc6d]',''),
        (0x21636a4,'r4','ldrb r4,[r0,#0xc6d]',''),
        (0x21637cc,'r5','ldrb r5,[r1,#0xc6d]',''),
        (0x2161f64,'r5','ldrbne r5,[r2,#0xc6d]','ne')]:
        hook(at,old,f'ldr {reg},={FILTER_COUNT}; ldrb {reg},[{reg}]',cond)
    for at,reg,old in [
        (0x215d16c,'r7','add r7,r0,#0x1c00'),
        (0x215d248,'r1','add r1,r1,#0x1c00'),
        (0x216369c,'r5','add r5,r2,#0x1c00'),
        (0x21637d4,'r6','add r6,r0,#0x1c00')]:
        hook(at,old,f'ldr {reg},={FILTERED}')
    # State 7's direct item target list. Other spell/network target lists use a
    # separate native array and deliberately keep their original path here.
    for at,reg,ptr,old in [
        (0x2161f58,'r5','r0','ldrsbeq r5,[r0,#0x73]'),
        (0x215d170,'r6','r1','ldrbeq r6,[r1,#0xc73]'),
        (0x21636b4,'r4','r0','ldrbeq r4,[r0,#0xc73]'),
        (0x21637dc,'r5','r1','ldrbeq r5,[r1,#0xc73]')]:
        hook(at,old,f'ldr {reg},={COUNT}; ldrb {reg},[{reg}]','eq')
    for at,reg,old in [
        (0x215d178,'r7','addeq r7,r0,#0x1c00'),
        (0x215d298,'r1','addeq r1,r1,#0x1c00'),
        (0x21636bc,'r5','addeq r5,r0,#0x1c00'),
        (0x21637e0,'r6','addeq r6,r0,#0x1c00')]:
        hook(at,old,f'ldr {reg},={ORDER}','eq')
    hook(0x215d1cc,'mla r2,r1,r0,r5','''push {r0,r1,r3,r4,ip,lr}
        bl 0x0200f398; bl 0x0200fe00; ldr r2,[r0,#0x134]
        pop {r0,r1,r3,r4,ip,lr}''')
    for at in (0x2163a10,0x2163b14):direct(at,'ldrsb r4,[r1,#0x21]','ldrb r4,[r1,#0x21]')
    # Transfer list: six local actors followed by the bag. The native filtering
    # loop still owns its original four-byte array; only its readers are moved.
    for at,reg,ptr in [(0x2161f70,'r1','r2'),(0x215d844,'r1','r5'),
            (0x2163ce4,'r1','r0'),(0x2163da0,'r0','r1'),
            (0x2163dc0,'r0','r0'),(0x2163e80,'r1','r0')]:
        hook(at,f'ldrb {reg},[{ptr},#0xc6d]',f'ldr {reg},={FILTER_COUNT}; ldrb {reg},[{reg}]')
    for at,reg,ptr,cond in [(0x2163ccc,'r1','r1',''),(0x2163d10,'r5','r0',''),
            (0x2163db0,'r0','r0','lt'),(0x215d7c4,'r8','r0','lt')]:
        filtered_id(at,f'ldrb{cond} {reg},[{ptr},#0xc68]',reg,ptr,
                    'sl' if at==0x215d7c4 else 'r4',cond)
    hook(0x2163e8c,'add r0,r0,#0x1c00',f'ldr r0,={FILTERED}')
    hook(0x215d818,'mla r2,r8,r4,r6','''push {r0,r1,r3,r4,ip,lr}
        bl 0x0200f398; mov r1,r8; bl 0x0200fe00; ldr r2,[r0,#0x134]
        pop {r0,r1,r3,r4,ip,lr}''')
    for at,reg,ptr,off in [(0x2163e04,'r1','r1',0x21),(0x2163e18,'r0','r0',0x21),
            (0x2163f2c,'r5','r1',0x21),(0x2163f40,'r0','r0',0x21),
            (0x2164870,'r1','r1',0x21),(0x2164890,'r1','r1',0x20),
            (0x215df1c,'r1','r1',0x21),(0x215df6c,'r1','r1',0x21)]:
        canon(at,f'ldrsb {reg},[{ptr},#{off}]',reg)
    hook(0x215df3c,'blt 0x215df48','''cmp r1,#233; cmpne r1,#234
        moveq r0,#1; beq 0x215df48; cmp r1,#0; blt 0x215df48''')
    # Organize: the existing output is seven words, enough for All + six PCs.
    # Keep the native parent arrays at four, including unrelated AI caches.
    for at,reg,ptr in [(0x2161f90,'r1','r2'),(0x215dc14,'r0','fp'),
                       (0x215a794,'r0','r0')]:
        count(at,f'ldr {reg},[{ptr},#0xc38]',reg)
    hook(0x215dc30,'cmp r6,#0','cmp r6,#233; cmpne r6,#234; moveq r0,#1; beq 0x215dc48; cmp r6,#0')
    hook(0x215a664,'str r1,[sp]',f'''push {{ip}}; mrs ip,cpsr; {canonical('r1')}
        msr cpsr_f,ip; pop {{ip}}; str r1,[sp]''')
    hook(0x215a688,'ldr r1,[r0,#0xc3c]',f'ldr r1,={ORDER}; ldrb r1,[r1,r6]')
    # Native 20DCC30 counts IDs 0..3 to detect party changes. At this expanded
    # call site, compare against the six real actors with the same live/local
    # checks, rather than accepting a stale list or changing the global helper.
    check=cursor
    data=asm(f'''push {{r4-r10,lr}}; mov r4,r0; mov r5,r1
        ldr r6,={ORDER}; ldr r7,={COUNT}; ldrb r7,[r7]
        cmp r7,#6; movhi r0,#0; pophi {{r4-r10,pc}}
        mov r8,#0; mov r9,#0
      loop:
        cmp r8,r7; bhs done
        bl 0x0200f398; ldrb r1,[r6,r8]; bl 0x0200fe00
        cmp r0,#0; beq next
        cmp r5,#0; ldrne r1,[r0,#0x1c4]; cmpne r1,#0; bne next
        bl 0x02053c7c; cmp r0,#0; addne r9,r9,#1
      next:
        add r8,r8,#1; b loop
      done:
        cmp r9,r4; moveq r0,#1; movne r0,#0; pop {{r4-r10,pc}}
        .ltorg''',cursor)
    code.append((cursor,data));cursor+=len(data)
    direct(0x21637f4,'bl 0x020dcc30',f'bl {check}')
    direct(0x2163dc8,'bl 0x020dcc30',f'bl {check}')
    local=cursor
    data=asm('''cmp r1,#233; cmpne r1,#234; bne 0x02086f00
        push {r4,lr}; mov r4,r1; bl 0x0200f398; mov r1,r4
        bl 0x0200fe00; cmp r0,#0; popeq {r4,pc}
        ldr r0,[r0,#0x1c4]; cmp r0,#0; moveq r0,#1; movne r0,#0
        pop {r4,pc}''',cursor)
    code.append((cursor,data));cursor+=len(data)
    for at in (0x2153d5c,0x2153e4c,0x2153f2c,0x2153fe4,0x21540cc,
               0x21541ec,0x21542e0,0x215447c,0x21544a4,0x2154590,0x2154680,0x2163e08,0x215df74):
        direct(at,'bl 0x02086f00',f'bl {local}')
    consume=cursor
    data=asm('''cmp r0,#233; cmpne r0,#234; bne 0x020ddccc
        push {r4,r5,r6,lr}; sub sp,sp,#0xb0
        movs r4,r0; mov r6,r1; mov r5,r2; b 0x020ddd00''',cursor)
    code.append((cursor,data));cursor+=len(data)
    direct(0x215a840,'bl 0x020ddccc',f'bl {consume}')
    organize=cursor
    data=asm(f'''cmp r1,#0; bxeq lr; push {{r4-r6,lr}}
        ldr r4,={ORDER}; ldr r5,={COUNT}; ldrb r5,[r5]; cmp r5,#6; movhi r5,#0
        mov r2,#0; mvn r3,#0
      clear:
        str r3,[r1,r2,lsl #2]; add r2,r2,#1; cmp r2,#7; blo clear
        mov r2,#4; str r2,[r1]; mov r2,#0
      copy_org:
        cmp r2,r5; bhs org_end
        ldrb r3,[r4,r2]; add r6,r2,#1; str r3,[r1,r6,lsl #2]
        add r2,r2,#1; b copy_org
      org_end:
        pop {{r4-r6,pc}}; .ltorg''',cursor)
    code.append((cursor,data));cursor+=len(data)
    direct(0x2157424,'cmp r1,#0',f'b {organize}')
    assert cursor<FILTERED
    code.append((BASE+SIZE-16,GUARD))
    return code,patch


def run(emu):
    def read(a,n):return bytes(emu.memory.read(a,a+n,1,False))
    def write(a,b):emu.memory.write(a,a+len(b),1,b)
    code,patches=build()
    for _,a,new,old in patches:assert read(a,len(old))==old,(hex(a),read(a,len(old)).hex(),old.hex())
    for a,b in code:write(a,b)
    for _,a,new,old in patches:write(a,new)
    import importlib,party6_item_text
    importlib.reload(party6_item_text).run(emu)
    return {'experimental':True,'installed':False,'inventory_owners':6,'bag_id':4,
            'pending':['all-target effects','cold-boot ROM regression']}
