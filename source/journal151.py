"""Water's Edition • 32 simultaneous side quests, YDQP Build 150 -> 151.

Keep the quest manager (count, cleared bits, timestamps, trigger pointers) at its
usual address. Only the live vector moves. Files remain 64 KiB, two banks. Eight
records stay in the native save area. When needed, 24 more use the space after
Transmog, with a version tag, count and checksum inside the bank's protected data.
"""
import hashlib
import struct

MANAGER = 0x02109418
ROWS = 0x027B2500
SAVE, LOAD, CHECK = 0x027B2D50, 0x027B2E00, 0x027B2720
INSERT, REMOVE, RESET = 0x02096304, 0x0209646C, 0x02096414
PTR0, PTR2 = 0x02096438, 0x02096448
MARK = b"Q32\x01"
NATIVE, META, EXTRA, END = 0x3074, 0x74D8, 0x75E4, 0x7764
MAGIC = int.from_bytes(MARK, "little")
GUARD = b"Q32-CANARY-151!!"

def apply(path, asm):
    """Patch fixed-size uncompressed segments. Reject unexpected bytes or locations."""
    def word(v):
        return struct.pack('<I',v)
    with open(path, 'r+b') as f:
        head = f.read(0x60)
        arm, = struct.unpack_from('<I', head, 0x20)
        fat, _, ov = struct.unpack_from('<III', head, 0x48)
        assert arm == 0x4000
        def overlay(n):
            f.seek(ov+n*32)
            oid, base, size, _, _, _, fid, attr = struct.unpack('<8I',f.read(32))
            f.seek(fat+fid*8)
            start, end = struct.unpack('<II',f.read(8))
            assert oid == n and not (attr & (1<<24)) and end-start == size
            return start-base
        offsets = [(0x02000000,0x020F2E60,arm-0x02000000),
                   (0x023D6000,0x023E0000,arm+0xF4600-0x023D6000),
                   (0x027B0000,0x027D8000,arm+0x103600-0x027B0000),
                   (0x02157540,0x02157544,overlay(3)),
                   (0x021DF770,0x021DF774,overlay(24))]
        edits = []
        def put(at, data, old=None):
            delta, = [d for lo,hi,d in offsets if lo<=at and at+len(data)<=hi]
            f.seek(delta+at)
            orig = f.read(len(data))
            if isinstance(old,str):
                assert hashlib.sha256(orig).hexdigest()==old
            else:
                assert orig == (bytes(len(data)) if old is None else old), hex(at)
            assert all(at+len(data)<=a or at>=a+len(b) for a,b,_ in edits)
            edits.append((at,data,delta))
        def hook(at,old,new):
            put(at,asm(new,at),asm(old,at))
        def code(at,stop,src):
            data=asm(src+'\n.ltorg',at)
            assert 0<len(data)<=stop-at,(hex(at),len(data),stop-at)
            return data

        # The two original fixed-stack insertion/deletion routines are replaced
        # in place. Move records in the safe direction, including their counters.
        block=bytearray(0x230)
        def local(at,stop,src):
            data=code(at,stop,src)
            block[at-INSERT:at-INSERT+len(data)]=data
        local(INSERT,RESET,f"""
            push {{r1-r3}}
            push {{r4-r9,lr}}
            mov r4,r0
            ldrb r5,[r4]
            cmp r5,#32
            bhs fail
            lsl r6,r1,#23
            lsr r6,r6,#23
            cmp r6,#204
            bhs fail
            ldr r7,={ROWS}
            add r8,r7,r5,lsl #4
        scan:
            cmp r7,r8
            beq insert
            ldr r0,[r7]
            lsl r0,r0,#23
            cmp r6,r0,lsr #23
            beq fail
            blo shift
            add r7,r7,#16
            b scan
        shift:
            sub r8,r8,#16
            ldm r8,{{r0-r3}}
            add r9,r8,#16
            stm r9,{{r0-r3}}
            cmp r8,r7
            bhi shift
        insert:
            add r9,sp,#28
            ldm r9,{{r0-r3}}
            stm r7,{{r0-r3}}
            bl 0x0205ec44
            mov r1,r6
            mov r2,#2
            bl 0x0206e174
            add r5,r5,#1
            strb r5,[r4]
            mov r0,#1
            b done
        fail:
            mov r0,#0
        done:
            pop {{r4-r9,lr}}
            add sp,sp,#12
            bx lr
        """)
        local(REMOVE,0x02096534,f"""
            push {{r4-r8,lr}}
            mov r4,r0
            mov r5,r1
            ldrb r6,[r0]
            cmp r6,#32
            bhi fail
            bl 0x02096144
            movs r7,r0
            beq fail
            mov r0,r4
            add r1,r4,#0x400
            add r1,r1,#0xa8
            mov r2,r5
            bl 0x020960dc
            sub r6,r6,#1
            ldr r8,={ROWS}
            add r8,r8,r6,lsl #4
        loop:
            cmp r7,r8
            bhs last
            add ip,r7,#16
            ldm ip,{{r0-r3}}
            stm r7!,{{r0-r3}}
            b loop
        last:
            mov r0,r8
            mov r1,#0
            mov r2,#16
            bl 0x02001aac
            strb r6,[r4]
            mov r0,#1
            pop {{r4-r8,pc}}
        fail:
            mov r0,#0
            pop {{r4-r8,pc}}
        """)
        local(RESET,PTR0,f"""
            push {{r4,lr}}
            bl 0x02001aac
            ldr r0,={ROWS}
            mov r1,#0
            mov r2,#512
            pop {{r4,lr}}
            b 0x02001aac
        """)
        local(PTR0,PTR2,f"ldr r0,={ROWS}; bx lr")
        local(PTR2,REMOVE,f"ldr r2,={ROWS}; bx lr")
        put(INSERT,block,'1ac31a6a9991b5295eb0c3da19936fc6a859c6ed6913a00de63f4dc9f0c75508')

        # Acceptance condition (both senses), intake, lookup, parser and objectives.
        for at in (0x020617F8,0x02061808,0x020961D4):
            hook(at,'cmp r0,#8','cmp r0,#32')
        hook(0x0209554C,'bl 0x02001aac',f'bl {RESET}')
        put(0x02095370,word(ROWS),word(MANAGER+4))
        hook(0x02096164,'add r3,r0,#4',f'ldr r3,[pc,#{0x02095370-0x0209616c}]')
        # Operation 144 used a linear search with no end check. Share bounded lookup.
        for i,(before,after) in enumerate((
            ('add r3,r0,#4','ldrh r1,[r4,#2]'),
            ('b 0x02062cec','bl 0x02096144'),
            ('ldr r1,[r3]','movs r3,r0'),
            ('ldrh r0,[r4,#2]','beq 0x02062cf4'),
            ('lsl r2,r1,#23','ldr r1,[r3]'),
            ('cmp r0,r2,lsr #23','b 0x02062cd0'),
        )):
            hook(0x02062CB4+4*i,before,after)
        hook(0x02157540,'add r2,r0,#4',f'bl {PTR2}')
        hook(0x021DF770,'add r0,fp,#4',f'bl {PTR0}')

        # Autoload 7 gaps between the EXP bars and the two status panel modules.
        put(ROWS-16,GUARD)
        put(ROWS,bytes(512))
        put(ROWS+512,GUARD)
        put(SAVE,code(SAVE,LOAD,f"""
            push {{r0,r1,r4-r8,lr}}
            sub r4,r0,#0x88
            ldr r5,={MANAGER}
            ldrb r6,[r5]
            ldr r7,={NATIVE}
            add r7,r4,r7
            cmp r6,#8
            movhi r0,#8
            movls r0,r6
            strb r0,[r7]
            add r0,r7,#4
            ldr r1,={ROWS}
            mov r2,#128
            bl 0x02001a40
            ldr r7,={META}
            add r7,r4,r7
            mov r0,#0
            str r0,[r7]
            ldr r8,={EXTRA}
            add r8,r4,r8
            mov r0,r8
            cmp r6,#8
            movls r1,#0
            ldrhi r1,={ROWS+128}
            mov r2,#384
            blls 0x02001aac
            cmp r6,#8
            bls done
            bl 0x02001a40
            mov r0,r8
            mov r1,#384
            bl 0x01ff85b8
            ldr r1,={MAGIC}
            stm r7,{{r1,r6}}
            str r0,[r7,#8]
        done:
            pop {{r0,r1,r4-r8,lr}}
            b 0x027c0ea4
        """))
        put(LOAD,code(LOAD,0x027B2E80,f"""
            push {{r4-r6,lr}}
            mov r4,r0
            mov r5,r1
            bl 0x02001a40
            ldr r6,={ROWS}
            mov r0,r6
            add r1,r4,#4
            mov r2,#128
            bl 0x02001a40
            ldr r0,={META-NATIVE}
            add r3,r5,r0
            ldr r0,[r3]
            ldr r1,={MAGIC}
            cmp r0,r1
            ldreq r0,[r3,#4]
            strbeq r0,[r4]
            ldreq r1,={EXTRA-NATIVE}
            addeq r1,r5,r1
            movne r1,#0
            add r0,r6,#128
            mov r2,#384
            pop {{r4-r6,lr}}
            beq 0x02001a40
            b 0x02001aac
        """))
        put(CHECK,code(CHECK,0x027B2800,f"""
            ldr r2,={META-0x88}
            add r2,r0,r2
            ldr r3,[r2]
            ldr ip,={MAGIC}
            cmp r3,ip
            bne 0x01ff85b8
            push {{r0,r1,r4,lr}}
            mov r4,r2
            ldr r3,[r4,#4]
            sub r3,r3,#9
            cmp r3,#23
            bhi invalid
            ldr r2,={NATIVE-0x88}
            ldrb r2,[r0,r2]
            cmp r2,#8
            bne invalid
            ldr r2,={EXTRA-0x88}
            add r0,r0,r2
            mov r1,#384
            bl 0x01ff85b8
            ldr r1,[r4,#8]
            cmp r0,r1
            bne invalid
            pop {{r0,r1,r4,lr}}
            b 0x01ff85b8
        invalid:
            pop {{r0,r1,r4,lr}}
            ldr r0,[r0,#-4]
            mvn r0,r0
            bx lr
        """))
        for at in (0x020AAF88,0x020AB9C4,0x020ABD28):
            put(at,word(END),word(0x75E4))
        for at in (0x020AB318,0x020AB5D8):
            put(at,word(END-0x84),word(0x7560))
        hook(0x020AACD4,'bl 0x027c0ea4',f'bl {SAVE}')
        hook(0x023DA628,'b 0x01ff85b8',f'b {CHECK}')
        for at in (0x020AB100,0x020AB4BC):
            hook(at,'bl 0x02001a40',f'bl {LOAD}')
        for at,data,delta in edits:
            f.seek(delta+at)
            f.write(data)
        return [(hex(at),len(data)) for at,data,_ in edits]
