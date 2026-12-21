# Historical Water’s Edition patch source. See README.md in this directory.
"""Native battle occupancy/path planning for six PCs and an isolated guest.

Overlay 25's original byte tags F2..FD identify four PCs and eight enemies.
Physical IDs 233/234 instead became 1F/20 after truncation, which the planner
treated as distances rather than occupied cells. EF/F0/F1 extend that tag
namespace without changing any existing tag or the native hex-grid routing.

All three participant arrays and the path obstacle list support fifteen
battlers. The synthetic guest tests do not establish guest battle loading.
"""
from build_mod import asm

BASE=0x021ef9e0  # Original overlay 25 data AND BSS end.
SIZE=0x200
LIMIT=0x02200160
CAPACITY=15
TAG_MIN=0xef


def compiled():
    out=[(BASE,asm('''
        cmp r0,#233; moveq r0,#0xef; bxeq lr;
        cmp r0,#234; moveq r0,#0xf0; bxeq lr;
        cmp r0,#206; moveq r0,#0xf1; bxeq lr;
        cmp r0,#0; b 0x021dfbd8
    ''',BASE))]
    # Keep both operands intact for the later native enemy-group comparison.
    for i,(src,end) in enumerate((('r0',0x21dfecc),('r1',0x21dfeec))):
        at=BASE+0x40+i*0x40
        out.append((at,asm(f'''
            cmp {src},#4; movlo r2,#1; blo done;
            cmp {src},#233; cmpne {src},#234; cmpne {src},#206;
            moveq r2,#1; movne r2,#0;
          done: b {end}
        ''',at)))
    # Native compact indices 0..3 (PCs), 4..11 (enemies) stay unchanged.
    for i,reg in enumerate(('r3','r2')):
        at=BASE+0xc0+i*0x40
        out.append((at,asm(f'''
            cmp {reg},#233; moveq {reg},#12;
            cmp {reg},#234; moveq {reg},#13;
            cmp {reg},#206; moveq {reg},#14;
            cmp {reg},#15; bx lr
        ''',at)))
    return out


def patches():
    specs=[(0x21dfbd4,f'b {BASE}','cmp r0,#0'),
           (0x21dfeb4,f'b {BASE+0x40}','cmp r0,#0'),
           (0x21dfed4,f'b {BASE+0x80}','cmp r1,#0'),
           (0x21e01fc,f'bl {BASE+0xc0}','cmp r3,#12'),
           (0x21e0500,f'bl {BASE+0x100}','cmp r2,#12')]
    # Only occupancy thresholds, not the native tag constructor's +F2.
    specs.extend((a,f'cmp {reg},#0xef',f'cmp {reg},#0xf2')
                 for a,reg in ((0x21e0584,'r0'),(0x21e128c,'r0'),
                               (0x21e1384,'r0'),(0x21e1dc0,'r0'),(0x21e1e70,'r2')))
    # Participant records are the last native locals in each frame. Grow the
    # frame; all existing local offsets and the record stride remain intact.
    for enter,leave,old,new in ((0x21dfce4,0x21dffa4,0xdc,0x11c),
                                (0x21dffb0,0x21e0630,0x1ec,0x22c),
                                (0x21e063c,0x21e1008,0x2c8,0x308)):
        specs.extend(((enter,f'sub sp,sp,#{new}',f'sub sp,sp,#{old}'),
                      (leave,f'add sp,sp,#{new}',f'add sp,sp,#{old}')))
    specs.extend(((0x21e104c,'sub sp,sp,#32','sub sp,sp,#24'),
                  (0x21e1104,'add sp,sp,#32','add sp,sp,#24'),
                  (0x21e1070,'mov r2,#15','mov r2,#12'),
                  (0x21e1084,'rsb r2,r6,#15','rsb r2,r6,#12'),
                  (0x21e0180,'mov r2,#15','mov r2,#12')))
    # The visited flags originally abutted another array. Move all three
    # producers/consumers to the newly reserved tail instead of overflowing.
    specs.extend((a,f'add {reg},sp,#0x210',f'add {reg},sp,#0xac')
                 for a,reg in ((0x21e0178,'r0'),(0x21e0204,'r2'),
                               (0x21e0508,'r0'),(0x21e051c,'r0')))
    # Initial cell bytes have the same issue: E4..EF was exactly twelve.
    specs.extend((a,f'add {reg},sp,#0x2ec',f'add {reg},sp,#0xe4')
                 for a,reg in ((0x21e06a8,'fp'),(0x21e0738,'r5')))
    specs.append((0x21e0a64,'addeq r7,sp,#0x2ec','addeq r7,sp,#0xe4'))
    # Obstacle context remains 24 bytes: 15 cells at +8..16, count at +17.
    # Do NOT enlarge the 12-byte graph node stride or the six hex neighbours.
    specs.extend(((0x21e20e4,'strb r1,[r0,#0x17]','strb r1,[r0,#0x14]'),
                  (0x21e2124,'cmp r4,#15','cmp r4,#12'),
                  (0x21e2140,'strb r4,[r6,#0x17]','strb r4,[r6,#0x14]'),
                  (0x21e21e0,'ldrb r3,[sl,#0x17]','ldrb r3,[sl,#0x14]')))
    return [('overlay25',a,asm(new,a),asm(old,a)) for a,new,old in specs]


def extend_overlay(overlay):
    assert overlay.ramAddress+len(overlay.data)+overlay.bssSize==BASE
    assert BASE+SIZE<=LIMIT
    data=bytearray(overlay.data)+bytes(overlay.bssSize+SIZE)
    for a,b in compiled():
        assert BASE<=a<=BASE+SIZE-len(b)
        off=a-overlay.ramAddress;assert data[off:off+len(b)]==bytes(len(b))
        data[off:off+len(b)]=b
    for _,a,new,old in patches():
        off=a-overlay.ramAddress;assert data[off:off+len(old)]==old,hex(a)
        data[off:off+len(new)]=new
    return data
