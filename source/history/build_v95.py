# Historical Water’s Edition patch source. See README.md in this directory.
from preimages import expected_hex
"""v95. Build the spell menu in group order, preserving the original save slots."""
from build_v94 import *
V94="28400829d6c3372ef05a5b31d085c058c4a0fd6b0d256d48552b3df084bf713e"
OUT=safe_dir(STAGE/'v95')
QA=safe_dir(STAGE/'qa'/'v95')
CANDIDATE=OUT/TARGET.name
MANIFEST=OUT/'candidate.json'
REPORT=ROOT/'build/party6/v95_release'
PREV=ROOT/'build/rollback/Dragon Quest IX - Water Mod v94.nds'
PRIOR=ROOT/'build/party6/v94_release/manifest.json'
SOURCES=['build_v95.py','build_v94.py','build_v93.py']
# IDs are learned bits. Keep custom ranks with their families, including
# noncontiguous Sizz/Sizzle at 71/25 and both meteors at 66/69.
GROUPS95={
 'attack':[0,1,2,3,68,71,25,4,5,6,7,8,9,10,11,61,62,65,
           12,13,14,15,67,70,16,17,18,19,66,69,20,21,22,23,24],
 'debuff':[40,41,44,45,47,48,49,50,51,55,56,59],
 'healing':[26,27,28,29,30,31,32,33,34,35,36,37],
 'buff':[38,39,42,43,46,52,53,54,57,58],
 'travel':[60,63,64]}
ORDER95=bytes(sum(GROUPS95.values(),[]))
assert sorted(ORDER95)==list(range(72))
START=0x209aba8
ORDER_PTR=0x209abf0
END95=0x209ac38
def listing():
    # r4 = list destination, r5 = actor data. Enumerate in presentation
    # order, output learned slot IDs, not ranks or action IDs. The old
    # preview code after the return is dead in v94. AI entry stays at ac38.
    code=asm(f"""
        mov r6,#0
        mov r7,#0
        add r8,pc,#{ORDER_PTR-START-16}
      loop:
        ldrb ip,[r8,r6]
        mov r2,ip,lsr #3
        add r2,r5,r2
        ldrb r2,[r2,#0x910]
        and r1,ip,#7
        mov r3,#1
        tst r2,r3,lsl r1
        strbne ip,[r4,r7]
        addne r7,r7,#1
        add r6,r6,#1
        cmp r6,#72
        blo loop
        mov r0,r7
        pop {{r4-r8,pc}}
        nop
        """,START)
    assert START+len(code)==ORDER_PTR and ORDER_PTR+len(ORDER95)==END95
    return code+ORDER95

def edits(source):
    assert sha(source)==V94 and sha(original())==ORIGINAL_SHA
    prior=read(PRIOR)
    assert prior['installed'] and prior['sha256']==V94
    with source.open('rb') as f:
        r=Reader(f)
        off,_,va,n=struct.unpack_from('<4I',r.head,32)
        pos=off+START-va
        old=fetch(f,pos,END95-START)
        assert old.hex()==expected_hex(144, "1d4db3ce59add6e4d900c66cd2f7dd45dcb40985cbcb121405a1c91c750238c6")
        assert fetch(f,pos-4,4)==asm('mov r5,r0',START-4)
        return [(pos,len(old),listing())]
