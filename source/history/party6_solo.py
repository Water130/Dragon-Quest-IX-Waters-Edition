# Historical Water’s Edition patch source. See README.md in this directory.
"""Progressive offline entitlements in the host field, without a new save format."""
import re, struct
from build_mod import ROOT,asm
from party6_indoor_quests import parse_cfgbin

BASE=0x02784800
TABLE=BASE+0x800
INN=0x020fb3f0
TRIG=0x02108844

def listings():
    # Local historical DQVC catalogue. Preserve the highest official price
    # if an item appeared in several promotions. No zero-price substitutes.
    raw=(ROOT/'references/editor/src/game/data.js').read_text(encoding='utf-8')
    text=raw.split('const dqvcListings = [')[1].split('\n]')[0]
    prices={}
    for k,v in re.findall(r'itemId: (\d+),\s*price: (\d+)',text):
        i=int(k)
        prices[i]=max(int(v),prices.get(i,0))
    assert len(prices)==512 and prices[22031]==4800 and min(prices.values())>0
    names={int(m[1]):m[2] for m in re.finditer(r'\{ id:\s*(\d+),[^\n]+?name:\s*"([^"]+)',raw)}
    assert set(prices)<=names.keys()
    # Six native slots. The first pools only contain supplies and materials.
    key=lambda i:(prices[i],i)
    early=[22001,22003,22005,22008,22010,22015,22002,22006,22009,22011,22025,22012]
    mid=sorted([i for i in prices if 22000<=i<22160 and i not in early and prices[i]<=1500],key=key)
    late=sorted([i for i in prices if i not in early+mid and 22000<=i<22258],key=key)
    rest=sorted([i for i in prices if i not in early+mid+late],key=key)
    order=early+mid+late+rest
    assert len(order)==len(set(order))==512
    counts=[len(early)//6,(len(early)+len(mid))//6,(len(early)+len(mid)+len(late))//6]
    # Add a second chance at quest ingredients in the last, partial page.
    order.extend([22031,22013,22015,22016])
    assert len(set(order[-6:]))==6
    counts.append(len(order)//6)
    return counts,[dict(id=i,name=names[i],price=prices[i],qty=3 if 22000<=i<22258 else 1) for i in order]

def build(rom):
    rows=parse_cfgbin(rom.getFileByName('data/scenario/questorder3.bin'))
    ids=sorted(v[0] for k,_,v in rows if k==102 and len(v)>=11 and v[8])
    assert len(ids)==len(set(ids))==64 and max(ids)<204
    # Entitlement is the high bit of the quest nibble. A word-wise OR
    # is equivalent to 0206e2b0 and never accepts or completes a quest.
    mask=bytearray(104)
    for i in ids:mask[i//2]|=8<<((i&1)*4)
    counts,goods=listings()
    db=bytes(mask)+b''.join(struct.pack('<II',e['id'],(e['price']<<7)|e['qty']) for e in goods)
    award=BASE+0x600
    src=f"""
        push {{r4-r11,lr}}
        bl 0x0200f398
        movs r4,r0
        beq done
        add r0,r4,#0x5000
        ldr r5,[r0,#0xcb0]
        ldr r6,[r0,#0xcb4]
        cmp r5,#3
        blo done
        cmp r5,#19
        bhi done
        ldr r7,={INN}
        ldr r0,={TABLE}
        ldr r1,={TRIG+0x2cc}
        mov r2,#26
      unlock:
        ldr r3,[r0],#4
        ldr ip,[r1]
        orr ip,ip,r3
        str ip,[r1],#4
        subs r2,r2,#1
        bne unlock
        add r8,r4,#0x7000
        ldr r9,[r8,#0x548]
        bic r9,r9,#0xff000000
        @ The post-game starts after the ending, not when entering ch.19.
        cmp r5,#19
        cmpeq r6,#2
        movhs r5,#20
        @ Native delivery marks new special guests in BOTH masks.
        @ The second is consumed by events. Never repeat an announcement.
        add r10,r7,#0x2000
        sub r0,r5,#2
        cmp r5,#20
        moveq r0,#23
        mov r1,#2
        lsl r0,r1,r0
        sub r0,r0,#2
        ldr r1,[r10,#0x388]
        bic r0,r0,r1
        orr r1,r1,r0
        str r1,[r10,#0x388]
        ldr r1,[r10,#0x38c]
        orr r1,r1,r0
        str r1,[r10,#0x38c]
        @ Reputation, not occupied beds. Preserve real visitors and guests.
        sub r0,r5,#2
        lsl r0,r0,#1
        cmp r0,#30
        movhi r0,#30
        cmp r5,#20
        bne total
        cmp r9,#30
        movhi r0,r9
        cmp r0,#1000
        movhi r0,#1000
      total:
        ldr r1,[r10,#0x374]
        cmp r1,r0
        strlo r0,[r10,#0x374]
        @ Same packed statistic as the native canvass counter. Unaligned!
        ldrb r1,[r8,#0x551]
        ldrb r2,[r8,#0x552]
        orr r1,r1,r2,lsl #8
        bic r2,r1,#0x8000
        cmp r0,r2,lsr #1
        bls rank
        and r1,r1,#1
        orr r1,r1,r0,lsl #1
        strb r1,[r8,#0x551]
        ldrb r2,[r8,#0x552]
        and r2,r2,#0x80
        orr r2,r2,r1,lsr #8
        strb r2,[r8,#0x552]
      rank:
        @ Alternative cooperative awards. Never change the multiplayer
        @ timer or the mutually exclusive first-clear title.
        mov r11,r0
        add r0,r8,#0x500
        mov r1,#40
        cmp r9,#100
        blhs award
        mov r1,#41
        cmp r9,#250
        blhs award
        mov r1,#42
        cmp r9,#500
        blhs award
        mov r1,#43
        ldr ip,=750
        cmp r9,ip
        blhs award
        mov r1,#44
        cmp r9,#1000
        blhs award
        mov r1,#55
        cmp r11,#50
        blhs award
        mov r1,#56
        cmp r11,#100
        blhs award
        mov r1,#57
        cmp r11,#300
        blhs award
        mov r1,#58
        cmp r11,#500
        blhs award
        mov r1,#59
        cmp r11,#1000
        blhs award
        mov r0,r11
        @ Do not switch assets while standing inside the inn.
        ldrh r1,[r7]
        ldr r2,=50101
        sub r1,r1,r2
        cmp r1,#400
        bls shop
        mov r1,#1
        cmp r0,#7
        movhs r1,#2
        cmp r0,#13
        movhs r1,#3
        cmp r0,#19
        movhs r1,#4
        cmp r0,#25
        movhs r1,#5
        cmp r0,#30
        movhs r1,#6
        ldr r2,[r10,#0x37c]
        cmp r2,r1
        strlo r1,[r10,#0x37c]
      shop:
        cmp r5,#4
        blo done
        add r8,r4,#0x5000
        ldr r0,[r8,#0xf60]
        ldr r1,=0xffff
        and r2,r0,r1
        ldr r3,=0xc832
        cmp r2,r3
        beq rotation
        @ A non-mod shop is never replaced while it has any stock.
        add r2,r8,#0xe00
        mov r3,#6
      check:
        ldrh ip,[r2,#0x70]
        cmp ip,r1
        beq next
        ldrb ip,[r2,#0x74]
        tst ip,#127
        bne done
      next:
        add r2,r2,#40
        subs r3,r3,#1
        bne check
      rotation:
        mov r1,#{counts[0]}
        cmp r5,#8
        movhs r1,#{counts[1]}
        cmp r5,#14
        movhs r1,#{counts[2]}
        cmp r5,#20
        movhs r1,#{counts[3]}
        lsr r2,r9,#1
        @ Bounded modulo without hardware division (shared by both CPUs).
        mov r3,r1
      grow:
        cmp r3,r2
        lslls r3,r3,#1
        bls grow
      reduce:
        cmp r2,r3
        subhs r2,r2,r3
        lsr r3,r3,#1
        cmp r3,r1
        bhs reduce
        @ December 2098: valid DS clock field, one date/hour per page.
        ldr r1,=0x1c832
        and r3,r2,#15
        orr r1,r1,r3,lsl #21
        lsr r3,r2,#4
        add r1,r1,r3,lsl #16
        cmp r0,r1
        beq done
        str r1,[r8,#0xf60]
        ldr r0,={TABLE+104}
        add r2,r2,r2,lsl #1
        add r0,r0,r2,lsl #4
        add r1,r8,#0xe00
        mov r2,#6
      slots:
        ldr r3,[r0],#4
        strh r3,[r1,#0x70]
        ldr r3,[r0],#4
        str r3,[r1,#0x74]
        add r1,r1,#40
        subs r2,r2,#1
        bne slots
      done:
        pop {{r4-r11,pc}}
        .ltorg
    """
    # Keystone's conditional BL with symbolic label may resolve to itself.
    code=asm(src.replace('blhs award',f'blhs {award}'),BASE)
    assert len(code)<award-BASE
    code=code.ljust(award-BASE,b'\0')+asm("""
        @ gs+0x7504 is the bit array. Count occupies exactly nine bits.
        @ Return without touching its neighbouring packed fields.
        add r2,r0,r1,lsr #3
        and r1,r1,#7
        mov ip,#1
        lsl ip,ip,r1
        ldrb r3,[r2,#4]
        tst r3,ip
        bxne lr
        orr r3,r3,ip
        strb r3,[r2,#4]
        ldrh r1,[r0,#0x50]
        add r1,r1,#1
        strh r1,[r0,#0x50]
        bx lr
        .ltorg
    """,award)
    assert BASE+len(code)<=TABLE and TABLE+len(db)<0x2787ffc
    return code.ljust(TABLE-BASE,b'\0')+db,dict(quests=ids,counts=counts,goods=goods)
