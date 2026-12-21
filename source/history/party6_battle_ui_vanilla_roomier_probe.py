# Historical Water’s Edition patch source. See README.md in this directory.
"""Vanilla six-card layout: selected 52px, five others 28px, full-size digits.

Precompose native background pixels so card edges can fall between tile rows.
The 13 colours are exact vanilla colours, consolidated in unused BG palette 6.
No numerical glyph is resized. Only inactive gauges become two pixels high.
Private SDK prototype, not an installed ROM feature.
"""
import hashlib,json,struct
from pathlib import Path
from build_mod import ROOT,asm
from party6_battle_ui_assets import pac_entries
from party6_battle_ui_storage import RECORDS,STRIDE
import party6_battle_ui_vanilla_probe as previous
import party6_vocation_icon_colours as icon_colours

SIZE=0x6000
DESCRIPTORS=0x1400
OAM=0x1e00
ORDER=0x2300
MAPS=0x2400
TEMPLATES=0x5000
CENTER_SHIFT=0x5200
GUARD=b'P6-VANILLA-28PX!'
VISIBLE=previous.VISIBLE
PHYSICAL=previous.PHYSICAL


def compiled(base,party_count=6,top_aligned=False):
    assert 1<=party_count<=6
    out=[(a,b) for a,b in previous.compiled(base) if a-base not in (0,0x100,0x200)]
    def emit(off,src,limit):
        code=asm(src,base+off);assert len(code)<=limit,(hex(off),len(code))
        out.append((base+off,code))
    emit(0,f'''
        mov r0,r10
        bl {base+0x100}
        ldr r1,={base+TEMPLATES}
        add r1,r1,r0,lsl #4
        mov r0,#6
        str r0,[sp]
        add r0,r10,#0xc4
        add r0,r0,#0x800
        mov r2,#0
        mov r3,#0
        bl 0x0204b948
        mov r7,#0
        b 0x02173aac
        .ltorg
    ''',0x80)
    emit(0x100,f'''
        push {{r4-r8,lr}}
        ldr r4,={base+ORDER}
        ldr r6,={RECORDS}
        ldr r7,={STRIDE}
        mov r5,#0
        mov r8,#{24 if top_aligned else 192-party_count*28}
        mov r3,#{party_count}
      active_scan:
        ldrb r1,[r4,r5]
        mla r1,r7,r1,r6
        ldrb r2,[r1,#0x24]
        tst r2,#4
        movne r8,#{0 if top_aligned else (6-party_count)*28}
        movne r3,r5
        add r5,r5,#1
        cmp r5,#{party_count}
        blo active_scan
        mov r5,#0
      row:
        ldrb r1,[r4,r5]
        mla r1,r7,r1,r6
        mov r2,#0
        str r2,[r1,#0x44]
        str r8,[r1,#0x48]
        ldrb r2,[r1,#0x24]
        tst r2,#4
        addne r8,r8,#52
        addeq r8,r8,#28
        add r5,r5,#1
        cmp r5,#{party_count}
        blo row
        mov r0,r3
        pop {{r4-r8,pc}}
        .ltorg
    ''',0x100)
    # Native OBJ affine scale: retain active gauge, thin inactive gauge only.
    emit(0x200,'''push {r1}; ldr r1,[sp,#24]; ldr r0,=0x02174010;
        cmp r1,r0; mov r0,#0x1000; ldreq r0,=0x0aaa;
        pop {r1}; b 0x02174298; .ltorg''',0x80)
    for off,at in ((0xa00,0x021772d8),(0xa80,0x02176444)):
        # A requested height alone is insufficient: native text fitting can
        # enlarge the outer frame. Reduce individual-menu top padding while
        # preserving its original 14px row pitch and all six command labels.
        padding='mov r0,#10; strh r0,[r4,#0xaa];' if off==0xa80 else ''
        emit(off,f'''{padding} mov r0,#5; strh r0,[r4,#0xa2];
            mov r0,r4; bl 0x020421b0; b {at+4}''',0x80)
    # Native window origins are in tiles. BG2 fine scrolling adds the missing
    # two-pixel alignment, and the OBJ cursor receives the opposite offset.
    emit(0xb00,f'''push {{r1-r3,ip,lr}};
        ldr ip,={base+CENTER_SHIFT}; mov r0,#0; str r0,[ip];
        mov r0,r4; ldr r1,[r4,#0x17c]; bl 0x02161318;
        cmp r0,#0; beq done;
        ldrb r2,[r0,#0x24]; tst r2,#4; beq done;
        ldr r3,[r0,#0x48]; add r2,r3,#7; bic r2,r2,#7;
        sub r2,r2,r3; sub r2,r2,#2;
        ldr ip,={base+CENTER_SHIFT}; str r2,[ip];
        add r3,r3,#7; mov r3,r3,lsr #3;
        add r0,r4,#0x284; mov r1,#0;
      window:
        ldrb r2,[r0,#0xc4]; cmp r2,#1; cmpne r2,#13;
        strheq r3,[r0,#0xae]; add r0,r0,#0xe0;
        add r1,r1,#1; cmp r1,#7; blo window;
      done:
        pop {{r1-r3,ip,lr}}; add r0,r4,#0x188;
        push {{r0,lr}}; bl 0x0205d914; pop {{r1,lr}};
        ldr r2,={base+CENTER_SHIFT}; ldr r2,[r2];
        ldrh r3,[r1,#0x3e]; sub r3,r3,r2; strh r3,[r1,#0x3e];
        b 0x0217a9bc; .ltorg
    ''',0x100)
    emit(0xc00,f'''push {{r1,lr}};
        ldr r2,={base+CENTER_SHIFT}; ldr r2,[r2]; add r1,r1,r2;
        ldr r2,=0x1ff; bl 0x0204a728;
        pop {{r1,lr}}; bx lr; .ltorg''',0x80)
    # The window-level touch gate must use the same fine offset. Individual
    # grid hit tests already share the corrected cursor-control origin.
    emit(0xc80,f'''push {{r2}}; ldr r2,={base+CENTER_SHIFT}; ldr r2,[r2];
        ldr r5,[sp,#4]; add r5,r5,r2; pop {{r2}};
        b 0x0205d9d8; .ltorg''',0x80)
    # The visible arrow is drawn from the window's tile origin directly,
    # separately from the input control origin corrected above.
    emit(0xe00,f'''push {{ip}}; ldr ip,={base+CENTER_SHIFT}; ldr ip,[ip];
        mov r7,r3,asr #16; sub r7,r7,ip; pop {{ip}};
        b 0x021755c0; .ltorg''',0x80)
    out.extend(icon_colours.compiled(base,asm))
    return out


def patches(base,party_count=6):
    replacements={
        0x0217414c:f'cmp r7,#{party_count}',
        0x02174098:'mov r0,r0',
        0x021705fc:'add r2,r2,#1',0x02170610:'add lr,lr,#1',
        0x02170678:'add r2,r2,#9',0x02170688:'add r2,r2,#9',
        0x02170698:'add r2,r2,#1',0x021706a8:'add r2,r2,#1',
        0x02173e60:'sub r1,r5,#4',0x02173e6c:'add r1,r5,#8',
        0x021740b8:'add r3,r5,#12',0x021740d0:'add r0,r5,#12',
        0x0217411c:'add r1,r5,#12',
        0x02180f9c:'add r2,r5,#13',0x021810dc:'add r3,r5,#9',
    }
    out=[]
    for a,n,o in previous.patches(base):
        if a==0x02173e98:continue  # Use original full-size digit cells.
        # Leave the native digit's final shadow row unobstructed.
        if a==0x021833dc:n=struct.pack('<I',9)
        elif a==0x021833e4:n=struct.pack('<I',21)
        elif a in replacements:n=asm(replacements[a],a)
        out.append((a,n,o))
    additions=[
        (0x02173d88,'mov r0,r0','bl 0x0204b8e0'),
        (0x021812f8,'mov r0,r0','bl 0x0204b948'),
        # The target-summary line was still blitted at floor(rowY/8)+2.
        # With 28px rows that alternates its local Y by four pixels and cuts
        # through the target name. Its frame is now part of the pixel-aligned
        # background below; retain the native action/target text itself.
        (0x0218109c,'mov r0,r0','bl 0x0204b888'),
        # Keep the name below the compact frame bevel, including accents.
        # Shift the next
        # line and HP group slightly too, so eight-letter names cannot touch
        # the vocation icon. MP and all inactive cards retain their positions.
        (0x021705a0,'add r2,r2,#3','add r2,r2,#11'),
        (0x021705b0,'add r5,r5,#3','add r5,r5,#11'),
        (0x02173b78,'add r0,r5,#16','add r0,r5,#28'),
        (0x02173b80,'add r0,r5,#30','add r0,r5,#44'),
        (0x02173d9c,'add r3,r5,#12','add r3,r5,#22'),
        (0x02173db4,'add r0,r5,#12','add r0,r5,#22'),
        (0x02173e00,'add r1,r5,#12','add r1,r5,#22'),
        (0x02174294,f'b {base+0x200}','mov r0,#0x1000'),
        (0x021772d8,f'b {base+0xa00}','bl 0x020421b0'),
        (0x02176444,f'b {base+0xa80}','bl 0x020421b0'),
        (0x0217a9b4,f'b {base+0xb00}','add r0,r4,#0x188'),
        (0x021772b8,'mov r0,#10','mov r0,#11'),
        (0x0204a724,f'b {base+0xc00}','ldr r2,[pc,#0x18]'),
        (0x0205d9d4,f'bne {base+0xc80}','ldrne r5,[sp]'),
        (0x021755bc,f'b {base+0xe00}','mov r7,r3,asr #16'),
    ]
    out.extend((a,asm(n,a),asm(o,a)) for a,n,o in additions)
    out.extend([(0x021833cc,struct.pack('<I',28),struct.pack('<I',40)),
                (0x021833d4,struct.pack('<I',42),struct.pack('<I',56))])
    out.extend(icon_colours.patches(base,asm))
    assert len({a for a,n,o in out})==len(out)
    return out


def backgrounds(texture,palette,language,party_count=6,top_aligned=False):
    assert 1<=party_count<=6
    entries,_=pac_entries((ROOT/'analysis/party6_ui_assets/bg_btl3.pac').read_bytes())
    # The captured FR texture has the localized PV/PM glyphs. English uses
    # the untouched HP/MP tiles from this same native resource archive.
    if language==1:
        texture=next(d for n,h,d,p in entries if n=='bg_bt.bncg')[16:]
    maps={n:d for n,h,d,p in entries if n.endswith('.bnsc')}
    palettes=struct.unpack('<256H',palette)
    def decode(name):
        raw=maps[name];w,h=struct.unpack_from('<HH',raw,4)
        tiles=struct.unpack('<'+'H'*(w*h),raw[16:]);result=[]
        for y in range(h*8):
            row=[]
            for x in range(w*8):
                t=tiles[y//8*w+x//8];xx=x%8;yy=y%8
                if t&1024:xx=7-xx
                if t&2048:yy=7-yy
                b=texture[(t&1023)*32+yy*4+xx//2]
                row.append(b>>(4*(xx%2))&15)
            result.append(row)
        return result
    large=decode('bg_bt_large.bnsc');small=decode('bg_bt_small.bnsc')
    level=decode('bg_bt_lv_fr.bnsc' if language==2 else 'bg_bt_lv_en.bnsc')
    # Three native upper-border rows, then native interior: accented names
    # begin at y+4 and must not sit on the old five-pixel bevel.
    active_y=[0,1,2,*range(8,13),20,21,*range(24,36),35,35,
              *range(36,49),*range(51,64),70,71]
    inactive_y=[0,1,8,9,*range(10,16),16,16,18,19,22,23,*range(24,30),30,30,32,33,38,39]
    # Keep both native inner borders of the action/target pane. Compressing
    # it with the HP/MP column removed rows 6 and 34 (its original borders).
    # Each inactive pane is now bounded at local y=1 and y=26, consistently
    # across all six cards, with the original 12px text line pitch unchanged.
    summary_y=[5,6,7,*range(8,30),33,34,35]
    assert len(active_y)==52 and len(inactive_y)==28
    assert len(summary_y)==28
    canvases=[]
    for active in range(party_count+1):
        canvas=[[palettes[2*16+3]]*256 for _ in range(192)]
        top=(24 if active==party_count else 0) if top_aligned else (
            192-party_count*28 if active==party_count else (6-party_count)*28)
        for row,slot in enumerate(VISIBLE[:party_count]):
            selected=row==active;p=(slot&3)+2
            pixels=large if selected else small
            ys=active_y if selected else inactive_y
            x0=0 if selected else 8
            for dy,sy in enumerate(ys):
                # Palette index zero is transparent on the DS, regardless of
                # its stored RGB (the source uses vivid magenta). Preserve
                # that semantic while merging the original palette banks.
                canvas[top+dy][x0:x0+len(pixels[sy])]=[palettes[p*16+i] if i else None for i in pixels[sy]]
                if not selected:
                    canvas[top+dy][x0+112:x0+232]=[palettes[p*16+i] if i else None for i in small[summary_y[dy]][112:232]]
            # Native icon and level-number sprites use their own internal
            # padding. The BG label must share the number's visible baseline:
            # active icon y+12, number pixels y+15..20, label pixels y+15..20.
            label_y=14 if selected else 12
            for dy,line in enumerate(level):
                canvas[top+label_y+dy][32:48]=[palettes[p*16+i] if i else None for i in line]
            top+=len(ys)
        assert top==(24+party_count*28 if top_aligned else 192)
        canvases.append(canvas)
    colours=sorted({c for pixels in canvases for row in pixels for c in row if c is not None})
    assert len(colours)<=15,len(colours)
    # Reserve index zero; opaque black must not accidentally become a hole.
    indices={None:0,**{c:i+1 for i,c in enumerate(colours)}}
    # Old large/small frames are now replaced completely. Preserve every tile
    # referenced by the shared scenery, menu cursor, summary line and labels.
    preserve=set(range(119))
    for n,d in maps.items():
        if n not in ('bg_bt_large.bnsc','bg_bt_small.bnsc'):
            preserve.update(t&1023 for t in struct.unpack('<'+'H'*((len(d)-16)//2),d[16:]))
    available=[i for i in range(119,320) if i not in preserve]
    tiles={};writes=[];result=[]
    def flipped(data,horizontal,vertical):
        rows=[data[y*4:y*4+4] for y in range(8)]
        if vertical:rows.reverse()
        if horizontal:rows=[bytes(((v&15)<<4)|(v>>4) for v in reversed(row)) for row in rows]
        return b''.join(rows)
    for canvas in canvases:
        tilemap=[]
        for ty in range(24):
            for tx in range(32):
                data=bytes(indices[canvas[ty*8+y][tx*8+x]]|(indices[canvas[ty*8+y][tx*8+x+1]]<<4) for y in range(8) for x in range(0,8,2))
                if data not in tiles:
                    assert available,('Tile capacity exceeded',len(tiles))
                    t=available.pop(0);writes.append((t,data))
                    # DS tilemap flip bits share the same exact border pixels
                    # across opposite edges; no extra texture bank is needed.
                    for horizontal,vertical in ((False,False),(True,False),(False,True),(True,True)):
                        variant=flipped(data,horizontal,vertical)
                        tiles.setdefault(variant,t|(1024 if horizontal else 0)|(2048 if vertical else 0))
                tilemap.append(0x6000|tiles[data])
        result.append(struct.pack('<768H',*tilemap))
    new_palette=struct.pack('<16H',*([0]+colours+[0]*(15-len(colours))))
    return result,writes,new_palette
