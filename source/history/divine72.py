# Historical Water’s Edition patch source. See README.md in this directory.
"""Divine Dagger. New 24px inventory art, 10px glyph and independent PC/PD material sets."""
import struct
from build_v69 import U

BRONZE=19051
DIVINE=19052
SPR='data/ani/d_w052.spr'
# RGB555. Deep navy, sapphire, sky, pearl and gold. Keep the 0 transparent index in .spr only.
COLOURS=(0x7c1f,0x1062,0x30a2,0x5d24,0x79c6,0x7eca,0x7fb7,0x7fff,
         0x4d67,0x6a2c,0x770f,0x7fbb,0x08d3,0x119b,0x233f,0x53ff)
# The quillons are drawn as two swept wings around a blue gemstone.
LARGE=[
'........................',
'...................11...',
'..................1FE1..',
'.................1EDC1..',
'...........11...145D1...',
'...........1F1.13451....',
'...........1FE13431.....',
'...........1FDE341......',
'..........1FEFDE1.......',
'.........17B1E56D1......',
'........17BA8D34E111....',
'.......17BA698DEFEFF1...',
'......17BA65B91DCC11....',
'.....17BA65B91.111......',
'....17BA65B91...........',
'....17B65B91............',
'...17B65791.............',
'...1765B91..............',
'..17BB991...............',
'..17A811................',
'.17A11..................',
'.181....................',
'.11.....................',
'........................']
SMALL=[
'........DB',
'....F..D7D',
'....D.D7B.',
'....DD7D..',
'...F7D7DD.',
'..F778DDDF',
'.F778..B..',
'F778......',
'F78.......',
'F.........']

def glyph():
    assert all(len(s)==10 for s in SMALL)
    return bytes(int(s[i+1]+s[i],16) for line in SMALL for s in [line.replace('.','0')] for i in range(0,10,2))

def sprite(template):
    assert struct.unpack_from('<HHH',template,4)==(24,24,4) and len(template)==494
    assert len(LARGE)==24 and all(len(s)==24 for s in LARGE)
    result=bytearray(template)
    for y,row in enumerate(LARGE):
        s=row.replace('.','0')
        for x in range(0,24,2):
            cell=(20 if x<16 else 156) if y<16 else (228 if x<16 else 300)
            at=cell+(y%16)*(8 if x<16 else 4)+(x%16)//2
            result[at]=int(s[x+1]+s[x],16)
    struct.pack_into('<16H',result,336,*COLOURS)
    return bytes(result)

def weapon(raw,prefix):
    """Use the native dagger mesh and rig. Remap its UV islands to separate metal, enamel and gold."""
    prev=prefix.encode()+b'_w051'
    assert raw.startswith(b'BMD0') and raw.count(prev)>=5
    v=bytearray(raw.replace(prev,prefix.encode()+b'_w052'))
    off=U(v,20)
    assert v[off:off+4]==b'TEX0' and off+U(v,off+4)==len(v)
    params=U(v,off+80)
    w,h=8<<((params>>20)&7),8<<((params>>23)&7)
    high=prefix=='d'
    assert (w,h)==((32,64) if high else (8,16))
    assert params>>26&7==3
    start=off+U(v,off+20)
    pal=off+U(v,off+56)
    assert pal-start==w*h//2 and pal+32==len(v)
    # Index 0 on both opaque materials is the darkest colour, not a cutout.
    assert not params&(1<<29)
    shades=(0x1c61,*COLOURS[1:])
    struct.pack_into('<16H',v,pal,*shades)
    for y in range(h):
        for x in range(w):
            a=start+(y*w+x)//2
            shift=4*(x&1)
            i=(v[a]>>shift)&15
            if high:
                if x<20:
                    j=(1,8,8,8,8,8,9,9,9,10,10,11,11,11,7,7)[i]
                    # Cyan fuller with a diamond of light set into the silver blade.
                    if 5<=y<=51 and x in (10,11):j=5 if x==10 else 4
                    if 14<=y<=28 and abs(2*x-21)*2+abs(y-21)<=9:
                        j=7 if abs(2*x-21)*2+abs(y-21)<=5 else 6
                elif y<36:
                    j=12+(i>=5)+(i>=9)+(i>=14)
                    if 25<=x<=28 and 4<=y<=14:j=3+(i>=5)+(i>=10)+(i>=14)
                else:
                    j={0:2,1:1,2:3,4:4,7:5}.get(i,3)
                    if y in (36,37,60,61):j=14 if x>=24 else 13
            elif x<5:
                j=(8,8,8,8,8,8,9,10,11,7,7,7,7,7,7,7)[i]
                if x==2 and 2<=y<=12:j=5
            elif y<=8:
                j=12+(i>=1)+(i>=4)+(i>=8)
            else:
                j=2+min(i,3)
            v[a]=(v[a]&~(15<<shift))|j<<shift
    return bytes(v)
