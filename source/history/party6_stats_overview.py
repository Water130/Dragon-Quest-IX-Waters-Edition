# Historical Water’s Edition patch source. See README.md in this directory.
"""Six narrow native windows for the field statistics overview.

Keep the original font and values. Native window handles remain bounded by
the existing twelve-slot pool. Only the overview uses the added window IDs.
"""
import json,struct
from build_mod import ROOT,asm
import party6_field_stats as selector

BASE=0x21753c0
SIZE=0x4000
DEFS=BASE+0x800
PALETTES=BASE+0xa00
FR=BASE+0x1000
EN=BASE+0x1400
FIRST=BASE+0x2000
SECOND=BASE+0x2100
STRINGS=BASE+0x2200
GUARD=b'P6-STATS-ALL-END'

# Added abbreviations are supplied together in both languages. Vocation labels
# below retain the original localized wording, with a line break when needed.
LABELS={'fr':{'hp':'PV','mp':'PM','level':'Niv.','attack':'Att.','defence':"D<'e>f.",'agility':'Agi.'},
        'en':{'hp':'HP','mp':'MP','level':'Lv.','attack':'Atk.','defence':'Def.','agility':'Agi.'}}


def template(lang):
    t=LABELS[lang]
    return ("<SDRC=14,2,2,36,14><SDRC=1,6,2,28,14>"
        "<LINEX=15,19,36,32><LINEX=15,19,36,57><LINE=16><LINE=64><LINE=103>"
        "<XY=%d,4><str_1>"
        f"<XY=3,107>{t['attack']}<XY=3,118>{t['defence']}<XY=3,129>{t['agility']}"
        f"<XY=3,28>{t['hp']}<XY=3,53>{t['mp']}<XY=5,94>{t['level']}"
        "<XY=%d,66><str_2><str_4><XY=16,84><str_3>"
        "<XY=13,21><val_1><XY=13,33><val_2><XY=13,46><val_3><XY=13,58><val_4>"
        "<XY=16,94><val_5><XY=13,108><val_6><XY=13,119><val_7><XY=13,130><val_8>").encode()+b'\0'


def build():
    code=[];patch=[];cursor=BASE
    raw=(ROOT/'analysis/overlay_002.bin').read_bytes();rb=0x21536e0
    def direct(at,old,new):patch.append(('overlay2',at,asm(new,at),asm(old,at)))
    def hook(at,old,body):
        nonlocal cursor
        data=asm(body+f'; b {at+4}; .ltorg',cursor)
        code.append((cursor,data));direct(at,old,f'b {cursor}');cursor+=len(data)
    def compact(reg):return f'cmp {reg},#233; moveq {reg},#4; cmp {reg},#234; moveq {reg},#5'
    hook(0x215e44c,'push {r4-r11,lr}',f'''push {{r0-r3,ip}}
        ldr r0,=0x050000c0; ldr r1,=0x05000140; mov r2,#16
      palette:
        ldrh r3,[r0],#2; strh r3,[r1]; strh r3,[r1,#32]
        add r1,r1,#2; subs r2,r2,#1; bne palette
        ldr r0,=0x0500015c; ldr r1,={232//8 | (96//8)<<5 | (48//8)<<10}; strh r1,[r0]
        ldr r1,={80//8 | (184//8)<<5 | (80//8)<<10}; strh r1,[r0,#32]
        pop {{r0-r3,ip}}; push {{r4-r11,lr}}''')
    # Six output bytes fit in the original SP+1d..22 local array.
    direct(0x215e48c,'bl 0x020dc4e0',f'bl {selector.BASE}')
    direct(0x2165208,'bl 0x020dc438',f'bl {selector.BASE+0x180}')
    hook(0x215e49c,'sub r8,r1,r0,lsl #2','add r8,r0,r0,lsl #2; rsb r8,r8,#32; asr r8,r8,#1')
    direct(0x215e5c0,'add r8,r8,#8','add r8,r8,#5')
    for at,reg,ptr,index in [(0x215e4b4,'r2','r0','r9'),(0x215e5f4,'r1','r4','r5')]:
        direct(at,f'ldrsb {reg},[{ptr},{index}]',f'ldrb {reg},[{ptr},{index}]')
    for at,reg,ptr,off in [(0x215e4c8,'r1','r5',0x20),(0x215e524,'r0','r5',0x20),
                           (0x215e600,'r2','r7',0x20),(0x215e668,'r1','r1',0x20)]:
        direct(at,f'ldrsb {reg},[{ptr},#{off}]',f'ldrb {reg},[{ptr},#{off}]')
    hook(0x215e4d0,'add r1,r1,#0x2c',compact('r1')+'; add r1,r1,#0x2c')
    hook(0x215e528,'add r0,r0,#0x2c',compact('r0')+'; add r0,r0,#0x2c')
    hook(0x215e604,'add r1,r2,#6',compact('r2')+'; add r1,r2,#6')
    direct(0x215e538,'cmp r0,#3','cmp r0,#5')
    direct(0x2164fa4,'cmp r9,#4','cmp r9,#6')
    for at,reg in [(0x215e6ac,'r0'),(0x215e798,'r1')]:
        direct(at,f'rsb {reg},r0,#0x40',f'rsb {reg},r0,#0x28')
    hook(0x215e6b4,'asr r7,r0,#1','asr r7,r0,#1; cmp r7,#2; movlt r7,#2')
    # Definitions are a native terminated array, enlarged only by IDs 30 and 31.
    defs=bytearray(raw[0x216cb48-rb:0x216cc7c-rb])
    for off in range(0,len(defs),7):
        if 44<=defs[off]<=47:defs[off+3]=5
    defs+=bytes([48,1,1,5,18,10,1,49,1,1,5,18,10,1,255,1,1,1,1,1,1])
    code.append((DEFS,bytes(defs)))
    patch.append(('overlay2',0x215bf30,struct.pack('<I',DEFS),struct.pack('<I',0x216cb48)))
    code.append((PALETTES,struct.pack('<6H',6,7,8,9,10,11)))
    patch.append(('overlay2',0x21650cc,struct.pack('<I',PALETTES),struct.pack('<I',0x216cca4)))
    code.extend([(FR,template('fr')),(EN,template('en'))])
    assert len(template('fr'))<=0x400 and len(template('en'))<=0x400
    # Preserve the font's bound variables while choosing both localized layouts.
    hook(0x215e8b8,'mov r1,r0',f'''push {{r0,r2,r3,ip,lr}}
        bl 0x0200f398; bl 0x0200fb10; cmp r0,#2
        ldreq r1,={FR}; ldrne r1,={EN}; pop {{r0,r2,r3,ip,lr}}''')
    # Read the same vanilla localized vocation entries used by the game.
    loc=json.loads((ROOT/'analysis/skill_text/localized.json').read_text(encoding='utf-8'))
    tables=[];blob=bytearray();address=STRINGS
    for lang in ('en','fr'):
        entries=loc[f'str_sta_{lang}.bin']
        first=[];second=[]
        for job in range(13):
            name=entries['512'] if job==0 else entries[str(498+job)]
            line1,line2,x=name,'',0
            if name=='Martial Artist':line1,line2,x='Martial','Artist',8
            if name=='Armamentalist':line1,line2,x='Arma-','mentalist',3
            if name=='Artiste martial':line1,line2,x='Artiste','martial',6
            if name=='Armagicien':line1,line2,x='Arma-','gicien',8
            if name=='Troubadour':line1,line2,x='Trouba-','dour',10
            if name=='Gladiateur':line1,line2,x='Gladia-','teur',11
            for dest,string in ((first,line1),(second,f'<XY={x},76>{line2}' if line2 else '')):
                dest.append(address+len(blob));blob.extend(string.encode()+b'\0')
        tables.append((first,second))
    code.extend([(FIRST,struct.pack('<26I',*(tables[0][0]+tables[1][0]))),
                 (SECOND,struct.pack('<26I',*(tables[0][1]+tables[1][1]))),(STRINGS,bytes(blob))])
    # r8 is the native vocation ID, r0 the original vocation label. Both the
    # cached text and its native width measurement use our first line.
    hook(0x215e78c,'mov r1,#0',f'''push {{r2,r3,ip,lr}}
        bl 0x0200f398; bl 0x0200fb10; cmp r0,#2
        mov r2,r8; addeq r2,r2,#13
        ldr r3,={FIRST}; ldr r0,[r3,r2,lsl #2]
        mov r1,#0; pop {{r2,r3,ip,lr}}''')
    # Bind the second line to unused str_4 immediately before template lookup.
    hook(0x215e8ac,'add r0,r10,#0x20',f'''push {{r1-r3,r5,ip,lr}}
        bl 0x0200f398; bl 0x0200fb10; mov r5,r0
        add r0,r10,#0x1c00; ldrb r1,[r0,#0x20]
        bl 0x0200f398; bl 0x0200ff2c; ldr r0,[r0,#0x150]; ldr r2,[r0,#0x950]
        cmp r5,#2; addeq r2,r2,#13
        ldr r0,={SECOND}; ldr r2,[r0,r2,lsl #2]; mov r0,r4; mov r1,#3
        bl 0x02046584; pop {{r1-r3,r5,ip,lr}}; add r0,r10,#0x20''')
    assert cursor<=DEFS,(hex(cursor),hex(DEFS))
    assert STRINGS+len(blob)<BASE+SIZE-16
    code.append((BASE+SIZE-16,GUARD))
    return code,patch


def run(emu):
    def read(a,n):return bytes(emu.memory.read(a,a+n,1,False))
    def write(a,b):emu.memory.write(a,a+len(b),1,b)
    code,patch=build()
    for module,a,new,old in patch:assert read(a,len(old))==old,(hex(a),read(a,len(old)).hex(),old.hex())
    for a,b in code:write(a,b)
    for module,a,new,old in patch:write(a,new)
    return {'prototype':True,'columns':6,'native_font':True,'native_window_pool_unchanged':True}
