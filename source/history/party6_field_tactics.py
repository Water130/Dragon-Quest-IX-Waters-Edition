# Historical Water’s Edition patch source. See README.md in this directory.
"""Six actors in the native field tactics, formation-rank and colour menu.

The three columns and native policy choices stay intact. Physical IDs remain
unchanged. Extra colour-button palettes are borrowed only while this menu is
open, then restored. Three extra selection rectangles have owned storage.
"""
from build_mod import ROOT,asm
from party6_object_probe import canonical
from party6_field_inventory import ORDER,COUNT,SELECT_BASE
from party6_heal_all import BASE as PREV,SIZE as PREV_SIZE
from party6_field_hud_rom import ACTIVE

BASE=PREV+PREV_SIZE
SIZE=0x1000
GUARD=b'P6-TACTICS-END!!'
COLOUR_BUFFERS=BASE+0xe00
PALETTE_BACKUP=BASE+0xe40
PALETTE_OWNED=BASE+0xe80
EXTRA_RECTS=BASE+0xd00
RESIDENT=0x23d6700
RESIDENT_SIZE=0x100


def build():
    code=[];patch=[];cursor=BASE
    def direct(at,old,new):
        patch.append(('overlay2',at,asm(new,at),asm(old,at)))
    def hook(at,old,body,condition=''):
        nonlocal cursor
        data=asm(body+f'; b {at+4}; .ltorg',cursor)
        code.append((cursor,data));direct(at,old,f'b{condition} {cursor}');cursor+=len(data)
    hook(0x2167998,'push {r4-r10,lr}',f'''push {{r0-r12,lr}}; bl {SELECT_BASE+0x800}
        pop {{r0-r12,lr}}; push {{r4-r10,lr}}''')
    for at,reg,ptr,off,byte,cond in (
        (0x215f948,'r5','r1',0xc73,True,''),(0x216002c,'r3','r3',0x73,False,''),
        (0x2162138,'r1','r0',0x73,False,''),(0x2167a8c,'r8','r1',0x73,False,''),
        (0x2167ab4,'r2','r0',0x73,False,''),(0x2167af0,'r2','r1',0x73,False,''),
        (0x2167b2c,'r1','r0',0x73,False,''),(0x2167b68,'r1','r1',0x73,False,'eq'),
        (0x2167bb8,'r0','r0',0x73,False,''),(0x2167be0,'r0','r0',0x73,False,''),
        (0x2167c64,'r1','r0',0x73,False,'')):
        hook(at,f'ldr{"b" if byte else "sb"}{cond} {reg},[{ptr},#{off}]',
             f'ldr {reg},={COUNT}; ldrb {reg},[{reg}]',cond)
    hook(0x215f950,'add r1,r1,#0x1c00',f'ldr r1,={ORDER}')
    direct(0x215f9d0,'ldrsb r0,[r0,r8]','ldrb r0,[r0,r8]')
    hook(0x2167bc8,'ldrsblt r0,[r0,#0x6e]',f'''push {{ip}}
        ldr ip,={ORDER}; ldrb r0,[ip,sb]; pop {{ip}}''','lt')
    for at,reg,ptr in ((0x215fce0,'r1','r1'),(0x2167a44,'r0','r0'),
        (0x2167cd4,'sb','r0'),(0x2167fac,'r1','r0'),(0x2168144,'r5','r0')):
        old=f'ldrsb {reg},[{ptr},#0x20]'
        hook(at,old,f'''{old}; push {{ip}}; mrs ip,cpsr
            {canonical(reg)}; msr cpsr_f,ip; pop {{ip}}''')

    # Native palette 9+physical only accepts the original IDs. Use two bounded
    # extra palette slots for the colour buttons, retaining actual actor IDs.
    # This palette helper also serves Equipment. Only tactics and its colour
    # picker borrow the two extra palettes; other menus retain the native list.
    hook(0x2161ab0,'ldrb r8,[r7,#0xf7c]',f'''push {{ip,lr}}; mrs lr,cpsr
        ldr ip,=0x21d83ac; ldr ip,[ip]; add ip,ip,#0x1000; ldr ip,[ip,#0xbb8]
        cmp ip,#24; cmpne ip,#28; bne ordinary_palette_list
        ldr r8,={COUNT}; ldrb r8,[r8]; ldr r7,={ORDER-0xf78}; b palette_list_done
      ordinary_palette_list: ldrb r8,[r7,#0xf7c]
      palette_list_done: msr cpsr_f,lr; pop {{ip,lr}}''')
    hook(0x2161acc,'ldrsb sl,[r0,#0x78]',f'''ldrsb sl,[r0,#0x78]
        push {{ip}}; mrs ip,cpsr; {canonical('sl')}; msr cpsr_f,ip; pop {{ip}}''')
    hook(0x2161af4,'ldrb r0,[r0,#0x56a]',f'''ldrb r0,[r0,#0x56a]
        push {{r0-r12,lr}}; mrs ip,cpsr; push {{ip,lr}}
        cmp sl,#233; moveq r4,#6; beq extra_colour
        cmp sl,#234; bne colour_loaded; mov r4,#7
      extra_colour:
        mov r5,r0
        ldr r0,={PALETTE_OWNED}; ldr r1,[r0]; cmp r1,#1; beq palette_reserved
        mov r1,#1; str r1,[r0]; ldr r0,={PALETTE_BACKUP}
        ldr r1,=0x50002c0; mov r2,#32
      backup_palette:
        ldrh r3,[r1],#2; strh r3,[r0],#2; subs r2,r2,#1; bne backup_palette
      palette_reserved:
        sub r6,r4,#6; ldr r0,={COLOUR_BUFFERS}
        add r6,r0,r6,lsl#5
        mov r0,r6; ldr r1,=0x5000320; mov r2,#16
      copy_colour_base:
        ldrh r3,[r1],#2; strh r3,[r0],#2; subs r2,r2,#1; bne copy_colour_base
        bl 0x20a6094; and r5,r5,#15; add r0,r0,r5,lsl#5
        ldrh r1,[r0,#30]; strh r1,[r6,#30]
        mov r0,r6; mov r1,#32; bl 0x20c8300
        mov r0,r6; lsl r1,r4,#5; mov r2,#32; bl 0x20c58dc
      colour_loaded:
        pop {{ip,lr}}; msr cpsr_f,ip; pop {{r0-r12,lr}}''')
    hook(0x2161af8,'add r2,sl,#9','''push {ip}; mrs ip,cpsr
        cmp sl,#233; moveq r2,#6; beq palette_done
        cmp sl,#234; moveq r2,#7; addne r2,sl,#9
      palette_done: msr cpsr_f,ip; pop {ip}''')
    hook(0x215ac38,'ldrb r7,[r4,#0xc73]',f'ldr r7,={COUNT}; ldrb r7,[r7]')
    hook(0x215ac4c,'ldrsb sb,[r0,#0x6e]',f'ldr sb,={ORDER}; ldrb sb,[sb,r8]')
    direct(0x215ad24,'add r0,sb,#0x50','add r0,r8,#0x58')
    hook(0x215ad30,'add r0,sb,#9','''push {ip}; mrs ip,cpsr
        cmp sb,#233; moveq r0,#6; beq button_palette_done
        cmp sb,#234; moveq r0,#7; addne r0,sb,#9
      button_palette_done: msr cpsr_f,ip; pop {ip}''')
    for at in (0x2167cac,0x2167e70):
        hook(at,'mov r0,r4',f'''push {{r0-r3,ip,lr}}; mrs ip,cpsr; push {{ip,lr}}
            ldr r0,={PALETTE_OWNED}; ldr r1,[r0]; cmp r1,#1; bne palette_released
            mov r1,#0; str r1,[r0]; ldr r0,={PALETTE_BACKUP}; mov r1,#64; bl 0x20c8300
            ldr r0,={PALETTE_BACKUP}; mov r1,#0xc0; mov r2,#64; bl 0x20c58dc
          palette_released:
            pop {{ip,lr}}; msr cpsr_f,ip; pop {{r0-r3,ip,lr}}; mov r0,r4''')

    # Native windows have exactly 18 rectangles. The two last colour cells
    # contain only a spacer, so do not feed unsupported N=18/19 markup to the
    # native parser. Record their geometry separately, retaining the native
    # three-column logical indices (and the copied Done rectangle at 20).
    hook(0x215fac0,'bl 0x2041b80',f'''cmp r1,#18; bge extra_cell
        bl 0x2041b80; b cell_done
      extra_cell:
        push {{r0-r3,ip,lr}}; mov r1,r2; bl 0x2042068
        ldr r0,={EXTRA_RECTS-36}; add r0,r0,r7,lsl#1
        ldrsh r1,[fp,#2]; cmp r1,#208; movhi r1,#208; strh r1,[r0,#12]
        mov r1,#11; mul r1,r8,r1; add r1,r1,#20; strh r1,[r0,#48]
        mov r1,#32; strh r1,[r0,#84]; mov r1,#11; strh r1,[r0,#120]
        pop {{r0-r3,ip,lr}}
      cell_done:''')
    hook(0x215faa8,'ldrsh r1,[fp,#2]',f'''ldrsh r1,[fp,#2]
        push {{ip,lr}}; mrs lr,cpsr; ldr ip,={COUNT}; ldrb ip,[ip]
        cmp ip,#4; bls column_done; cmp r1,#208; movhi r1,#208
      column_done: msr cpsr_f,lr; pop {{ip,lr}}''')
    # Shared getter/setter dispatches remain resident because ARM9 survives
    # overlay changes. Only overlay 2, this window and indices 18..20 redirect;
    # every other caller keeps the original strict 18-cell bound.
    resident_cursor=RESIDENT
    for at,next_at in ((0x204c62c,0x204c630),(0x204c66c,0x204c670)):
        helper=cursor
        data=asm(f'ldr r0,={EXTRA_RECTS-36}; cmp r1,#21; b {next_at}; .ltorg',helper)
        code.append((helper,data));cursor+=len(data)
        data=asm(f'''push {{ip,lr}}; mrs lr,cpsr
            cmp r1,#18; blt native; cmp r1,#21; bge native
            ldr ip,={ACTIVE}; ldr ip,[ip]; cmp ip,#2; bne native
            ldrb ip,[r0,#0xc4]; cmp ip,#24; bne native
            ldr ip,={COUNT}; ldrb ip,[ip]; cmp ip,#4; bls native
            ldr ip,={BASE+SIZE-16}; ldr ip,[ip]; ldr lr,={int.from_bytes(GUARD[:4],'little')}
            cmp ip,lr; bne native
            pop {{ip,lr}}; b {helper}
          native: pop {{ip,lr}}; cmp r1,#18; b {next_at}; .ltorg''',resident_cursor)
        assert len(data)<=0x80
        code.append((resident_cursor,data))
        patch.append(('arm9',at,asm(f'b {resident_cursor}',at),asm('cmp r1,#18',at)))
        resident_cursor+=0x80

    # Six rows at eleven pixels, full native glyph size. Explicit positions
    # avoid changing the shared newline control used by other menus.
    hook(0x215f9f0,'mov r0,#1',f'''push {{r0-r3,ip,lr}}
        ldr ip,={COUNT}; ldrb ip,[ip]; cmp ip,#4; bls row_done
        mov r0,sb; mov r1,#4; mov r2,#11; mul r2,r8,r2; add r2,r2,#20
        bl 0x2041aa0
      row_done: pop {{r0-r3,ip,lr}}; mov r0,#1''')
    hook(0x215faf8,'ldr r2,[r1,r5,lsl#2]','''cmp r5,#4
        ldrls r2,[r1,r5,lsl#2]; movhi r2,#88''')
    hook(0x215fb28,'ldr r1,[r1,r5,lsl#2]','''cmp r5,#4
        ldrls r1,[r1,r5,lsl#2]; movhi r1,#86''')
    hook(0x215ff70,'add r0,r5,#1',f'''push {{r0-r3,ip,lr}}
        ldr ip,={COUNT}; ldrb ip,[ip]; cmp ip,#4; bls detail_done
        mov r0,sb; mov r1,#10; mov r2,#10; mul r2,r6,r2; add r2,r2,#18
        bl 0x2041aa0
      detail_done: pop {{r0-r3,ip,lr}}; add r0,r5,#1''')
    # The detail panel's height follows its content; constrain both lower
    # panels after their native builders have established the main height.
    hook(0x215f854,'ldrsh r5,[r0,#0xaa]',f'''ldrsh r5,[r0,#0xaa]
        push {{r0-r3,ip,lr}}; ldr ip,={COUNT}; ldrb ip,[ip]; cmp ip,#4; bls geometry_done
        add r0,r6,#0xe00; add r0,r0,#0xc8; mov r1,#0x1a; bl 0x205d82c
        cmp r0,#0; movne r1,#9; strhne r1,[r0,#0xaa]
        add r0,r6,#0xe00; add r0,r0,#0xc8; mov r1,#0x1b; bl 0x205d82c
        cmp r0,#0; movne r1,#9; strhne r1,[r0,#0xaa]
      geometry_done: pop {{r0-r3,ip,lr}}''')
    assert cursor<BASE+SIZE-16
    code.append((EXTRA_RECTS-16,b'P6-RECTS-BEGIN!!'))
    code.append((EXTRA_RECTS+0xa0,b'P6-RECTS-END!!!!'))
    code.append((PALETTE_OWNED+16,b'P6-COLOURS-END!!'))
    code.append((BASE+SIZE-16,GUARD))
    return code,patch


def run(emu):
    def read(a,n):return bytes(emu.memory.read(a,a+n,1,False))
    def write(a,b):emu.memory.write(a,a+len(b),1,b)
    code,patch=build()
    for _,a,new,old in patch:assert read(a,len(old))==old,hex(a)
    for a,b in code:write(a,b)
    for _,a,new,old in patch:write(a,new)
    return dict(experimental=True,installed=False,patches=len(patch))
