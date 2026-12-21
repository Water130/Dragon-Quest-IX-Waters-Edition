# Historical Water’s Edition patch source. See README.md in this directory.
"""Bounded local-party lists for church, inn and shop dialogues.

Small adapters occupy inventoried zero padding in overlay 3's mod-owned tail.
The shop gets a private seven-word list after its original object; its original
count and UI state retain their offsets. Native text and navigation are reused.
"""
import struct
from build_mod import ROOT,asm

SIDE=0x23dbf00
INN_LIST=0x2184200
INN_COUNT=INN_LIST+8
# Verified gaps between generated functions; never native code or cache data.
GAPS=((0x2180e48,0x2180f40),(0x2180fec,0x2181140),
      (0x21815c4,0x2181640),(0x2181660,0x21816c0),
      (0x21816e4,0x2181740),(0x21817f0,0x2181940),
      (0x21819b4,0x2181a40),(0x2181a84,0x2181ac0),
      (0x2181afc,0x2181b40),(0x2181ccc,0x2181d40),
      (0x2183d2c,0x2184030),(0x2184090,0x2184200))

SHOP_LIST_SITES=(0x2174298,0x2174330,0x2174358,0x21743bc,0x21743c4,
    0x21743cc,0x2175eb4,0x2176bac,0x2176bcc,0x21770b4,
    0x2177390,0x21773c0,0x21778b8,0x21778e8,0x217944c,
    0x21794f4,0x21797fc,0x21798a4,0x2179edc)

def build():
    code=[];patch=[];gaps=[list(x) for x in GAPS]
    raw=(ROOT/'analysis/overlay_003.bin').read_bytes()
    def emit(source):
        for g in gaps:
            at=g[0];data=asm(source+'; .ltorg',at)
            if at+len(data)<=g[1]:
                g[0]+=len(data);code.append((at,data));return at
        raise AssertionError(('NPC menu adapters exceed audited padding',len(data)))
    def data_emit(data):
        data=data+bytes((-len(data))%4)
        for g in gaps:
            at=g[0]
            if at+len(data)<=g[1]:
                g[0]+=len(data);code.append((at,data));return at
        raise AssertionError(('NPC menu data exceeds audited padding',len(data)))
    def direct(at,old,new,target='overlay3'):
        patch.append((target,at,asm(new,at),asm(old,at)))
    def hook(at,old,body):
        dest=emit(body+f'; b {at+4}');direct(at,old,f'b {dest}');return dest
    collect=emit(f'''ldr ip,={SIDE}; ldrb r2,[ip,#7]; cmp r2,#1; bne native;
        ldrb r2,[ip,#6]; cmp r2,#6; bhi native; mov r0,#0;
      copy: cmp r0,r2; bxhs lr; ldrb r3,[ip,r0]; strb r3,[r1,r0];
        add r0,r0,#1; b copy;
      native: b 0x20114a4''')
    # 591..594 was the native array; 595..597 is unused padding before 598.
    # All name/status/fee readers are unsigned and use the dynamic count.
    direct(0x2158cd0,'cmp r2,#4','cmp r2,#6')
    direct(0x2159ae4,'bl 0x20114a4',f'bl {collect}')
    # The inn's old four-byte array ends immediately before its price fields.
    # Keep an independent stable list, including only living permanent actors.
    inn=emit(f'''push {{r4-r8,lr}}; sub sp,sp,#8; mov r8,r0;
        bl 0x200f398; mov r5,r0; mov r1,sp; bl {collect}; mov r6,r0;
        ldr r4,={INN_LIST}; mvn r1,#0; str r1,[r4]; str r1,[r4,#4];
        mov r7,#0; strb r7,[r8,#0x3c3];
      next: cmp r7,r6; bhs done; ldrb r1,[sp,r7]; mov r0,r5;
        bl 0x200ff2c; cmp r0,#0; beq advance; ldr r0,[r0,#0x130];
        ldrh r0,[r0,#4]; cmp r0,#0; beq advance;
        ldrb r2,[r8,#0x3c3]; ldrb r1,[sp,r7]; strb r1,[r4,r2];
        add r2,r2,#1; strb r2,[r8,#0x3c3];
      advance: add r7,r7,#1; b next;
      done: ldrb r0,[r8,#0x3c3]; strb r0,[r4,#8];
        add sp,sp,#8; pop {{r4-r8,pc}}''')
    direct(0x215e1ec,'push {r3,r4,r5,r6,r7,r8,sb,lr}',f'b {inn}')
    hook(0x215d75c,'add r4,sl,#0x3c4',f'ldr r4,={INN_LIST}')
    hook(0x215d7b0,'cmp r8,#4',f'push {{ip}}; ldrb ip,[r4,#8]; cmp r8,ip; pop {{ip}}')
    direct(0x215d774,'bl 0x200ffa4','bl 0x200fd80')
    code.append((INN_LIST,b'\xff'*8+bytes(4)))
    # Shop's constructor reserves 0x1050 bytes; append 0x20 for six IDs and a
    # sentinel. Existing filter may read one extra word when shifting a row.
    patch.append(('overlay17',0x21b2f00,struct.pack('<I',0x1070),struct.pack('<I',0x1050)))
    # Private candidate budget, to be certified against native allocation
    # traces for every shop mode before delivery. Six field models leave less
    # than the original 0x32000 arena, so the stock request never opens the UI.
    direct(0x21b2d5c,'mov r1,#0x32000','mov r1,#0x28800','overlay17')
    direct(0x21b2d80,'mov r2,#0x32000','mov r2,#0x28800','overlay17')
    patch.append(('overlay17',0x21b2ef8,struct.pack('<I',0x2a020),struct.pack('<I',0x33820)))
    # Native four-member control measured the six subarena high-water marks.
    # Keep the tight model arena (0x1e00) intact; reduce only measured slack.
    # These budgets remain experimental until FR/EN shopping paths pass.
    # Reserve the separate native 0x1800 item-description bitmap as well.
    # Observed peaks: 1532c, 18d8, 1dcc, 170, 8690, 4ea8 bytes.
    for at,old,new in ((0x217410c,0x16a66,0x15400),
                       (0x2180a90,0x2800,0x1a00),
                       (0x2180a9c,0x9800,0x8800),
                       (0x2180aa0,0x6000,0x5000)):
        patch.append(('overlay3',at,struct.pack('<I',new),struct.pack('<I',old)))
    direct(0x21742a0,'cmp r2,#5','cmp r2,#7')
    direct(0x2174314,'bl 0x20114a4',f'bl {collect}')
    for at in SHOP_LIST_SITES:
        old=raw[at-0x21536e0:at-0x21536e0+4];word=struct.unpack('<I',old)[0]
        assert word&0xfff==0x1c,hex(at)
        patch.append(('overlay3',at,struct.pack('<I',(word&~0xfff)|0x50),old))
    from party6_shop_ui import extend
    extend(emit,data_emit,direct,hook)
    return code,patch
