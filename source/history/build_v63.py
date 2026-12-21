# Historical Water’s Edition patch source. See README.md in this directory.
"""DQ9 v63. Apply and retire the native Holy Water field state for the real local roster."""
from v57_stage import STAGE,worker,stats
import struct
from build_loot_rates import ROOT,SOURCE
from install_party6 import sha,write
from build_mod import asm
from build_v61 import stream
import ndspy.codeCompression as blz

V62='ce72b4c89abba49c23ecccd9d74ae771eb0469de6646454932d43b801cf791dd'
out=STAGE/'v63'
CANDIDATE=out/'Dragon Quest IX - Water Mod v63.nds'

def plan(path):
    patches=[]
    with path.open('rb') as f:
        def get(a,n):
            f.seek(a)
            return f.read(n)
        _,_,fat,_,ovt,_=struct.unpack('<6I',get(0x40,24))
        def change(i,a,old,new,why):
            ident,base,size,_,_,_,fid,flags=struct.unpack('<8I',get(ovt+32*i,32))
            lo,hi=struct.unpack('<II',get(fat+fid*8,8))
            assert ident==i and hi-lo==size==flags
            p=lo+a-base
            b,c=asm(old,a),asm(new,a)
            assert lo<=p and p+len(b)<=hi and len(b)==len(c)
            assert get(p,len(b))==b,(why,hex(a),get(p,len(b)).hex(),b.hex())
            patches.append((p,b,c,why))
        # Never read party[4] in the original save (that byte is a count).
        # The existing resident accessors return the ordered active roster,
        # with a native fallback while the extension is not active.
        for a,r,reason in [(0x2154878,'r7','holy water'),(0x2157edc,'r4','field action 217')]:
            change(2,a,f'add r0,{r},r8; ldrb r1,[r0,#0xf78]',
                   'mov r0,r8; bl 0x23d512c',reason+' party id')
            change(2,a+28,f'ldrb r0,[{r},#0xf7c]','bl 0x23d510c',reason+' party count')
        # 219219c already redirects 233/234 and returns NULL for the gap.
        # Keep the existing 192..199 objects, including temporary actors.
        change(17,0x2191e40,'cmp r8,#199','cmp r8,#234','visit extended dirty flags')
        for a,r,reason in [(0x2191e78,'r4','actor presence'),(0x2191ee4,'r4','equipment tint'),
                           (0x2191fb8,'r5','equipment reset'),(0x21920f0,'r4','map reload')]:
            # Unsigned <=3 rejects negative ids. Keep NPCs out of player paths.
            # Map reload initializes r7 to -1 between the compare and branch.
            if a==0x21920f0:
                old='cmp r4,#0; sub r7,r6,#1; blt 0x2192108; cmp r4,#3; movle r0,#1; ble 0x219210c; mov r0,#0'
                new='sub r7,r6,#1; '
                end=a+28
            else:
                end=a+24
                old=f'cmp {r},#0; blt {end-4:#x}; cmp {r},#3; movle r0,#1; ble {end:#x}; mov r0,#0'
                new=''
            new+=f'mov r0,#1; cmp {r},#3; bls {end:#x}; cmp {r},#233; cmpne {r},#234; movne r0,#0'
            change(17,a,old,new,reason)
        # A battle started by a stronger monster cancels both effects. Keep
        # the engine's active-mask + local-roster checks for every participant.
        # Skip from 3 to 233 at the loop head, replacing the dead pre-test and
        # the cached constant r5 with the same immediate at its only use.
        _,base,size,_,_,_,fid,flags=struct.unpack('<8I',get(ovt,32))
        lo,hi=struct.unpack('<II',get(fat+fid*8,8))
        assert flags==0x1000000+hi-lo and fid==0
        original=get(lo,hi-lo)
        battle=bytearray(blz.decompress(original))
        assert len(battle)==size
        for a,old,new in [
            (0x2167520,'mov r5,#1; b 0x2167594','cmp sl,#4; moveq sl,#233'),
            (0x2167588,'mov r2,r5','mov r2,#1'),
            (0x2167594,'cmp sl,#4; blt 0x2167528','cmp sl,#235; blt 0x2167520')]:
            p=a-base
            expected=asm(old,a)
            assert battle[p:p+len(expected)]==expected
            battle[p:p+len(expected)]=asm(new,a)
        packed=blz.compress(bytes(battle))
        assert len(packed)==hi-lo and blz.decompress(packed)==battle
        ids=[j for j,(b,c) in enumerate(zip(original,packed)) if b!=c]
        start,end=ids[0],ids[-1]+1
        patches.append((lo+start,original[start:end],packed[start:end],'battle entry dispel'))
    return sorted(patches)
