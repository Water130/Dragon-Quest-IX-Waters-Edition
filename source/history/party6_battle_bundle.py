# Historical Water’s Edition patch source. See README.md in this directory.
"""Relocatable battle renderer/menus/turns bundle for native ROM loading.

The candidate builder includes this module with --battle. Individual adapter
gaps are discarded; staged integration remains experimental until the full
guest, progression and return lifecycle passes in both languages.
"""
import hashlib,json,struct
from build_mod import ROOT,asm
from party6_arm_linker import Linker,relocations,relocate
import party6_battle_ui_vanilla_roomier_probe as ui
import party6_battle_submenus as sub
import party6_battle_ally_targets as targets
import party6_battle_turns as turns
import party6_battle_lifecycle as lifecycle
import party6_battle_rewards as rewards
import party6_battle_separation as separation
import party6_battle_font_oam as font_oam
import party6_battle_guest as guest
import party6_battle_buffs as buffs_mod
import party6_weapon_auto_swap as swap_mod
from party6_battle_ui_storage import RECORDS,STRIDE
from party6_battle_ui_selection import BASE as SELECTION,ORDER_OFFSET
from party6_field_hud_rom import RESIDENT as HUD_LOADER
from party6_battle_entry_probe import BATTLE_PARTY
from party6_lot2_fixes import SYNC_BATTLE_PALETTES

U,S,T,R,X=(0x2800000,0x2810000,0x2820000,0x2830000,0x2840000)
L=0x2850000
Q=0x2860000
F=0x2870000
G=0x2880000
B=0x2890000
W=0x28A0000
RELOAD_TABLE=R+0x4000
RELOAD_COUNTS=R+0x6000
NOMINAL=0x23b0000
HEADER=0x100
MAGIC=b'P6BT0001'
INITIALIZE=X
CLEANUP=X+0x800
BACKGROUND=X+0x900
BG_PALETTE=X+0x1000
BG_TILES=X+0x1100
MAP_TABLE=X+0x7000
MAP_RLE=X+0x8000
PATCH_TABLE=X+0x4000
STATE=X+0x6000
GUARD=b'P6-BUNDLE-END!!'

def pad(data):return data+bytes((-len(data))%4)

def background_code(parchment=False):
    if parchment:
        return asm(f'''
            push {{r1-r6,ip,lr}}; ldr r1,={STATE+4}; ldr r2,[r1];
            cmp r0,r2; popeq {{r1-r6,ip,pc}}; str r0,[r1];
            ldr r2,={MAP_TABLE}; add r3,r0,r0,lsl #1; add r2,r2,r3,lsl #3;
            ldr r1,={U+ui.MAPS}; mov r6,#24;
          row:
            ldrb r3,[r2],#1; ldr r4,={MAP_RLE}; mov r3,r3,lsl #1;
            ldrh r3,[r4,r3]; add r4,r4,r3; mov r5,#32;
          run:
            ldrh r3,[r4],#2; ldrh ip,[r4],#2; sub r5,r5,r3;
          repeat:
            strh ip,[r1],#2; subs r3,r3,#1; bne repeat;
            cmp r5,#0; bne run; subs r6,r6,#1; bne row;
            pop {{r1-r6,ip,pc}}; .ltorg
        ''',BACKGROUND)
    # One native tilemap is sufficient: only one of the seven layouts is
    # visible. Decode on selection changes, keeping all original pixel data.
    return asm(f'''
        push {{r1-r6,lr}}; ldr r1,={STATE+4}; ldr r2,[r1];
        cmp r0,r2; popeq {{r1-r6,pc}}; str r0,[r1];
        ldr r2,={MAP_TABLE}; add r3,r0,r0,lsl #1; add r2,r2,r3,lsl #3;
        ldr r1,={U+ui.MAPS}; mov r6,#24;
      row:
        ldrb r3,[r2],#1; ldr r4,={MAP_RLE}; add r4,r4,r3,lsl #6;
        mov r5,#16;
      copy:
        ldr r3,[r4],#4; str r3,[r1],#4; subs r5,r5,#1; bne copy;
        subs r6,r6,#1; bne row; pop {{r1-r6,pc}}; .ltorg
    ''',BACKGROUND)

def init_code(party_count=6,parchment=False,buffs=False,swap=False):
    # R0=the native UI controller. All patch signatures are checked before
    # any code is changed; overlay26 is reapplied by the chained FS loader.
    return asm(f'''
        push {{r4-r11,lr}}; sub sp,sp,#4; mov r4,r0;
        ldr r0,={BATTLE_PARTY}; ldrb r0,[r0]; cmp r0,#{party_count}; bne fail;
        ldr r5,={PATCH_TABLE}; ldr r6,[r5],#4; mov r7,r5;
      validate:
        cmp r6,#0; beq apply_begin;
        ldr r0,[r7]; cmp r0,#26; cmpne r0,#23; beq valid_next;
        ldr r0,[r7,#4]; ldr r1,[r0]; ldr r2,[r7,#8]; cmp r1,r2;
        bne fail;
      valid_next:
        add r7,r7,#16; sub r6,r6,#1; b validate;
      apply_begin:
        ldr r6,[r5,#-4]; mov r7,r5;
      apply:
        cmp r6,#0; beq copied;
        ldr r0,[r7]; cmp r0,#26; cmpne r0,#23; beq apply_next;
        ldr r0,[r7,#4]; ldr r1,[r7,#12]; str r1,[r0];
        mov r1,#4; bl 0x020c8300;
      apply_next:
        add r7,r7,#16; sub r6,r6,#1; b apply;
      copied:
        ldr r0,={STATE}; str r4,[r0];
        ldr r5,[r4,#0x170]; ldr r6,={U+ui.DESCRIPTORS};
        mov r0,r6; mov r1,r5; mov r2,#0x640; bl 0x02001a40;
        mov r7,#0;
      descriptors:
        cmp r7,#3; movlo r0,#32; movhs r0,#36;
        mov r1,#40; mla r0,r1,r0,r5;
        add r2,r7,#40; mla r8,r1,r2,r6;
        mov r1,r0; mov r0,r8; mov r2,#40; bl 0x02001a40;
        ldr r0,[r8,#8]; ldr r9,={U+ui.OAM}; add r9,r9,r7,lsl #3;
        ldrh r1,[r0]; strh r1,[r9]; ldrh r1,[r0,#2]; strh r1,[r9,#2];
        ldrh r1,[r0,#4]; bic r1,r1,#0x3fc; bic r1,r1,#3;
        add r2,r7,#80; orr r1,r1,r2; strh r1,[r9,#4];
        str r9,[r8,#4]; str r9,[r8,#8]; add r0,r7,#40; strh r0,[r8,#0x1e];
        add r7,r7,#1; cmp r7,#6; blo descriptors;
        str r6,[r4,#0x170]; str r6,[r4,#0x15c]; mov r0,#46;
        add r1,r4,#0x100; strh r0,[r1,#0x68]; strh r0,[r1,#0x6a];
        ldr r0,={U+ui.icon_colours.OLD_PALETTE}; ldr r1,=0x050007c0;
        mov r2,#32;
      backup_palette:
        ldrh r3,[r1],#2; strh r3,[r0],#2; subs r2,r2,#1; bne backup_palette;
        ldr r0,={U+ui.icon_colours.PALETTE}; ldr r1,=0x050007c0; mov r2,#32;
      icon_palette:
        ldrh r3,[r0],#2; strh r3,[r1],#2; subs r2,r2,#1; bne icon_palette;
        ldr r0,={BG_PALETTE}; ldr r1,=0x050004c0; mov r2,#{128 if parchment else 16};
      bg_palette:
        ldrh r3,[r0],#2; strh r3,[r1],#2; subs r2,r2,#1; bne bg_palette;
        ldr r5,={BG_TILES}; ldr r6,[r5],#4;
      tiles:
        cmp r6,#0; beq orders;
        ldr r0,[r5],#4; ldr r1,=0x06200000; add r0,r1,r0,lsl #5;
        mov r2,#16;
      tile_pixels:
        ldrh r1,[r5],#2; strh r1,[r0],#2; subs r2,r2,#1; bne tile_pixels;
        sub r6,r6,#1; b tiles;
      orders:
        ldr r5,=0x023dbf00; ldr r6,={U+ui.ORDER}; ldr r7,={S+sub.COMPACT};
        ldr r8,={S+sub.ACTORS}; ldr r9,={SELECTION+ORDER_OFFSET}; mov r10,#0; mov r11,#0;
      order:
        ldrb r1,[r5,r11]; mov r0,r1; cmp r0,#233; moveq r0,#4;
        cmp r0,#234; moveq r0,#5;
        ldr r2,={BATTLE_PARTY}; ldrb r2,[r2,#1]; mov r3,#1;
        tst r2,r3,lsl r0; beq next_order;
        strb r1,[r8,r10];
        strb r0,[r6,r10]; strb r0,[r7,r10]; strb r0,[r9,r10];
        add r10,r10,#1;
      next_order:
        add r11,r11,#1; ldrb r0,[r5,#6]; cmp r11,r0; blo order;
        ldr r1,={S+sub.COUNT}; strb r10,[r1];
        ldr r0,={S+sub.ACTORS}; mov r1,r10; bl {SYNC_BATTLE_PALETTES};
        ldr r1,={BATTLE_PARTY}; ldrb r1,[r1,#1]; and r1,r1,#63;
        mov r0,#0; mov r2,#1;
      remaining:
        tst r1,r2,lsl r0; strbeq r0,[r9,r10]; addeq r10,r10,#1;
        add r0,r0,#1; cmp r0,#7; blo remaining;
        ldr r5,={RECORDS+4*STRIDE}; mov r6,#233; ldr r7,={STRIDE};
      actors:
        ldr r0,={BATTLE_PARTY}; ldrb r0,[r0,#1]; cmp r6,#233;
        moveq r1,#16; movne r1,#32; tst r0,r1; beq next_actor;
        mov r0,r5; bl 0x0216ff28;
        add r0,r4,#0xd0; str r0,[r5]; add r0,r4,#0xb8; str r0,[r5,#4];
        add r0,r4,#0x188; str r0,[r5,#0x38];
        mov r0,r5; mov r1,r6; mov r2,#0; bl 0x021710ac;
        mov r0,r5; bl 0x02171138;
        mov r0,#1; strb r0,[r5,#0x87]; mov r0,r5; bl 0x0217f518;
      next_actor:
        add r5,r5,r7; add r6,r6,#1; cmp r6,#235; blo actors;
        mov r0,r4; bl {guest.ACTIVATE}; mov r5,#0;
      glyphs:
        ldr r0,={S+sub.ACTORS}; ldrb r1,[r0,r5]; mov r0,r4; bl {U+0x280};
        add r5,r5,#1; cmp r5,#{party_count}; blo glyphs;
        {f'mov r0,r4; bl {B + buffs_mod.INIT};' if buffs else ''}
        {f'bl {W + swap_mod.INIT};' if swap else ''}
        ldr r0,=0x04000000; ldr r1,[r0]; bic r1,r1,#0x2000; str r1,[r0];
        ldr r0,=0x0210781c; ldr r0,[r0]; cmp r0,#0; beq win0_ok;
        add r0,r0,#0x1000; mov r1,#0; strb r1,[r0,#0x962]; strb r1,[r0,#0x964];
      win0_ok:
        mov r0,#1; b done;
      fail:
        mov r0,#0;
      done:
        add sp,sp,#4; pop {{r4-r11,pc}}; .ltorg
    ''',INITIALIZE)

def cleanup_code(buffs=False,swap=False):
    return asm(f'''
        push {{r4-r7,lr}}; sub sp,sp,#4;
        {f'bl {B + buffs_mod.CLEANUP};' if buffs else ''}
        {f'bl {W + swap_mod.CLEANUP};' if swap else ''}
        ldr r4,={PATCH_TABLE}; ldr r5,[r4],#4;
      loop:
        cmp r5,#0; beq palette;
        ldr r0,[r4]; cmp r0,#26; cmpne r0,#23; beq next;
        ldr r0,[r4,#4]; ldr r1,[r0]; ldr r2,[r4,#12]; cmp r1,r2;
        bne next; ldr r1,[r4,#8]; str r1,[r0]; mov r1,#4; bl 0x020c8300;
      next:
        add r4,r4,#16; sub r5,r5,#1; b loop;
      palette:
        ldr r0,={U+ui.icon_colours.OLD_PALETTE}; ldr r1,=0x050007c0; mov r2,#32;
      copy:
        ldrh r3,[r0],#2; strh r3,[r1],#2; subs r2,r2,#1; bne copy;
        add sp,sp,#4; pop {{r4-r7,pc}}; .ltorg
    ''',CLEANUP)

def build(base,language,party_count=6,exp_gauges=False,exp_bonus=False,top_aligned=False,parchment=False,buffs=False,swap=False):
    assert language in (1,2)
    assert 1<=party_count<=6
    link=Linker(base);link.length=HEADER
    for module,source in ((ui,U),(sub,S),(targets,T),(turns,R),(lifecycle,L),(rewards,Q),(separation,F),(font_oam,G)):
        pieces=(module.compiled(source,RELOAD_TABLE,RELOAD_COUNTS) if module is turns else
                module.compiled(source,party_count,top_aligned) if module is ui else
                module.compiled(source,exp_gauges,exp_bonus) if module is rewards else module.compiled(source))
        for at,code in pieces:
            if module is ui and at==U:
                code=asm(f'''mov r0,r10; bl {U+0x100}; bl {BACKGROUND};
                    ldr r1,={U+ui.TEMPLATES}; add r1,r1,r0,lsl #4;
                    {'mvn r0,#0' if parchment else 'mov r0,#6'}; str r0,[sp]; add r0,r10,#0xc4;
                    add r0,r0,#0x800; mov r2,#0; mov r3,#0;
                    bl 0x0204b948; mov r7,#0; b 0x02173aac; .ltorg''',at)
            if module is turns and at==R+0x300:
                # Chain the already-installed field/walk overlay observer.
                old=asm('ldmib r5,{r0,r1}; b 0x020cd460',at)
                needle=old[:4]
                found=[i for i in range(0,len(code),4) if code[i:i+4]==needle]
                assert len(found)==1
                i=found[0];code=code[:i]+asm(f'b {HUD_LOADER}; nop',at+i)+code[i+8:]
            link.add(at,code,True,name=module.__name__)
    link.add(INITIALIZE,init_code(party_count,parchment,buffs,swap),True,name='native initializer')
    link.add(CLEANUP,cleanup_code(buffs,swap),True,name='native cleanup')
    link.add(BACKGROUND,background_code(parchment),True,name='selected background decoder')
    if buffs:
        for at,code in buffs_mod.compiled(B,party_count,language,S+sub.ACTORS,S+sub.COMPACT):
            link.add(at,code,True,name='party6_battle_buffs')
        for at,blob in buffs_mod.data(B,language):
            link.add(at,blob,name='party6_battle_buffs data')
    if swap:
        for at,code in swap_mod.compiled(W):
            link.add(at,code,True,name='party6_weapon_auto_swap')
        for at,blob in swap_mod.data(W):
            link.add(at,blob,name='party6_weapon_auto_swap data')
    qa=ROOT/'qa/party6/battle_ui_fixed_fr'
    if parchment:
        from party6_battle_parchment import backgrounds
    else:backgrounds=ui.backgrounds
    maps,tiles,palette=backgrounds((qa/'vanilla_bg_texture.bin').read_bytes(),
        (qa/'vanilla_bg_palette.bin').read_bytes(),language,party_count,top_aligned)
    for off,data in ((ui.DESCRIPTORS,bytes(46*40)),(ui.OAM,bytes(6*8)),
                    (ui.ORDER,bytes(ui.VISIBLE)+b'\xff\xff'),(ui.MAPS,bytes(1536)),
                    (ui.TEMPLATES,b''.join(struct.pack('<HHIII',32,24,0,1536,U+ui.MAPS) for i in range(7))),
                    (ui.CENTER_SHIFT,bytes(4)),(ui.icon_colours.TILES,ui.icon_colours.resources()[1]),
                    (ui.icon_colours.PALETTE,ui.icon_colours.palettes()),(ui.icon_colours.OLD_PALETTE,bytes(64))):
        link.add(U+off,pad(data),name='renderer data',
                 pointer_offsets=range(12,7*16,16) if off==ui.TEMPLATES else ())
    submenu=bytearray(b'\xff'*0x40);submenu[sub.COUNT-sub.COMPACT]=0
    link.add(S+sub.COMPACT,submenu,name='submenu orders')
    link.add(T+targets.TARGETS,b'\xff'*8+bytes(8),name='ally targets')
    reloads=[(23 if module is rewards else 26,a,o,n) for module,source in ((targets,T),(lifecycle,L),(rewards,Q))
             for a,n,o in (module.patches(source,exp_gauges,exp_bonus) if module is rewards else module.patches(source)) if a>=0x21d8a40]
    link.add(RELOAD_TABLE,bytes(4+16*len(reloads)),name='overlay reload entries')
    link.add(RELOAD_COUNTS,bytes(16),name='reload state')
    for module,source in ((rewards,Q),(lifecycle,L),(separation,F),(font_oam,G)):
        for at,data in module.data(source):link.add(at,data,name=module.__name__+' storage')
    link.add(STATE,bytes(4)+b'\xff'*4+bytes(24),name='bundle owner')
    rows=[];indices=bytearray()
    for data in maps:
        for i in range(0,len(data),64):
            row=data[i:i+64]
            if row not in rows:rows.append(row)
            indices.append(rows.index(row))
    assert len(rows)<=256
    link.add(MAP_TABLE,bytes(indices),name='background row indices')
    if parchment:
        offsets=[];encoded=bytearray(len(rows)*2)
        for row in rows:
            offsets.append(len(encoded));words=struct.unpack('<32H',row);i=0
            while i<32:
                n=1
                while i+n<32 and words[i+n]==words[i]:n+=1
                encoded.extend(struct.pack('<HH',n,words[i]));i+=n
        assert len(encoded)<65536
        struct.pack_into('<'+'H'*len(rows),encoded,0,*offsets)
        link.add(MAP_RLE,pad(bytes(encoded)),name='run-length background rows')
    else:link.add(MAP_RLE,b''.join(rows),name='unique background rows')
    link.add(BG_PALETTE,palette,name='BG palette')
    link.add(BG_TILES,struct.pack('<I',len(tiles))+b''.join(struct.pack('<I',i)+d for i,d in tiles),name='BG pixels')
    patches=[]
    for module,source in ((ui,U),(sub,S),(targets,T),(turns,R),(lifecycle,L),(rewards,Q),(separation,F),(font_oam,G)):
        for at,new,old in (module.patches(source,party_count) if module is ui else module.patches(source,exp_gauges,exp_bonus) if module is rewards else module.patches(source)):
            if module is sub and at==0x217d5a8:new=asm(f'cmp r9,#{party_count}',at)
            ov=23 if module is rewards else 0xffffffff if at<0x21536e0 else 26 if at>=0x21d8a40 else 0
            if ov in (23,26):continue  # Owned by the reload table, once only.
            for i in range(0,len(new),4):patches.append((ov,at+i,old[i:i+4],new[i:i+4]))
    patches.append((0xffffffff,turns.LOADER,asm(f'b {HUD_LOADER}',turns.LOADER),asm(f'b {R+0x300}',turns.LOADER)))
    patches.append((0,0x2172814,asm('cmp r7,#4',0x2172814),asm('cmp r7,#6',0x2172814)))
    if buffs:
        for at,new,old in buffs_mod.patches(B):
            for i in range(0,len(new),4):patches.append((0,at+i,old[i:i+4],new[i:i+4]))
    if swap:
        for at,new,old in swap_mod.patches(W):
            for i in range(0,len(new),4):patches.append((0,at+i,old[i:i+4],new[i:i+4]))
    assert len({a for _,a,_,_ in patches})==len(patches)
    link.add(PATCH_TABLE,bytes(4+16*len(patches)),name='native patch signatures')
    result=bytearray(link.link())
    def table(at,rows):
        data=struct.pack('<I',len(rows))
        for ov,a,o,n in rows:data+=struct.pack('<II',ov,a)+o+link.patch(a,n)
        off=link.address(at)-base;result[off:off+len(data)]=data
    table(RELOAD_TABLE,reloads);table(PATCH_TABLE,patches)
    result[:8]=MAGIC
    struct.pack_into('<8I',result,8,len(result),base,link.address(INITIALIZE),
        link.address(PATCH_TABLE),link.address(STATE),link.address(RELOAD_COUNTS),
        link.address(U+ui.icon_colours.OLD_PALETTE),language)
    struct.pack_into('<I',result,52,link.address(CLEANUP))
    struct.pack_into('<I',result,56,link.address(RELOAD_TABLE))
    return link,bytes(result)

def package(language,party_count=6,exp_gauges=False,exp_bonus=False,top_aligned=False,parchment=False,buffs=False,swap=False):
    link,data=build(NOMINAL,language,party_count,exp_gauges,exp_bonus,top_aligned,parchment,buffs,swap);_,second=build(NOMINAL+0x10000,language,party_count,exp_gauges,exp_bonus,top_aligned,parchment,buffs,swap)
    entries=relocations(data,second,0x10000)
    for delta in (-0x1200,0x1000,0x10000):
        assert relocate(data,entries,delta,)==build(NOMINAL+delta,language,party_count,exp_gauges,exp_bonus,top_aligned,parchment,buffs,swap)[1]
    out=bytearray(data)
    offset=len(out);out.extend(b''.join(struct.pack('<I',at|kind<<30) for at,kind in entries))
    struct.pack_into('<II',out,40,offset,len(entries))
    out.extend(pad(GUARD));struct.pack_into('<I',out,48,len(out))
    cap=0xB000 if swap else (0xA000 if buffs else 0x8000)
    assert len(out)<=cap,(len(out),cap)
    return bytes(out),dict(bytes=len(out),relocation_entries=len(entries),
        initializer_offset=link.address(INITIALIZE)-NOMINAL,language=language,party_count=party_count)
