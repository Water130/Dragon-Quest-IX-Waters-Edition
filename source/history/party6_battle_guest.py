# Historical Water’s Edition patch source. See README.md in this directory.
"""Experimental native attending fighter lifecycle for the six-member build.

Separate CE identity, copied native guest data, native tactics and models.
Code uses inventoried padding in our resident section, never Nintendo data.
Not a release certification: cold boot, both languages and exits must pass.
"""
import struct
from build_mod import asm
from party6_world_hud import FREE as WORLD_HUD_FREE
from party6_battle_entry_probe import BATTLE_PARTY

STATE=0x23dbf40
# STATE: 00/04 capture backing/user data; 08 resource manager; 0C lifecycle
# (0 idle, 1 captured, 2 battle, 3 return pending, 4 restored, FF aborted).
# 10/14/18 owned model backings; 1C .bact; 20 UI; 24 field-NPC manager;
# 2C native guest type; 30..47 saved native status; 4C valid VRAM snapshot.
# Only native types 1/2 fight. Types 3..5 keep the original field lifecycle.
CAPTURE=0x23d6ec8
EVICT=0x23da474
POOLS=0x23dbdd0
CTOR=0x23dc48c
MODEL=0x23dfe10
PUBLISH=0x23da0ec
ACTIVATE=0x23dc990
CLEANUP=0x23dc684
ALLOC=0x23dca6c
REBUILD=0x23dc854
RETURN_STATUS=0x23dcb40
ROLLBACK=0x23dd228
PATHS=0x23d8f80
VTABLE=0x23d6a24
BACT=VTABLE+8
STAND=VTABLE+16
ROOT=0x2114e20
SLOTS={CAPTURE:296,EVICT:396,POOLS:304,CTOR:372,MODEL:480,
       PUBLISH:532,ACTIVATE:112,CLEANUP:380,ALLOC:148,REBUILD:172,
       RETURN_STATUS:192,ROLLBACK:216}

def compiled():
    out=[]
    def emit(at,source):
        code=asm(source+'; .ltorg',at)
        assert len(code)<=SLOTS[at],(hex(at),len(code),SLOTS[at])
        out.append((at,code))
    emit(CAPTURE,f'''
      push {{r0-r8,lr}}; bl {WORLD_HUD_FREE}; ldr r4,={STATE}; ldr r0,[r4]; cmp r0,#0; bne done;
      ldr r0,={BATTLE_PARTY}; ldrh r0,[r0]; tst r0,#0x3000; beq done;
      bl 0x0200f398; mov r1,#206; bl 0x0200ff2c;
      movs r5,r0; beq done; ldr r6,[r5,#0x1c4]; cmp r6,#0; beq done;
      ldrb r0,[r6,#0x10]; tst r0,#8; beq done; and r7,r0,#7;
      cmp r7,#1; cmpne r7,#2; bne done;
      ldr r0,={ROOT}; mov r1,#0x1600; bl 0x02012d98;
      cmp r0,#0; beq done; mov r1,#0; str r1,[r4,#0x4c]; str r1,[r4,#0x1c]; str r0,[r4]; add r8,r0,#0x30; str r8,[r4,#4];
      mov r0,r8; mov r1,#0; mov r2,#0x1500; bl 0x02001aac;
      ldr r1,[r5,#0x150]; add r0,r8,#0x900; ldr r2,=0x964; bl 0x02001a40;
      add r0,r8,#0x1300; mov r1,r6; mov r2,#0x24; bl 0x02001a40;
      ldr r0,[sp]; str r0,[r4,#8]; mov r0,#1; str r0,[r4,#12]; str r7,[r4,#0x2c];
      done: pop {{r0-r8,lr}}; bl 0x021a316c; b 0x021648a4
    ''')
    emit(EVICT,f'''
      push {{r4-r8,lr}}; ldr r4,={STATE}; ldr r8,[r4,#8];
      bl 0x02027cb4; str r0,[r4,#0x24]; mov r5,r0; mov r6,#0;
      bl 0x0200f398; mov r7,r0;
      ids: mov r0,r7; add r1,r6,#0x70; bl 0x0200fd58;
      add r6,r6,#1; cmp r6,#48; blo ids;
      mov r6,#0;
      slots: mov r0,r5; bl 0x020289d4; add r5,r5,#0x318;
      add r6,r6,#1; cmp r6,#4; blo slots;
      add r5,r8,#0xd8; mov r6,#4; mov r7,#0;
      free: mov r0,r5; bl 0x020328c4; mov r4,r0;
      mov r0,r5; bl 0x02032740; mov r0,r5; bl 0x0203248c;
      ldr r0,={ROOT}; mov r1,r4; bl 0x02012db4;
      add r5,r5,#20; subs r6,r6,#1; bne free;
      cmp r7,#0; bne done; mov r7,#1; add r5,r8,#0x27c; mov r6,#4; b free;
      done: pop {{r4-r8,pc}}
    ''')
    emit(POOLS,f'''
      push {{r4-r8,lr}}; ldr r4,={STATE}; ldr r5,[r4,#8];
      ldr r1,[r4]; add r0,r5,#0xd8; mov r2,#0x1600; bl 0x02032500;
      add r0,r5,#0xd8; mov r1,#0x1500; bl 0x02032554;
      ldr r1,[r4,#4]; cmp r0,r1; bne fail;
      ldr r0,={ROOT}; mov r1,#0xb200; bl 0x02012d98;
      cmp r0,#0; beq fail; str r0,[r4,#0x10]; mov r1,r0;
      add r0,r5,#0xec; mov r2,#0xb200; bl 0x02032500;
      ldr r0,[r4,#0x2c]; cmp r0,#1; moveq r6,#0x1700; movne r6,#0x800;
      ldr r0,={ROOT}; mov r1,r6; bl 0x02012d98;
      cmp r0,#0; beq fail; str r0,[r4,#0x14]; mov r1,r0;
      add r0,r5,#0x100; mov r2,r6; bl 0x02032500;
      ldr r0,={ROOT}; mov r1,#0x1000; bl 0x02012d98;
      cmp r0,#0; beq fail; str r0,[r4,#0x18]; mov r1,r0;
      add r0,r5,#0x114; mov r2,#0x1000; bl 0x02032500;
      mov r0,#1; pop {{r4-r8,pc}};
      fail: mov r0,#0; pop {{r4-r8,pc}}
    ''')
    emit(ALLOC,f'''
      push {{r4-r6,lr}}; mov r4,r1; ldr r5,={STATE}; ldr r5,[r5,#8];
      add r5,r5,#0xec; mov r6,#3;
      loop: ldr r0,[r5]; mov r1,r4; mov r2,#4; bl 0x020af9c8;
      cmp r0,#0; popne {{r4-r6,pc}}; add r5,r5,#20; subs r6,r6,#1; bne loop;
      pop {{r4-r6,pc}}
    ''')
    emit(CTOR,f'''
      push {{r4-r8,lr}}; ldr r4,={STATE}; ldr r5,[r4,#4]; ldr r6,[r4,#8];
      mov r0,r5; bl 0x02054290; add r7,r5,#0x600;
      mov r0,r7; bl 0x02054674; mov r0,r7; add r1,r5,#0x900; bl 0x02053c5c;
      add r0,r5,#0x1300; str r0,[r7,#0x1c4]; str r5,[r7,#0x154];
      add r0,r5,#4; add r1,r6,#0xec; mov r2,#20; bl 0x02001a40;
      add r0,r5,#0x540; add r1,r6,#0xec; mov r2,#20; bl 0x02001a40;
      ldr r0,={VTABLE}; str r0,[r5,#8]; str r0,[r5,#0x544];
      add r0,r5,#0xcc; mov r1,#0x4000; mov r2,#0x600; bl 0x0207de58;
      mov r0,#1; str r0,[r4,#0x4c];
      ldr r0,[r5,#0x120]; cmp r0,#0x4000; bne failed;
      ldr r0,[r5,#0x138]; cmp r0,#0x600; bne failed;
      add r0,r5,#0x1340; bl 0x020bb710;
      add r0,r5,#0x1300; add r0,r0,#0x68; bl 0x020bb920;
      mov r0,#0; str r0,[r4,#0x1c]; mov r0,r5; mov r1,#0; bl {MODEL};
      cmp r0,#0; popeq {{r4-r8,pc}};
      add r0,r5,#0xcc; bl 0x0207dfbc;
      add r0,r5,#0x1340; bl 0x020bb750;
      add r0,r5,#0x1300; add r0,r0,#0x68; bl 0x020bb93c;
      mov r0,r7; mov r1,#1; bl 0x02037374;
      mov r0,r5; mov r1,#1; bl {MODEL}; cmp r0,#0;
      ldrne r0,[r4,#0x1c]; cmp r0,#0; movne r0,#1; pop {{r4-r8,pc}};
      failed: mov r0,#0; pop {{r4-r8,pc}}
    ''')
    emit(MODEL,f'''
      push {{r4-r8,lr}}; sub sp,sp,#0x38; mov r4,r0; mov r5,r1;
      ldr r6,={STATE}; ldr r0,[r6,#0x2c]; ldr r7,={PATHS};
      cmp r0,#1; addeq r7,r7,#64; add r0,r7,r5,lsl #5;
      ldr r1,=0x211e33c; add r2,sp,#8; bl 0x020750a8;
      cmp r0,#0; beq done; mov r8,r0;
      add r0,sp,#0x10; bl 0x0203db0c;
      str r8,[sp,#0x14]; ldr r0,[sp,#8]; str r0,[sp,#0x18];
      cmp r5,#0; addeq r0,r4,#4; addne r0,r4,#0x540;
      str r0,[sp,#0x1c]; mov r0,#1; str r0,[sp,#0x20]; str r5,[sp,#0x2c];
      cmp r5,#0; bne load; add r0,r4,#0xcc; bl 0x0207dfa0;
      load: add r0,r4,#0x600; add r1,sp,#0x10; mov r2,#0; bl 0x02036814;
      cmp r0,#0; beq done; ldr r0,[r6,#0x1c]; cmp r0,#0; bne success;
      mov r0,#1; str r0,[sp]; mov r0,r8; ldr r1,={BACT};
      add r2,sp,#4; add r3,sp,#8; bl 0x0207551c;
      cmp r0,#0; beq success; add r0,r4,#0x540;
      ldr r1,[sp,#4]; ldr r2,[sp,#8]; add r3,r6,#0x1c; bl 0x0216d1c4;
      success: mov r0,#1;
      done: add sp,sp,#0x38; pop {{r4-r8,pc}}
    ''')
    emit(ACTIVATE,f'''
      push {{r4,lr}}; ldr r4,={STATE}; str r0,[r4,#0x20];
      ldr r0,[r4,#12]; cmp r0,#1; bne done;
      bl {EVICT}; bl {POOLS}; cmp r0,#0; beq fail;
      bl {CTOR}; cmp r0,#0; beq fail; bl {PUBLISH};
      mov r0,#2; str r0,[r4,#12]; b done;
      fail: bl {ROLLBACK};
      done: pop {{r4,pc}}
    ''')
    emit(PUBLISH,f'''
      push {{r4-r8,lr}}; ldr r4,={STATE}; ldr r5,[r4,#4]; add r6,r5,#0x600;
      ldr r7,[r4,#0x20]; sub r8,r7,#0x3700; sub r8,r8,#0x60;
      mov r0,r6; ldr r1,=0x23d9ee8; bl 0x02053db0;
      mov r0,r6; ldr r1,=0x23d9da0; bl 0x02049c98;
      bl 0x0200f398; mov r1,#206; mov r2,r6; bl 0x0200fd48;
      ldr r0,[r6,#0x138]; ldr r1,[r6,#0x130]; ldr r2,[r6,#0x134]; bl 0x0208937c;
      mov r0,r6; ldr r1,[r4,#0x1c]; bl 0x02165480;
      add r0,r5,#0x1200; mov r1,#0; str r1,[r0,#0x4c];
      ldrb r0,[r6,#0xc1]; bic r0,r0,#3; orr r0,r0,#3; strb r0,[r6,#0xc1];
      ldrb r0,[r6,#0xc2]; orr r0,r0,#0x20; strb r0,[r6,#0xc2];
      mov r0,r6; ldr r1,=0x10a; mov r2,r1; mov r3,r1; bl 0x020374f0;
      add r0,r8,#0xe00; ldrh r1,[r0,#0xc8]; mov r0,r6; bl 0x02037600;
      mov r0,r6; mov r1,#0; bl 0x02033b98; mov r0,r6; bl 0x02037408;
      mov r0,r6; ldr r1,={STAND}; mov r2,#0; bl 0x02036e44;
      ldr r0,[r8,#0x2a0]; ldrb r1,[r0,#0x34]; orr r1,r1,#64; strb r1,[r0,#0x34];
      ldr r5,=0x23d89b0; mov r0,r5; bl 0x0216ff28;
      add r0,r7,#0xd0; str r0,[r5]; add r0,r7,#0xb8; str r0,[r5,#4];
      add r0,r7,#0x188; str r0,[r5,#0x38];
      mov r0,r5; mov r1,#206; mov r2,#0; bl 0x021710ac;
      mov r0,r5; bl 0x02171138; mov r0,r7; mov r1,#206; bl 0x02174738;
      mov r0,r8; bl 0x021675a0; mov r0,r8; bl 0x021676a8;
      mov r0,r8; bl 0x021677fc; mov r0,r8; bl 0x02167cd4;
      mov r0,r8; bl 0x02167dd8; mov r0,r6; bl 0x020398a4;
      pop {{r4-r8,pc}}
    ''')
    emit(CLEANUP,f'''
      push {{r0-r8,lr}}; bl 0x02172720; ldr r4,={STATE};
      ldr r0,[r4]; cmp r0,#0; beq done;
      ldr r1,[r4,#12]; cmp r1,#2; beq active;
      mov r1,r0; ldr r0,={ROOT}; bl 0x02012db4;
      mov r0,#0; str r0,[r4]; str r0,[r4,#4]; mov r0,#0xff; str r0,[r4,#12]; b done;
      active: ldr r5,[r4,#4]; ldr r7,[r4,#8];
      add r6,r5,#0x600; ldr r1,[r6,#0x130]; add r0,r4,#0x30; mov r2,#0x18; bl 0x02001a40;
      bl 0x0200f398; mov r1,#206; bl 0x0200fd58;
      mov r0,r6; bl 0x02037340; add r0,r5,#0xcc; bl 0x0207df60;
      add r0,r5,#0xcc; bl 0x020bb750; add r0,r5,#0x124; bl 0x020bb93c;
      add r5,r7,#0xd8; mov r8,#4;
      loop: mov r0,r5; bl 0x020328c4; mov r6,r0;
      mov r0,r5; bl 0x02032740; mov r0,r5; bl 0x0203248c;
      ldr r0,={ROOT}; mov r1,r6; bl 0x02012db4;
      add r5,r5,#20; subs r8,r8,#1; bne loop;
      bl {REBUILD}; mov r0,#0; str r0,[r4]; str r0,[r4,#4];
      str r0,[r4,#0x10]; str r0,[r4,#0x14]; str r0,[r4,#0x18]; str r0,[r4,#0x4c];
      mov r0,#3; str r0,[r4,#12];
      ldr r0,[r4,#0x20]; sub r0,r0,#0x3700; sub r0,r0,#0x60;
      ldr r0,[r0,#0x2a0]; ldrb r1,[r0,#0x34]; bic r1,r1,#64; strb r1,[r0,#0x34];
      ldr r0,=0x23d89b0; mvn r1,#0; str r1,[r0,#0x4c]; mov r1,#0; strb r1,[r0,#0x24];
      done: pop {{r0-r8,lr}}; b 0x021687b0
    ''')
    emit(REBUILD,f'''
      push {{r4-r8,lr}}; ldr r8,={STATE}; ldr r8,[r8,#8];
      add r4,r8,#0xd8; mov r5,#4; mov r6,#0x2c80; mov r7,#0;
      loop: ldr r0,={ROOT}; mov r1,r6; bl 0x02012d98;
      mov r1,r0; mov r0,r4; mov r2,r6; bl 0x02032500;
      add r4,r4,#20; subs r5,r5,#1; bne loop;
      cmp r7,#0; bne done; mov r7,#1;
      add r4,r8,#0x27c; mov r5,#4; mov r6,#0x400; b loop;
      done: bl 0x02027cb4; add r1,r8,#0xd8; add r2,r8,#0x27c; bl 0x020288a4;
      pop {{r4-r8,pc}}
    ''')
    emit(ROLLBACK,f'''
      push {{r4-r8,lr}}; ldr r4,={STATE}; ldr r5,[r4,#4];
      ldr r0,[r4,#0x4c]; cmp r0,#0; beq pools;
      add r0,r5,#0x600; bl 0x02037340;
      add r0,r5,#0xcc; bl 0x0207df60;
      add r0,r5,#0xcc; bl 0x020bb750; add r0,r5,#0x124; bl 0x020bb93c;
      pools: ldr r5,[r4,#8]; add r5,r5,#0xd8; mov r7,#4;
      loop: mov r0,r5; bl 0x020328c4; movs r6,r0; beq next;
      mov r0,r5; bl 0x02032740; mov r0,r5; bl 0x0203248c;
      ldr r0,={ROOT}; mov r1,r6; bl 0x02012db4;
      next: add r5,r5,#20; subs r7,r7,#1; bne loop;
      bl {REBUILD}; mov r0,#0; str r0,[r4]; str r0,[r4,#4];
      str r0,[r4,#0x10]; str r0,[r4,#0x14]; str r0,[r4,#0x18]; str r0,[r4,#0x4c];
      mov r0,#0xff; str r0,[r4,#12]; pop {{r4-r8,pc}}
    ''')
    emit(RETURN_STATUS,f'''
      push {{r0-r6,lr}}; bl 0x02191508; ldr r4,={STATE};
      ldr r0,[r4,#12]; cmp r0,#3; bne done;
      ldr r0,[sp]; cmp r0,#206; bne done; ldr r1,[sp,#4];
      ldrb r0,[r1,#0x10]; and r0,r0,#7; ldr r1,[r4,#0x2c]; cmp r0,r1; bne done;
      bl 0x0200f398; mov r1,#206; bl 0x0200ff2c;
      cmp r0,#0; beq done; ldr r0,[r0,#0x130]; add r1,r4,#0x30;
      mov r2,#0x18; bl 0x02001a40; mov r0,#4; str r0,[r4,#12];
      done: pop {{r0-r6,lr}}; b 0x021c214c
    ''')
    out.extend(((STATE,bytes(96)),(VTABLE,struct.pack('<2I',ALLOC,0x20afe10)+b'.bact\0\0\0stand\0\0\0'),
      (PATHS,b''.join(f'data/chara_sub/s{m:03d}{s}.chr'.encode().ljust(32,b'\0') for m in (17,19) for s in ('f','b')))))
    return out

def patches():
    return [(target,at,asm(f'b {new}',at),asm(old,at)) for target,at,new,old in (
      ('overlay0',0x21648a0,CAPTURE,'bl 0x21a316c'),
      ('overlay0',0x21687ac,CLEANUP,'bl 0x2172720'),
      ('overlay17',0x21c2148,RETURN_STATUS,'bl 0x2191508'))]
