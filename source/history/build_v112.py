# Historical Water’s Edition patch source. See README.md in this directory.
from preimages import expected_hex
"""v112. Use the actual map at Stornway and the saved story milestone everywhere afterwards."""
from build_v111 import *
import ndspy.code
V111='9d27ae0dfcdb7bce93f0c1b405662744aa8f196f99060489b8cded8469c5db75'
OUT=safe_dir(STAGE/'v112')
QA=safe_dir(STAGE/'qa'/'v112')
CANDIDATE=OUT/TARGET.name
MANIFEST=OUT/'candidate.json'
REPORT=ROOT/'build/party6/v112_release'
PREV=ROOT/'build/rollback/Dragon Quest IX - Water Mod v111.nds'
PRIOR=ROOT/'build/party6/v111_release/manifest.json'
SOURCES=['build_v112.py','build_v111.py','build_v85.py','build_v105.py','build_v82.py']
GATE112=0x23d2000
PRIOR_GATE=bytes.fromhex(
    expected_hex(104, "d5f1fcea32c08f252fe4769da6a14ee841b151652d78e200877af418255cfe16"))
ORDINARY112=[150,120,140,125,130,140]
BOSS112=[250,120,200,200,130,150]
METAL112={3:4,27:8,76:6,77:5,181:16,185:20,242:20,294:8,295:16,296:20,297:4}
# Reserved tail of the v93 menu payload, before its 0x27b37f0 bridge.
REGION112=0x27b3600
BASE_HP112=0x27b3700
FORM_HP112=0x27b3720
RATE_HP112=0x27b3740
LOCAL112=[[1100,1112],[7100,7105],[15300,15300],[20001,20001],[20043,20043],[20101,20102]]
EARLY112=[[100,198],[5200,5400],[7200,14999],[15500,15600],[20002,20099],[40001,40512],[50101,50523]]

def gate112():
    # +0x566 is often zero after loading inside. +0x5cb0 is the saved
    # chapter. Use the actual map (+0x8018) even before the inn event.
    # Check Angel Falls first, regardless of story or field history.
    def ranges(items,label):
        return '\n'.join(f'ldr r3,={low}\nsub r2,r1,r3\ncmp r2,#{high-low+1}\nblo {label}'
            if high!=low else f'ldr r3,={low}\ncmp r1,r3\nbeq {label}' for low,high in items)
    early='\n'.join(f'.word {low+((high-low)<<16)}' for low,high in EARLY112)
    return asm(f"""
        push {{r4,lr}}
        bl 0x200f398
        cmp r0,#0
        beq off
        add r2,r0,#0x8000
        ldrh r1,[r2,#0x18]
        {ranges(LOCAL112,'off')}
        add r2,r0,#0x5000
        ldr r2,[r2,#0xcb0]
        cmp r2,#3
        bhs on
        adr r3,early
        mov ip,#{len(EARLY112)}
      next_zone:
        ldrh r2,[r3],#2
        ldrh r0,[r3],#2
        sub r2,r1,r2
        cmp r2,r0
        bls on
        subs ip,ip,#1
        bne next_zone
      off:
        mov r0,#0
        pop {{r4,pc}}
      on:
        mov r0,#1
        pop {{r4,pc}}
      early:
        {early}
        .ltorg
    """,REGION112)

def hooks112():
    yield REGION112,BASE_HP112,gate112()
    # base_stats: r1 points to record+0x2c. Reproduce the original
    # flags load into r0 and keep the HP percentage in r3 across the
    # reciprocal load into lr. ip is still set natively for ATK/DEF.
    yield BASE_HP112,FORM_HP112,asm(f"""
        ldrb r0,[r1,#-5]
        sub r2,r1,#0x2c
        b {RATE_HP112}
    """,BASE_HP112)
    # monster_form: use the new record, never the previous form's ID.
    yield FORM_HP112,RATE_HP112,asm(f"""
        push {{r0,r1,r2,lr}}
        mov r0,r1
        mov r2,r6
        bl {RATE_HP112}
        pop {{r0,r1,r2,pc}}
    """,FORM_HP112)
    # The generic metal bit also matches machines and suits of armour.
    # Only the eleven native metal-slime records ignore HP scaling.
    yield RATE_HP112,0x27b37f0,asm(f"""
        tst r0,#16
        movne r3,#{BOSS112[0]}
        moveq r3,#{ORDINARY112[0]}
        ldrh r2,[r2]
        bic r2,r2,#0x8000
        cmp r2,#3
        cmpne r2,#27
        cmpne r2,#76
        cmpne r2,#77
        cmpne r2,#181
        cmpne r2,#185
        cmpne r2,#242
        moveq r3,#100
        sub r2,r2,#0x120
        sub r2,r2,#6
        cmp r2,#3
        movls r3,#100
        bx lr
    """,RATE_HP112)

def edits(source):
    assert sha(source)==V111 and sha(original())==ORIGINAL_SHA
    changes=[]
    with source.open('rb') as f:
        r=Reader(f)
        pos,block=resident(f,r)
        off,_,ram,size=struct.unpack_from('<4I',r.head,32)
        arm=fetch(f,off,size)
        sec,=[s.data for s in ndspy.code.MainCodeFile(arm,ram).sections if s.ramAddress==GATE112]
        assert arm.count(sec)==1
        def put(at,old,new):
            assert fetch(f,at,len(old))==old and len(new)==len(old),hex(at)
            if old!=new:changes.append((at,len(old),new))
        assert len(PRIOR_GATE)==104
        put(off+arm.index(sec),PRIOR_GATE,asm(f'b {REGION112}',GATE112).ljust(104,bytes(1)))
        for addr,limit,code in hooks112():
            assert addr+len(code)<=limit,(hex(addr),len(code))
            put(pos+addr-0x27b0000,bytes(len(code)),code)
        for addr,old,new in [
                (0x27b6eac,'ldrb r0,[r1,#-5]',f'bl {BASE_HP112}'),
                (0x27b6ebc,'mov r0,#185;moveq r0,#150','mov r0,r3;nop'),
                (0x27b6980,'mov r3,#185',f'bl {FORM_HP112}'),
                (0x27b698c,'moveq r3,#150','nop'),
                (0x27b6f44,'mov r2,#145',f'mov r2,#{BOSS112[2]}'),
                (0x27b6f28,'mov r5,#130',f'mov r5,#{BOSS112[3]}')]:
            put(pos+addr-0x27b0000,asm(old,addr),asm(new,addr))
        put(pos+0x27b6ac0-0x27b0000,struct.pack('<f',1.45),struct.pack('<f',BOSS112[5]/100))
    return sorted(changes)
