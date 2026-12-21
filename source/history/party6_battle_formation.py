# Historical Water’s Edition patch source. See README.md in this directory.
"""Expand both native ally placement buffers and tables to seven entries.

One through four retain their exact original layout and angles. New layouts
stay inside the native nine-column grid and use distinct ally-side cells.
No participant is added by this module.
"""
import math,struct
from build_mod import ROOT,asm
from party6_battle_records import BASE

GRID=BASE+0x900
YAW=BASE+0x940
RAW=(ROOT/'analysis/overlay_000.bin').read_bytes()
OVBASE=0x021536e0
def original(a,n):return RAW[a-OVBASE:a-OVBASE+n]

def compiled():
    grid=bytearray();yaw=bytearray()
    for n in range(1,8):
        if n<=4:
            cells=list(original(0x02183108+(n-1)*4,n))
            angles=list(struct.unpack('<'+'i'*n,original(0x02183158+(n-1)*16,n*4)))
        else:
            cells={5:[56,66,58,67,60],6:[55,65,57,59,68,61],
                   7:[55,65,57,58,59,68,61]}[n]
            # Face the centre across the same row spacing as the native code.
            # The first four cases above remain byte-for-byte unchanged.
            angles=[12861+round(math.atan((((n-1)/2)-i)*1.5/11.1)*4096) for i in range(n)]
        assert len(set(cells))==n and all(45<=c<81 for c in cells)
        grid.extend(bytes(cells+[0]*(8-n)))
        yaw.extend(struct.pack('<8i',*(angles+[0]*(8-n))))
    assert GRID+len(grid)<=YAW and YAW+len(yaw)<=BASE+0xb00
    return [(GRID,bytes(grid)),(YAW,bytes(yaw))]

def patches():
    row=[(0x021675a4,'sub sp,sp,#0x28','sub sp,sp,#0x20'),
         (0x021675c4,'mov r2,#7','mov r2,#4'),
         (0x02167604,'add r5,r0,r1,lsl #5','add r5,r0,r1,lsl #4'),
         (0x0216762c,'add r3,sp,#0x1c','add r3,sp,#0x14'),
         (0x0216763c,'add r12,sp,#0x10','add r12,sp,#8'),
         (0x02167650,'add r1,sp,#0x1c','add r1,sp,#0x14'),
         (0x02167654,'str r8,[sp,#0x1c]','str r8,[sp,#0x14]'),
         (0x02167658,'str r3,[sp,#0x14]','str r3,[sp,#0xc]'),
         (0x02167664,'add r1,sp,#0x10','add r1,sp,#8'),
         (0x02167694,'add sp,sp,#0x28','add sp,sp,#0x20')]
    grid=[(0x021676ac,'sub sp,sp,#0x3c','sub sp,sp,#0x34'),
          (0x021676cc,'mov r2,#7','mov r2,#4'),
          (0x021676f8,'add r4,r0,r1,lsl #3','add r4,r0,r1,lsl #2'),
          (0x02167764,'add r3,sp,#0x30','add r3,sp,#0x28'),
          (0x02167778,'add r3,sp,#0x24','add r3,sp,#0x1c'),
          (0x02167794,'str r10,[sp,#0x30]','str r10,[sp,#0x28]'),
          (0x02167798,'str lr,[sp,#0x38]','str lr,[sp,#0x30]'),
          (0x021677a4,'add r1,sp,#0x30','add r1,sp,#0x28'),
          (0x021677b0,'add r1,sp,#0x24','add r1,sp,#0x1c'),
          (0x021677c4,'add sp,sp,#0x3c','add sp,sp,#0x34')]
    result=[('overlay0',a,asm(new,a),asm(old,a)) for a,new,old in row+grid]
    for a,new,old in [(0x0216769c,YAW,0x02183158),(0x021677cc,GRID,0x02183108)]:
        result.append(('overlay0',a,struct.pack('<I',new),struct.pack('<I',old)))
    return result
