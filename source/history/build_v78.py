# Historical Water’s Edition patch source. See README.md in this directory.
"""Water's Edition v78: independent Half-Inch slots, individual drops, Thief targeting."""
from build_v77 import (ROOT,TARGET,original,ORIGINAL_SHA,Reader,pack32,stream,STAGE,
                       worker,safe_dir,stats,sha,read,write,U,MARK,fetch,asm,MAP)
from build_v76 import SLOT,bonus,HELP_TEXT,HELP,est
from build_v61 import parts
from build_v72 import lz,pad
from pathlib import Path
import ndspy.codeCompression,ndspy._common,os,struct
V77='7a70246a9df32e86c552bbb7d00c7b7bd727debff7c7a46ee302c88da4eb2458'
PREV=ROOT/'build/rollback/Dragon Quest IX - Water Mod v77.nds'
SRC=TARGET if sha(TARGET)==V77 else PREV
OUT=safe_dir(STAGE/'v78')
QA78=safe_dir(STAGE/'qa'/'loot78')
REPORT=ROOT/'build/party6/v78_release'
CANDIDATE=OUT/TARGET.name
# Static tail after the sparkle renderer (ends 0x27889d0), before v69's
# existing battle code at 0x2789000. The v69 battle hook also requires it.
START=MAP+0x8a00
WEIGHT=START
COUNT=START+0x100
REPEAT=START+0x140
CHECK=START+0x180
TAKE=START+0x1c0
NEXT=START+0x220
MESSAGE=START+0x280
IDS=START+0x340
DOUBLE=623
MSG='data/prm/actmsg.gp2'
LABELS={'fr':'Jusqu<1><`a> 2 objets. Voleur <x>1<,>25.',
        'en':'Up to 2 items. Thief <x>1.25.'}
SUCCESS={'fr':'Double vol<!> <Cap><DEF_ART_ACTOR> obtient le butin commun et <INDEF_ART_SGL_I_NAME>.',
         'en':'Double steal! <Cap><DEF_ART_ACTOR> takes the common item and <INDEF_ART_SGL_I_NAME>!'}
def blocks():
    # Keep the original eligibility, taunts, rank adjustments and Vanish
    # fallback. Scale all integer weights by four only when a Thief is
    # present, then subtract that actor's original weight once. r9 is the
    # pre-Vanish total. Preserve the native fallback interval exactly x4.
    yield WEIGHT,asm("""
        push {r4-r8,lr}
        add r6,sp,#0x20
        add r7,sp,#0x30
        mov r4,#0
        mov r8,#0
      scan:
        add r0,r6,r4,lsl #1
        ldrh r1,[r0]
        cmp r1,#3
        bls player
        cmp r1,#233
        cmpne r1,#234
        bne next
      player:
        bl 0x200f398
        add r1,r6,r4,lsl #1
        ldrh r1,[r1]
        bl 0x200fe78
        cmp r0,#0
        ldrne r0,[r0,#0x150]
        cmp r0,#0
        ldrne r0,[r0,#0x950]
        cmp r0,#5
        moveq r0,#1
        orreq r8,r8,r0,lsl r4
      next:
        add r4,r4,#1
        cmp r4,r5
        blo scan
        cmp r8,#0
        beq done
        lsl r9,r9,#2
        mov r4,#0
        mov r2,#1
      adjust:
        ldr r0,[r7,r4,lsl #2]
        lsl r1,r0,#2
        tst r8,r2,lsl r4
        subne r1,r1,r0
        subne r9,r9,r0
        str r1,[r7,r4,lsl #2]
        add r4,r4,#1
        cmp r4,r5
        blo adjust
      done:
        pop {r4-r8,lr}
        ldr r0,[sp]
        b 0x21550ec
    """,WEIGHT)
    # At this point the boss pass has ended. Its scratch word at sp+44
    # can be reused until the next player. Skip flee/ineligible counts.
    yield COUNT,asm("""
        mov ip,#0
        cmp r7,#0
        bne scroll
        subs ip,r1,r0
        movls ip,#0
      scroll:
        str ip,[sp,#0x44]
        cmp r1,r0
        bls 0x21f4b30
        b 0x21f495c
    """,COUNT)
    yield REPEAT,asm("""
        ldr ip,[sp,#0x44]
        cmp ip,#1
        subhi ip,ip,#1
        strhi ip,[sp,#0x44]
        bhi 0x21f495c
        ldr r0,[sp,#0x10]
        b 0x21f4b34
    """,REPEAT)
    # The vanilla slot byte is already OR'ed as bits 1/2 when the
    # results are collected. Retain the distinct quest/recovery branch.
    yield CHECK,asm("""
        mov ip,#1
        tst r0,ip,lsl r8
        b 0x21dfaac
    """,CHECK)
    # fp records a successful first grant during THIS use. sp+1c is
    # the vanilla roll eligibility flag. Value 2 selects our success
    # text only after two awards. Keep quantity in fp at exactly one.
    yield TAKE,asm("""
        cmp fp,#0
        movne ip,#2
        strne ip,[sp,#0x1c]
        ldrb ip,[r0,#0x3d]
        orr r2,r2,ip
        strb r2,[r0,#0x3d]
        mov fp,#1
        b 0x21dfc00
    """,TAKE)
    # Native grant and bestiary update clobber r5/r6, so restore
    # the table cursors before continuing to the second pre-drawn roll.
    yield NEXT,asm("""
        cmp r8,#0
        bne done
        cmp fp,#0
        beq done
        ldr r0,[sp,#0x18]
        cmp r0,#0
        bne done
        ldr r0,[r4,#0x148]
        add r5,r0,#2
        add r6,r0,#4
        b 0x21dfd70
      done:
        add r0,sp,#0x80
        b 0x21dfd88
    """,NEXT)
    yield MESSAGE,asm(f"""
        ldr r0,[sp,#0x1c]
        cmp r0,#2
        bne original
        bl 0x200f398
        bl 0x200fb10
        cmp r0,#1
        cmpne r0,#2
        bne original
        ldr r0,[r4,#0x148]
        ldrh r1,[r0,#4]
        ldr r2,={IDS}
        ldr r6,={DOUBLE}
      lookup:
        ldrh r3,[r2],#2
        cmp r3,#0
        ldreq r6,={DOUBLE}
        beq 0x21dfe0c
        add r6,r6,#1
        cmp r1,r3
        bne lookup
        b 0x21dfe0c
      original:
        ldr r0,[sp,#0x10]
        b 0x21dfdcc
        .ltorg
    """,MESSAGE)
HOOKS=[
    (0,0x21550e8,'ldr r0,[sp]',WEIGHT),
    (23,0x21f4954,'cmp r1,r0',COUNT),
    (23,0x21f4b30,'ldr r0,[sp,#0x10]',REPEAT),
    (24,0x21dfaa8,'cmp r0,#0',CHECK),
    (24,0x21dfbf8,'mov fp,#1',TAKE),
    (24,0x21dfd84,'add r0,sp,#0x80',NEXT),
    (24,0x21dfdc8,'ldr r0,[sp,#0x10]',MESSAGE)]
def common_ids(r):
    data=r.getFileByName('data/prm/mon_btldata.nat')
    rows=struct.iter_unpack('<HBBHH124x',data[4:])
    return sorted({c for _,x,y,c,d in rows if 1<=x<=6 and 1<=y<=6})
def messages(gp,r,ids):
    codec,content=est.archive(gp)
    assert codec==0 and len(content)==5
    start=struct.unpack_from('<H',gp,10)[0]*4
    prefix=bytearray(gp[:start])
    body=bytearray()
    labels=dict(est.archive(r.getFileByName('data/prm/itemdt.gp2'))[1])
    for i,(name,raw) in enumerate(content):
        n=U(raw,0)&4095
        size=U(raw,0)>>12
        old=est.nat(raw)
        assert len(raw)==4+8*n+size and U(raw,4+8*(n-1))==622
        lang=name[-6:-4]
        strings=bytearray(raw[4+8*n:])
        index=bytearray(raw[4:4+8*n])
        ref=next(U(raw,8+8*j) for j in range(n) if U(raw,4+8*j)==217)
        extra={}
        if lang in SUCCESS:
            d=labels['itemdt_'+lang+'.nat']
            titles={U(d,36+32*j)&65535:est.cstr(d,len(d)-U(d,8)+U(d,16+32*j))
                    for j in range(U(d,0)&4095) if U(d,16+32*j)!=0xffffffff}
        for j,ident in enumerate(([None]+ids) if lang in SUCCESS else []):
            key=DOUBLE+j
            pos=ref
            if lang in SUCCESS:
                label=SUCCESS[lang] if ident is None else (
                    ('Double vol! ' if lang=='fr' else 'Double steal! ')+titles[ident]+' + <SGL_I_NAME>.')
                pos=len(strings)
                strings.extend(label.encode()+b'\0')
                extra[str(key)]=label
            else:
                extra[str(key)]=old['217']
            index.extend(pack32(key,pos))
        data=pack32(len(strings)<<12|(len(index)//8))+index+strings
        assert len(data)<65536
        assert est.nat(data)=={**old,**extra}
        chunk=lz(data)
        a,b=struct.unpack_from('<II',prefix,28+12*i)
        struct.pack_into('<II',prefix,28+12*i,(a&0xff000000)|len(body)//4,(b&0xff000000)|len(chunk))
        body.extend(pad(chunk))
    struct.pack_into('<I',prefix,16,len(body)//4)
    return bytes(prefix+body)

def edits(src):
    assert sha(src)==V77
    rows=[]
    def change(pos,old,new,name):
        assert len(new)==len(old) and fetch(f,pos,len(old))==old,name
        if new!=old:rows.append((pos,old,new,name))
    def repack(r,lo,hi,i,blob,name):
        assert lo+len(blob)<=min(a for a,b in r.spans if a>=hi),(name,len(blob),hi-lo)
        room=max(hi-lo,len(blob))
        old=fetch(f,lo,room)
        assert old[hi-lo:]==b'\xff'*(room-hi+lo)
        change(lo,old,blob.ljust(room,b'\xff'),name)
        change(r.t+8*i+4,pack32(hi),pack32(lo+len(blob)),name+' FAT')
    with src.open('rb') as f:
        r=Reader(f)
        mark=r.spans[r.fs.idOf(MARK)][0]
        hooks=list(blocks())
        for i,(a,code) in enumerate(hooks):
            assert a+len(code)<=(hooks[i+1][0] if i+1<len(hooks) else IDS)
            change(mark+a-MAP,bytes(len(code)),code,hex(a))
        for oid in (0,23,24):
            tab=U(r.head,80)+32*oid
            info=struct.unpack('<8I',fetch(f,tab,32))
            lo,hi=r.spans[info[6]]
            old=fetch(f,lo,hi-lo)
            data=bytearray(ndspy.codeCompression.decompress(old) if oid==0 else old)
            assert len(data)==info[2] and info[7]>>24==int(oid==0)
            for mod,a,orig,target in HOOKS:
                if oid!=mod:continue
                off=a-info[1]
                before,after=asm(orig,a),asm(f'b {target}',a)
                assert data[off:off+4]==before,hex(a)
                if oid==0:data[off:off+4]=after
                else:change(lo+off,before,after,hex(a))
            if oid==0:
                enc=ndspy.codeCompression.compress(bytes(data))
                assert ndspy.codeCompression.decompress(enc)==data
                repack(r,lo,hi,info[6],enc,'weights')
                change(tab+28,pack32(info[7]),pack32(0x1000000+len(enc)),'overlay size')
        gp=r.getFileByName(HELP)
        start=r.spans[r.fs.idOf(HELP)][0]
        members=dict(est.archive(gp)[1])
        for lang,text in LABELS.items():
            raw=members['actexp_'+lang+'.nat']
            before=HELP_TEXT[lang][1]
            assert est.nat(raw)['165']==before and gp.count(raw)==1
            prev=before.encode()+b'\0'
            new=text.encode()+b'\0'
            assert len(new)<=len(prev) and raw.count(prev)==1,(lang,len(new),len(prev))
            change(start+gp.index(raw)+raw.index(prev),prev,new.ljust(len(prev),b'\0'),lang)
        i=r.fs.idOf(MSG)
        ids=common_ids(r)
        assert len(ids)==121 and min(ids)>0
        lookup=struct.pack('<122H',*ids,0)
        assert IDS+len(lookup)<MAP+0x9000
        change(mark+IDS-MAP,bytes(len(lookup)),lookup,'common item message keys')
        # Grow the message archive at its normal position, preserving
        # sector alignment and every byte of the remaining files.
        new=messages(r.getFileByName(MSG),r,ids)
        lo,hi=r.spans[i]
        end=(hi+511)&~511
        old=fetch(f,lo,end-lo)
        assert old[hi-lo:]==b'\xff'*(end-hi) and lo%512==0
        body=pad(new,512,b'\xff')
        shift=len(body)-len(old)
        assert shift>0 and shift<16384
        rows.append((lo,old,body,'localized items'))
        for j,(x,y) in enumerate(r.spans):
            if j==i:
                change(r.t+8*j,pack32(x,y),pack32(x,x+len(new)),'message location')
            elif x>=end:
                change(r.t+8*j,pack32(x,y),pack32(x+shift,y+shift),'FAT '+str(j))
            else:assert y<=lo
        h=bytearray(r.head)
        assert U(h,128)==U(h,0x1000) and U(h,128)+shift<2**(17+h[0x14])
        for at in (128,0x1000):struct.pack_into('<I',h,at,U(h,at)+shift)
        struct.pack_into('<H',h,0x15e,ndspy._common.crc16(h[:0x15e]))
        change(0,r.head,bytes(h),'Nitro header')
    return sorted(rows)

def plan(src):
    return [(pos,len(old),new) for pos,old,new,_ in edits(src)]
