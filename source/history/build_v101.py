# Historical Water’s Edition patch source. See README.md in this directory.
"""Water's Edition v101. Replay the Priest's secondary recovery through the native battle log.
Only the Martial Artist's counter gets the new message. Keep Counter Wait untouched.
"""
from build_v100 import *
from build_v78 import MSG,lz,pad
V100='80fdeb176044330fd2c1974fe639509314f639fcd0031e74994e53e27e666070'
OUT=safe_dir(STAGE/'v101')
QA=safe_dir(STAGE/'qa'/'v101')
CANDIDATE=OUT/TARGET.name
MANIFEST=OUT/'candidate.json'
REPORT=ROOT/'build/party6/v101_release'
PREV=ROOT/'build/rollback/Dragon Quest IX - Water Mod v100.nds'
PRIOR=ROOT/'build/party6/v100_release/manifest.json'
SOURCES=['build_v101.py','build_v100.py','build_v79.py','combat79.inc','build_v78.py']
TEXT={'fr':'Artiste martial\n<Cap><DEF_ART_TARGET> esquive et riposte<!>',
      'en':'Martial Artist\n<Cap><DEF_ART_TARGET> dodges and counters!'}
KEY=900
BASE101=0x27c8400
PEND=BASE101+0x500
COUNTERS=PEND+0x10
CAPTURE=BASE101
APPEND=BASE101+0x100
MARK101=BASE101+0x300
RESET=BASE101+0x340
DISPLAY=BASE101+0x380
PRELOAD=BASE101+0x400
CANCEL=BASE101+0x480
def sections():
    # r9=action context, r7=recipient. Keep the existing choice, cap and
    # setter. Save the actual gain, which may be lower than the nominal half.
    yield CAPTURE,asm(f"""
        push {{r3,r4,r5,lr}}
        ldr r4,={PEND}
        mov r5,#0
        str r5,[r4]
        add r5,r0,#0x8000
        ldrb ip,[r5,#0xe01]
        cmp ip,#135
        bhs full
        ldrb ip,[r5,#0xe02]
        cmp ip,#254
        bhs full
        ldrb ip,[r5,#0xe03]
        cmp ip,#250
        bhs full
        blx r6
        ldr r3,[sp]
        ldrh r1,[r3]
        cmp r1,#0
        beq full
        ldr r2,[r9,#12]
        str r2,[r4]
        str r7,[r4,#4]
        str r1,[r4,#8]
      full:
        pop {{r3,r4,r5,pc}}
        .ltorg
    """,CAPTURE)
    # This point is after the primary target AND its result are committed.
    # Replay an ordinary group-heal recipient with its own status, real HP
    # and MP, healing flag 38 and normal recovery message 22. No second cast.
    yield APPEND,asm(f"""
        strb r1,[r0,#0xe01]
        push {{r0-r8,lr}}
        ldr r7,={PEND}
        ldr r2,[r7]
        cmp r2,#0
        beq done
        ldr r3,[sl,#12]
        cmp r2,r3
        bne done
        mov r2,#0
        str r2,[r7]
        ldr r8,[sl,#16]
        mov r0,r8
        ldr r1,[r7,#4]
        bl 0x21536e0
        movs r6,r0
        beq done
        mov r0,r8
        bl 0x215e938
        movs r4,r0
        beq done
        bl 0x215fef0
        mov r0,#0
        str r0,[r4,#0x20]
        ldr r1,[r7,#4]
        strh r1,[r4,#14]
        mov r0,#1
        strb r0,[r4,#0x17]
        mov r0,r8
        bl 0x215e958
        movs r5,r0
        beq done
        mov r0,r8
        mov r1,r5
        mov r2,#22
        bl 0x215a88c
        sub sp,sp,#16
        mov r0,#0
        str r0,[sp]
        str r0,[sp,#8]
        mov r0,#0x40
        str r0,[sp,#4]
        mov r0,r8
        mov r1,r5
        mov r2,r6
        ldr r3,[r7,#8]
        rsb r3,r3,#0
        bl 0x215cd44
        add sp,sp,#16
        mov r0,r4
        mov r1,r5
        mov r2,#0
        bl 0x215ffc4
        mov r0,sb
        mov r1,r4
        bl 0x21600cc
        add r2,r8,#0x8000
        ldrb r0,[r2,#0xe02]
        add r0,r0,#1
        strb r0,[r2,#0xe02]
        ldrb r0,[r2,#0xe01]
        add r0,r0,#1
        strb r0,[r2,#0xe01]
      done:
        pop {{r0-r8,lr}}
        b 0x21ecf6c
        .ltorg
    """,APPEND)
    # Keep one exact result pointer per combatant. Six entries, cleared
    # with the existing once-per-turn mask, no marker on a natural counter.
    yield MARK101,asm(f"""
        ldr ip,={COUNTERS}
        cmp r8,#4
        strlo r0,[ip,r8,lsl #2]
        subhs ip,ip,#916
        strhs r0,[ip,r8,lsl #2]
        bx r3
        .ltorg
    """,MARK101)
    yield RESET,asm(f"""
        str r2,[r0,#12]
        push {{ip}}
        ldr ip,={COUNTERS}
        .rept 6
        str r2,[ip],#4
        .endr
        pop {{ip}}
        b 0x27c81e0
        .ltorg
    """,RESET)
    for addr,resume in [(DISPLAY,0x21d93dc),(PRELOAD,0x21ea2a4)]:
        yield addr,asm(f"""
            push {{r0,r2,r3,ip,lr}}
            ldr r2,={COUNTERS}
            mov r3,#6
          loop:
            ldr ip,[r2],#4
            cmp r6,ip
            beq found
            subs r3,r3,#1
            bne loop
            b normal
          found:
            sub sp,sp,#4
            bl 0x200f398
            bl 0x200fb10
            add sp,sp,#4
            cmp r0,#1
            cmpne r0,#2
            moveq r1,#{KEY}
            beq finish
          normal:
            mov r1,#440
          finish:
            pop {{r0,r2,r3,ip,lr}}
            b {resume}
            .ltorg
        """,addr)
    yield CANCEL,asm(f"""
        mov r0,#0
        ldr ip,={PEND}
        str r0,[ip]
        b 0x27c81f0
        .ltorg
    """,CANCEL)

def compact101(data):
    # A backwards cost pass chooses short matches when they let the next
    # match cover more text. No change to archive layout or decoder.
    n=len(data)
    cost=[0]*(n+1)
    tokens=[None]*n
    for i in range(n-1,-1,-1):
        chosen=(1,0)
        best=9+cost[i+1]
        for j in range(3,min(18,n-i)+1):
            k=data.rfind(data[i:i+j],max(0,i-4096),i)
            if k<0:break
            if 17+cost[i+j]<=best:
                chosen=(j,i-k)
                best=17+cost[i+j]
        cost[i]=best
        tokens[i]=chosen
    out=bytearray(pack32(n*8+1))
    i=0
    while i<n:
        idx=len(out)
        out.append(0)
        for bit in range(7,-1,-1):
            if i>=n:break
            length,dist=tokens[i]
            if length==1:out.append(data[i])
            else:
                out[idx]|=1<<bit
                out.extend(struct.pack('>H',((length-3)<<12)|(dist-1)))
            i+=length
    return bytes(out)

def archive101(gp):
    codec,content=est.archive(gp)
    assert codec==0 and len(content)==5
    start=struct.unpack_from('<H',gp,10)[0]*4
    prefix=bytearray(gp[:start])
    body=bytearray()
    for i,(name,raw) in enumerate(content):
        n=U(raw,0)&4095
        lang=name[-6:-4]
        a,b=struct.unpack_from('<II',prefix,28+12*i)
        if lang in TEXT:
            old=est.nat(raw)
            assert U(raw,4+8*(n-1))<KEY
            tail=raw[4+8*n:]
            newstrings=tail+TEXT[lang].encode('ascii')+b'\0'
            data=pack32((len(newstrings)<<12)|(n+1))+raw[4:4+8*n]+pack32(KEY,len(tail))+newstrings
            assert len(data)<65536 and est.nat(data)=={**old,str(KEY):TEXT[lang]}
            chunk=compact101(data)
        else:
            pos=start+4*(a&0xffffff)
            chunk=gp[pos:pos+(b&0xffffff)]
        struct.pack_into('<II',prefix,28+12*i,(a&0xff000000)|len(body)//4,(b&0xff000000)|len(chunk))
        body.extend(pad(chunk))
    struct.pack_into('<I',prefix,16,len(body)//4)
    output=bytes(prefix+body)
    for (n,d),(nk,dk) in zip(content,est.archive(output)[1]):
        assert n==nk
        if n[-6:-4] not in TEXT:assert d==dk
        else:assert est.nat(dk)=={**est.nat(d),str(KEY):TEXT[n[-6:-4]]}
    return output

def edits(source):
    assert sha(source)==V100 and sha(original())==ORIGINAL_SHA
    off,arm,img,_=parts(source)
    sect,=[s for s in img.sections if s.ramAddress==0x27b0000]
    assert arm.count(bytes(sect.data))==1
    pos=off+arm.index(bytes(sect.data))-sect.ramAddress
    changes=[]
    with source.open('rb') as f:
        r=Reader(f)
        def put(at,old,new):
            assert fetch(f,at,len(old))==old and old!=new and len(new)==len(old)>0,hex(at)
            changes.append((at,len(old),new))
        def hook(a,old,new,idx=None):
            if idx is None:loc=pos+a
            else:
                inf=struct.unpack('<8I',fetch(f,U(r.head,80)+idx*32,32))
                assert inf[7]>>24==0 and inf[1]<=a<inf[1]+inf[2]
                loc=r.spans[inf[6]][0]+a-inf[1]
            put(loc,asm(old,a),asm(new,a))
        assert fetch(f,pos+BASE101,0x540)==bytes(0x540)
        last=BASE101
        for a,b in sections():
            assert last<=a and a+len(b)<=PEND,(hex(a),len(b))
            put(pos+a,bytes(len(b)),b)
            last=a+len(b)
        hook(0x27b18e8,'blx r6',f'bl {CAPTURE}')
        hook(0x21ecf68,'strb r1,[r0,#0xe01]',f'b {APPEND}',24)
        hook(0x27c81ec,'mov r0,#0',f'b {CANCEL}')
        hook(0x27b14f0,'blx r3',f'bl {MARK101}')
        hook(0x27c81dc,'str r2,[r0,#12]',f'b {RESET}')
        hook(0x21d93d8,'mov r1,#440',f'b {DISPLAY}',25)
        hook(0x21ea2a0,'mov r1,#440',f'b {PRELOAD}',25)
        ix=r.fs.idOf(MSG)
        lo,hi=r.spans[ix]
        output=archive101(r.getFileByName(MSG))
        room=max(len(output),hi-lo)
        assert lo+room<=min(a for a,b in r.spans if a>=hi),len(output)
        old=fetch(f,lo,room)
        assert old[hi-lo:]==b'\xff'*(room-hi+lo)
        put(lo,old,output.ljust(room,b'\xff'))
        if lo+len(output)!=hi:put(r.t+8*ix+4,pack32(hi),pack32(lo+len(output)))
    return sorted(changes)
