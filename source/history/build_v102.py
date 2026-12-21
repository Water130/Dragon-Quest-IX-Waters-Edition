# Historical Water’s Edition patch source. See README.md in this directory.
"""Water's Edition v102. Give only the shared heal a separate battle message."""
from build_v101 import *

V101='705674206af1531de0ac78f5fad277416bd2bb0a694c93ce9d941e9f93c73d8b'
OUT=safe_dir(STAGE/'v102')
QA=safe_dir(STAGE/'qa'/'v102')
CANDIDATE=OUT/TARGET.name
MANIFEST=OUT/'candidate.json'
REPORT=ROOT/'build/party6/v102_release'
PREV=ROOT/'build/rollback/Dragon Quest IX - Water Mod v101.nds'
PRIOR=ROOT/'build/party6/v101_release/manifest.json'
SOURCES=['build_v102.py','build_v101.py','build_v100.py','build_v78.py']
SHARED=904
# Only named party members can receive the passive. Keep elision for
# names starting with a vowel. Omit the monster article and gender cases.
LABELS102={
    'fr':"Les blessures <IF_VOWEL_FR_TARGET>d<1><ELSE_CONSONANT_FR_TARGET>de <ENDIF_VOWEL_FR_TARGET><TARGET> sont aussi gu<'e>ries.",
    'en':"<Cap><DEF_ART_TARGET><1>s wounds are also healed."}

def archive102(gp):
    codec,content=est.archive(gp)
    assert codec==0 and len(content)==5
    start=struct.unpack_from('<H',gp,10)[0]*4
    prefix=bytearray(gp[:start])
    body=bytearray()
    for i,(name,raw) in enumerate(content):
        n=U(raw,0)&4095
        lang=name[-6:-4]
        a,b=struct.unpack_from('<II',prefix,28+12*i)
        old=est.nat(raw)
        assert U(raw,4+8*(n-1))<SHARED
        tail=raw[4+8*n:]
        assert len(tail)==U(raw,0)>>12
        if lang in LABELS102:
            pos=len(tail)
            tail+=LABELS102[lang].encode('ascii')+b'\0'
        else:
            pos,=[U(raw,8+8*j) for j in range(n) if U(raw,4+8*j)==22]
        data=pack32((len(tail)<<12)|(n+1))+raw[4:4+8*n]+pack32(SHARED,pos)+tail
        assert len(data)<65536
        chunk=compact101(data)
        struct.pack_into('<II',prefix,28+12*i,(a&0xff000000)|len(body)//4,(b&0xff000000)|len(chunk))
        body.extend(pad(chunk))
        worker.check()
    struct.pack_into('<I',prefix,16,len(body)//4)
    output=bytes(prefix+body)
    for (name,old),(k,new) in zip(content,est.archive(output)[1],strict=True):
        assert name==k
        labels=est.nat(old)
        assert est.nat(new)=={**labels,str(SHARED):LABELS102.get(name[-6:-4],labels['22'])}
    return output

def edits(source):
    assert sha(source)==V101 and sha(original())==ORIGINAL_SHA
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
        body=dict(sections())[APPEND]
        assert fetch(f,pos+APPEND,len(body))==body
        at=APPEND+0x88
        assert fetch(f,pos+at+4,4)==asm('bl 0x215a88c',at+4)
        put(pos+at,asm('mov r2,#22',at),asm(f'mov r2,#{SHARED}',at))
        ix=r.fs.idOf(MSG)
        lo,hi=r.spans[ix]
        output=archive102(r.getFileByName(MSG))
        room=max(len(output),hi-lo)
        assert lo+room<=min(a for a,b in r.spans if a>=hi),len(output)
        old=fetch(f,lo,room)
        assert old[hi-lo:]==b'\xff'*(room-hi+lo)
        put(lo,old,output.ljust(room,b'\xff'))
        if lo+len(output)!=hi:put(r.t+8*ix+4,pack32(hi),pack32(lo+len(output)))
    return sorted(changes)
