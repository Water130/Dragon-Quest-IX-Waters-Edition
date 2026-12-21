# Historical Water’s Edition patch source. See README.md in this directory.
"""Material colours for the original 12 vocation icons; no silhouette edits.

Source: original EU data/ani/windata3.bncg, offset 0x510, 13 * 128 bytes.
Icon zero is the neutral emblem. Each icon is a native 16x16 4bpp tile block.
Only the battle copies use this palette; the shared system font is untouched.
"""
import hashlib, json, struct
from build_mod import ROOT

SOURCE_HASH = 'eac435fc431187af5549071414692262cc2672364f0a4e408415b81fe28143ed'
TILES = 0x5400
PALETTE = 0x5a80
OLD_PALETTE = 0x5ac0
PALETTE_BANK = 15
PALETTE_FIRST = 14
RGB = [
    (248,0,248), (224,224,224), (0,0,0), (48,48,48),
    (136,136,136), (192,192,192), (80,40,16), (144,80,32),
    (208,144,72), (168,112,16), (224,176,40), (248,224,120),
    (48,104,200), (128,184,248), (64,136,64), (160,80,200),
]
NAMES = [
    ('Embleme neutre', 'Neutral emblem'), ('Guerrier', 'Warrior'),
    ('Prêtre', 'Priest'), ('Mage', 'Mage'), ('Artiste martial', 'Martial artist'),
    ('Voleur', 'Thief'), ('Troubadour', 'Minstrel'), ('Gladiateur', 'Gladiator'),
    ('Armagicien', 'Armamentalist'), ('Paladin', 'Paladin'), ('Ranger', 'Ranger'),
    ('Sage', 'Sage'), ('Sommité', 'Luminary'),
]
SHADES = {
    'metal': {11:2, 1:3, 12:4, 9:5},
    'wood': {11:6, 1:7, 12:8, 9:8},
    'gold': {11:9, 1:10, 12:11, 9:11},
    'blue': {11:3, 1:12, 12:13, 9:5},
    'blue_ink': {11:12, 1:12, 12:13, 9:5},
    'hood': {11:12, 1:12, 12:13, 9:13},
    'green': {11:3, 1:14, 12:14, 9:5},
    'green_cover': {11:14, 1:14, 12:14, 9:5},
    'purple': {11:15, 1:3, 12:13, 9:5},
}

def material(job, x, y):
    if job == 0: return 'metal'
    # Follow the diagonal guard instead of a rectangular colour split, which
    # left one black square detached from the otherwise brown hilt.
    if job == 1: return 'wood' if y >= x+3 else 'metal'
    if job == 2: return 'hood'
    if job == 3: return 'wood' if y >= 7 else 'gold'
    if job == 4: return 'wood'
    if job == 5:
        if y <= 3 and x >= 7: return 'wood'
        return 'gold' if 5 <= x <= 8 and 4 <= y <= 6 else 'metal'
    if job == 6: return 'gold'
    if job == 7: return 'wood' if x in (5,6) and y >= 5 else 'metal'
    if job == 8: return 'gold' if x <= 3 or y <= 2 or y >= 9 else 'blue_ink'
    if job == 9: return 'blue' if 3 <= x <= 9 and 2 <= y <= 9 else 'metal'
    if job == 10:
        return 'gold' if 3 <= x <= 5 and y == 6 else 'green_cover'
    if job == 11: return 'gold' if 4 <= x <= 6 and 5 <= y <= 7 else 'purple'
    if job == 12: return 'metal' if 3 <= x <= 8 and 3 <= y <= 8 else 'gold'
    raise ValueError(job)

def offset(x,y):
    return ((y//8)*2+x//8)*32 + y%8*4 + x%8//2

def pixel(data,x,y):
    return data[offset(x,y)] >> (4*(x%2)) & 15

def resources():
    native = (ROOT/'analysis/party6_ui_assets/vocation_icons_native.bin').read_bytes()
    assert len(native) == 13*128 and hashlib.sha256(native).hexdigest() == SOURCE_HASH
    coloured = bytearray(len(native))
    changed = []
    for job in range(13):
        count = 0
        for y in range(16):
            for x in range(16):
                old = pixel(native[job*128:(job+1)*128],x,y)
                new = 0 if old == 0 else 1 if old == 14 else SHADES[material(job,x,y)][old]
                coloured[job*128+offset(x,y)] |= new << (4*(x%2))
                assert (old == 0) == (new == 0)
                assert (old == 14) == (new == 1)
                if old not in (0,14): count += 1
        changed.append(count)
    palette = struct.pack('<16H', *(r//8 | (g//8)<<5 | (b//8)<<10 for r,g,b in RGB))
    return native, bytes(coloured), palette, changed

def palettes():
    _,_,base,_ = resources()
    note = bytearray(base)
    for i,(r,g,b) in enumerate(((136,32,64),(224,64,104),(248,152,168)),9):
        struct.pack_into('<H',note,i*2,r//8|(g//8)<<5|(b//8)<<10)
    return bytes(note)+base

def compiled(base,asm):
    return [
        (base+0xd00, asm(f'''push {{ip}}; ldr ip,={base+TILES};
            sub r1,r9,#40; add r1,ip,r1,lsl #5;
            pop {{ip}}; b 0x02174818; .ltorg''',base+0xd00)),
        (base+0xd80, asm('''push {r0-r3,ip,lr};
            mov r0,r4; mov r1,r6; bl 0x0200fe00;
            mov r2,#15; cmp r0,#0; beq palette;
            ldr r0,[r0,#0x150]; ldr r0,[r0,#0x950]; cmp r0,#6;
            moveq r2,#14;
          palette:
            ldr r1,[sp,#4]; strb r2,[r1,#0x25];
            pop {r0-r3,ip,lr}; b 0x0205ac50''',base+0xd80)),
    ]

def patches(base,asm):
    return [(0x02174814,asm(f'b {base+0xd00}',0x02174814),asm('mov r1,r0',0x02174814)),
            (0x02181358,asm(f'bl {base+0xd80}',0x02181358),asm('bl 0x0205ac50',0x02181358))]

def preview():
    from PIL import Image, ImageDraw, ImageFont
    native,coloured,palette,counts = resources()
    old_palette = [(0,0,0)]*16
    for i,c in {0:(248,0,248),1:(48,48,48),9:(192,192,192),11:(0,0,0),
                12:(136,136,136),14:(224,224,224)}.items():old_palette[i]=c
    canvas = Image.new('RGB',(960,570),(28,32,40));draw=ImageDraw.Draw(canvas)
    font = ImageFont.truetype('segoeui.ttf',16)
    small = ImageFont.truetype('segoeui.ttf',12)
    for job in range(1,13):
        x=((job-1)%4)*240;y=((job-1)//4)*190
        draw.text((x+10,y+8),NAMES[job][0],font=font,fill=(240,240,240))
        draw.text((x+10,y+30),NAMES[job][1],font=small,fill=(170,180,195))
        job_rgb=RGB[:]
        if job == 6: job_rgb[9:12]=[(136,32,64),(224,64,104),(248,152,168)]
        for j,(data,pal) in enumerate(((native,old_palette),(coloured,job_rgb))):
            tile = Image.new('RGB',(16,16),(28,32,40))
            for yy in range(16):
                for xx in range(16):
                    idx=pixel(data[job*128:(job+1)*128],xx,yy)
                    if idx:tile.putpixel((xx,yy),pal[idx])
            canvas.paste(tile.resize((112,112),Image.Resampling.NEAREST),(x+8+j*114,y+54))
        draw.text((x+8,y+164),'Original',font=small,fill=(170,180,195))
        draw.text((x+122,y+164),'Couleurs / Colour',font=small,fill=(170,180,195))
    out=ROOT/'build/party6/vocation_icon_colours.png';canvas.save(out)
    report=dict(passed=True,source='data/ani/windata3.bncg',source_offset='0x510',
                source_sha256=SOURCE_HASH,icons=12,transparent_and_background_masks_identical=True,
                original_neutral_emblem_colours_preserved=True,palette_banks=[14,15],
                coloured_pixel_counts=counts[1:],installed=False,
                limitation='Battle runtime prototype; palettes 14/15 lifetime outside this UI not certified')
    (ROOT/'build/party6/vocation_icon_colours.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report,indent=2))
