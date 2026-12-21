# Historical Water’s Edition patch source. See README.md in this directory.
"""v6 player-only growth for eight formerly fixed offensive abilities.

Run the original amount calculation first, with identical RNG consumption, then
add a bounded integer base bonus before the native damage handler/modifiers.
No action flags, range tables, healing, enemy or guest formula is changed.
"""
import struct
from build_mod import ROOT,asm

OLD='a94340714e811e0c6634dbcfa0647184b0bc147a7c6ea983271459c0f6aa2992'
BASE=0x2187000; ORIGINAL=BASE+0x100; BONUS=BASE+0x140; TABLE=BASE+0x300
END=TABLE+8*16
SITE=0x21e7bc0
# Stat bits: 1 strength (live), 2 deftness (live), 4 battle charm,
# 8 battle magical might. They follow the same fields as native hybrid skills.
PROFILES=[
 dict(id=119,fr='Frappocalypse',en='Crackerwhack',mask=1,stat_fr='Force',stat_en='Strength',low=200,high=999,base=175,peak=350,spread=15),
 dict(id=120,fr='Mégabanga',en='Big Banga',mask=9,stat_fr='Force + Puissance magique',stat_en='Strength + Magical might',low=500,high=1998,base=300,peak=550,spread=60),
 dict(id=124,fr='Lancer étoilé',en='Starburst Throw',mask=10,stat_fr='Adresse + Puissance magique',stat_en='Deftness + Magical might',low=200,high=1998,base=105,peak=250,spread=10),
 dict(id=133,fr='Tir de lumière',en='Shining Shot',mask=10,stat_fr='Adresse + Puissance magique',stat_en='Deftness + Magical might',low=300,high=1998,base=150,peak=350,spread=5),
 dict(id=140,fr='Jet de pierre',en='Stone’s Throw',mask=3,stat_fr='Force + Adresse',stat_en='Strength + Deftness',low=50,high=1998,base=17,peak=90,spread=7),
 dict(id=167,fr='Solo d’enfer',en='Hot Lick',mask=12,stat_fr='Charme + Puissance magique',stat_en='Charm + Magical might',low=50,high=1998,base=20,peak=140,spread=3),
 dict(id=195,fr='Soirée disco',en='Disco Stew',mask=4,stat_fr='Charme',stat_en='Charm',low=200,high=999,base=210,peak=450,spread=25),
 dict(id=479,fr='Ruée vers l’or',en='Gold Rush',mask=6,stat_fr='Charme + Adresse',stat_en='Charm + Deftness',low=500,high=1998,base=550,peak=850,spread=30),
]
BY_ID={p['id']:p for p in PROFILES}

def bonus(p,stats):
    value=sum(v for bit,v in zip((1,2,4,8),stats) if p['mask']&bit)
    return (p['peak']-p['base'])*min(max(value-p['low'],0),p['high']-p['low'])//(p['high']-p['low'])

def compiled():
    result=[]
    def emit(at,text,size):
        code=asm(text+'; .ltorg',at);assert len(code)<=size,(hex(at),len(code),size)
        result.append((at,code))
    # Keep the fifth stack argument in its ABI position when entering the
    # original prologue. The native body has an unchanged stack frame.
    emit(BASE,f'''push {{r4-r8,lr}}; mov r4,r1; mov r5,r3;
        ldr r6,[sp,#24]; sub sp,sp,#8; str r6,[sp];
        bl {ORIGINAL}; add sp,sp,#8; mov r8,r0;
        cmp r6,#0; beq done; mov r0,r4; ldr r1,[r5,#4];
        lsl r1,r1,#20; lsr r1,r1,#20; bl {BONUS}; add r8,r8,r0;
      done: mov r0,r8; pop {{r4-r8,pc}}''',0x100)
    emit(ORIGINAL,f'''push {{r4-r10,lr}}; b {SITE+4}''',0x40)
    emit(BONUS,f'''push {{r4-r8,lr}}; mov r4,r0;
        cmp r4,#3; bls player; cmp r4,#233; cmpne r4,#234; bne zero;
      player: ldr r5,={TABLE}; mov r2,#8;
      search: ldrh r3,[r5]; cmp r3,r1; beq found;
        add r5,r5,#16; subs r2,r2,#1; bne search; b zero;
      found: bl 0x200f398; mov r1,r4; bl 0x200ff2c;
        cmp r0,#0; beq zero; ldr r1,[r0,#0x150]; ldr r2,[r0,#0x138];
        cmp r1,#0; cmpne r2,#0; beq zero;
        ldrh r6,[r5,#2]; ldr r7,=1023; mov r4,#0;
        tst r6,#1; ldrne r3,[r1]; andne r3,r3,r7; addne r4,r4,r3;
        tst r6,#2; ldrne r3,[r1,#4]; andne r3,r3,r7; addne r4,r4,r3;
        ldr r2,[r2,#0x10]; tst r6,#4; andne r3,r2,r7; addne r4,r4,r3;
        tst r6,#8; movne r3,r2,lsr #10; andne r3,r3,r7; addne r4,r4,r3;
        ldrh r1,[r5,#4]; cmp r4,r1; bls zero;
        sub r4,r4,r1; ldrh r2,[r5,#6]; sub r1,r2,r1;
        cmp r4,r1; movhi r4,r1; ldrh r2,[r5,#8]; mul r0,r4,r2;
        bl 0x200cf44; pop {{r4-r8,pc}};
      zero: mov r0,#0; pop {{r4-r8,pc}}''',0x1c0)
    result.append((TABLE,b''.join(struct.pack('<8H',p['id'],p['mask'],p['low'],p['high'],p['peak']-p['base'],p['base'],p['spread'],0) for p in PROFILES)))
    return result

def patches():
    return [(24,SITE,asm(f'b {BASE}',SITE),asm('push {r4-r10,lr}',SITE))]
