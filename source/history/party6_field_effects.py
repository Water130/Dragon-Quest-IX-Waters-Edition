# Historical Water’s Edition patch source. See README.md in this directory.
"""Bounded six-target field effects, including every native context consumer.

The original 0x3c-byte record embeds two four-row result arrays. The replacement
is 0x58 bytes: six target bytes, two six-row arrays and the native trailer. Each
caller's stack storage and the deferred copy are relocated with the record.
"""
import re
import struct
from build_mod import ROOT, asm
from party6_object_probe import canonical
from party6_field_selectors import SIDE
import party6_field_inventory as inventory

BASE = 0x217dbe0
SIZE = 0x1000
CONTEXT_SIZE = 0x58
PRIMARY = 0xc
SECONDARY = 0x30
TRAILER = 0x54
PERSIST = BASE + 0xe00
GUARD = b'P6-EFFECTS-END!!'
CONTEXT_GUARD = b'P6-EFFECT-CTX!!!'

# Audited native stack frames. The spell function has unrelated objects between
# its contexts; append new slots rather than moving those unrelated locals.
FRAMES = (
    (0x2157634, 0x2157cc4, 0x48, 0x70, ((0xc, 0xc),), (8, 0x64)),
    (0x2157d40, 0x21594c4, 0x19c, 0x2ac,
     ((0x6c, 0x19c), (0xa8, 0x1f4), (0x10c, 0x24c)), (0x5c, 0x2a4)),
    (0x21594e8, 0x2159764, 0x8c, 0x144,
     ((0x14, 0x8c), (0x50, 0xe4)), (0x10, 0x13c)),
    (0x21665b0, 0x216798c, 0xc4, 0xe4, ((0x88, 0x88),), None),
)


def context_offset(old):
    assert 0 <= old < 0x3c
    return old if old < 8 else old + (4 if old < 0x20 else 0x10 if old < 0x38 else 0x1c)


def stack_changes():
    """Return only verified direct SP references into the four audited frames."""
    from capstone import Cs, CS_ARCH_ARM, CS_MODE_ARM
    raw = (ROOT / 'analysis/overlay_002.bin').read_bytes()
    md = Cs(CS_ARCH_ARM, CS_MODE_ARM)
    md.skipdata = True
    result = []
    for lo, hi, old_frame, new_frame, contexts, targets in FRAMES:
        for i in md.disasm(raw[lo-0x21536e0:hi-0x21536e0], lo):
            old = i.mnemonic + ' ' + i.op_str
            if old in (f'sub sp, sp, #0x{old_frame:x}', f'add sp, sp, #0x{old_frame:x}'):
                result.append((i.address, old, old.replace(f'#0x{old_frame:x}', f'#0x{new_frame:x}'), 'frame'))
                continue
            if i.address == 0x2158084:
                # This alias is followed by STRH r3,[r1,#0xc8].
                assert old == 'add r1, sp, #0x44'
                result.append((i.address, old, 'add r1, sp, #0x184', 'alias'))
                continue
            match = re.fullmatch(r'(?:add (?:r\d+|sb|sl|fp|ip), sp, |(?:str|ldr)[a-z]* (?:r\d+|sb|sl|fp|ip), \[sp, )#(0x[0-9a-f]+|[0-9]+)\]?', old)
            if not match:
                continue
            offset = int(match[1], 0)
            new_offset = offset
            kind = None
            if targets and offset == targets[0]:
                new_offset = targets[1]
                kind = 'targets'
            else:
                for start, replacement in contexts:
                    if start <= offset < start + 0x3c:
                        new_offset = replacement + context_offset(offset - start)
                        kind = 'context'
                        break
            if new_offset != offset:
                result.append((i.address, old, old[:match.start(1)] + hex(new_offset) + old[match.end(1):], kind))
    assert sum(kind == 'frame' for _, _, _, kind in result) == 8
    return result


def build():
    code = []
    patches = []
    cursor = BASE

    def direct(at, old, new):
        a, b = asm(new, at), asm(old, at)
        assert len(a) == len(b) == 4, (hex(at), old, new)
        patches.append(('overlay2', at, a, b))

    def routine(body):
        nonlocal cursor
        at = cursor
        data = asm(body + '; .ltorg', at)
        code.append((at, data))
        cursor += len(data)
        return at

    def hook(at, old, body):
        helper = routine(body + f'; b {at+4}')
        direct(at, old, f'b {helper}')

    def canon(at, old, reg):
        hook(at, old, f'{old}; push {{ip}}; mrs ip,cpsr; {canonical(reg)}; msr cpsr_f,ip; pop {{ip}}')

    collector = routine(f'''
        push {{r4-r8,sb,ip,lr}}
        mov r4,r0; mov r5,r1; ldr r6,={SIDE}
        ldrb r7,[r6,#6]; ldrb r2,[r6,#7]
        cmp r2,#1; bne original
        cmp r7,#1; blo original; cmp r7,#6; bhi original
        mov r8,#0; mov sb,#0
      collect:
        ldrb r1,[r6,r8]
        cmp r1,#3; bls valid
        cmp r1,#233; cmpne r1,#234; bne next
      valid:
        mov r0,r4; bl 0x200fe00; cmp r0,#0; beq next
        ldrb r1,[r6,r8]; strb r1,[r5,sb]; add sb,sb,#1
      next:
        add r8,r8,#1; cmp r8,r7; blo collect
        mov r0,sb; pop {{r4-r8,sb,ip,pc}}
      original:
        mov r0,r4; mov r1,r5; pop {{r4-r8,sb,ip,lr}}; b 0x20114fc
    ''')
    for at in (0x2157b10, 0x2158050, 0x21595b0):
        direct(at, 'bl 0x20114fc', f'bl {collector}')
    for at in (0x2157b00, 0x2158040, 0x21595a0):
        direct(at, 'mov r1,#4', 'mov r1,#8')

    for at, old, new, kind in stack_changes():
        # Halfword ARM accesses have only an eight-bit immediate. New appended
        # spell contexts exceed it; use a scratch address with no flag changes.
        if new.startswith(('strh ', 'ldrsh ', 'ldrh ')) and int(re.search(r'#(0x[0-9a-f]+)', new)[1], 0) > 255:
            op, operands = new.split(' ', 1)
            reg = operands.split(',')[0]
            assert reg != 'ip'
            off = int(re.search(r'#(0x[0-9a-f]+)', new)[1], 0)
            hook(at, old, f'push {{ip}}; ldr ip,={off+4}; add ip,sp,ip; {op} {reg},[ip]; pop {{ip}}')
        else:
            direct(at, old, new)

    direct(0x2157cfc, 'add sl,r7,#8', 'add sl,r7,#0xc')
    direct(0x2157d00, 'add sb,r7,#0x20', 'add sb,r7,#0x30')
    direct(0x2157d2c, 'cmp r5,#4', 'cmp r5,#6')
    direct(0x2157d38, 'str r0,[r7,#0x38]', 'str r0,[r7,#0x54]')
    for at, reg in ((0x2153d34,'r6'),(0x2153f04,'r7'),(0x2154098,'r5'),
                    (0x21542ac,'r6'),(0x2154560,'r6'),(0x2154728,'r7')):
        direct(at, f'cmp {reg},#4', f'cmp {reg},#6')
    for at, reg, ctx, cond in (
        (0x2153d0c,'r4','sb',''), (0x2153d18,'r4','sb','ne'),
        (0x2153edc,'r5','sb',''), (0x2153ee8,'r5','sb','ne'),
        (0x2154060,'r0','sb',''), (0x2154070,'fp','sb','secondary'),
        (0x2154284,'r4','sl',''), (0x2154290,'r4','sl','ne'),
        (0x2154538,'r4','sb',''), (0x2154544,'r4','sb','ne'),
        (0x2154700,'r6','sl',''), (0x215470c,'r6','sl','ne'),
        (0x2154840,'r0','r4',''), (0x2159940,'r7','r4',''),
        (0x215a3ac,'r0','sb',''), (0x216c528,'r5','sl','')):
        before, after = (8, PRIMARY) if not cond else (0x20, SECONDARY)
        suffix = '' if cond == 'secondary' else cond
        direct(at, f'add{suffix} {reg},{ctx},#{before}', f'add{suffix} {reg},{ctx},#{after}')
    for at, op, reg, ctx, before, after in (
        (0x21548a4,'strb','r0','r4',8,PRIMARY),
        (0x21548ac,'str','r5','r4',0x38,TRAILER),
        (0x2159bac,'ldrb','r0','r4',0x20,SECONDARY),
        (0x215a2ac,'ldrb','r0','sb',8,PRIMARY),
        (0x216c58c,'ldrsh','r0','r3',0x22,SECONDARY+2)):
        direct(at, f'{op} {reg},[{ctx},#{before}]', f'{op} {reg},[{ctx},#{after}]')

    # Deferred effects must never reuse the original parent+1cc8 allocation.
    for at, reg in ((0x2157bd8,'r0'),(0x2157bec,'r0'),(0x2158154,'r0'),
                    (0x2158168,'r0'),(0x2159030,'r0'),(0x2159044,'r0'),
                    (0x216b058,'r1'),(0x216b0a4,'r1'),(0x216b0e8,'r0')):
        hook(at, f'add {reg},{reg},#0x1c00', f'ldr {reg},={PERSIST}')
    for at in (0x2157bf0,0x215816c,0x2159048):
        direct(at, 'mov r2,#0x3c', 'mov r2,#0x58')
    hook(0x216aef0, 'ldrsb r1,[r0,#0xcc]', f'''push {{ip}}
        sub r1,r0,sl; sub r1,r1,#0x1c00; ldr ip,={PERSIST+4}
        ldrb r1,[ip,r1]; pop {{ip}}''')
    for at, reg, ptr in ((0x216af0c,'r0','r8'),(0x216af9c,'r6','r3'),(0x216b004,'r2','r3')):
        hook(at, f'ldrb {reg},[{ptr},#0xccb]', f'ldr {reg},={PERSIST+3}; ldrb {reg},[{reg}]')
    for at, old, reg, off in (
        (0x216af44,'add r0,r0,#0x1000','r0',PRIMARY),
        (0x216af48,'add r1,r1,#0x1c00','r1',SECONDARY),
        (0x216afd0,'add r7,r1,#0x1000','r7',PRIMARY),
        (0x216afd8,'add r8,r2,#0x1c00','r8',SECONDARY)):
        hook(at, old, f'ldr {reg},={PERSIST+off}')
    for at in (0x216b064,0x216b0c0):
        hook(at, 'ldr r1,[r0,#0xd00]', f'ldr r1,={PERSIST+TRAILER}; ldr r1,[r1]')

    # Physical IDs are signed in native byte fields. Preserve other sentinels.
    for at, reg, mem in (
        (0x21582dc,'r1','r1,sb'),(0x2158314,'r1','r1,sb'),
        (0x2159998,'r1','r4,#2'),(0x21599bc,'r1','r4,#2'),
        (0x2159a24,'r1','r4,#4'),(0x2159a48,'r1','r4,#4'),
        (0x2159c08,'r1','r4,#2'),(0x2159ce8,'r0','r0,#4'),
        (0x215a13c,'r1','sb,#2'),(0x215a164,'r1','sb,#2'),
        (0x215a1d0,'r1','r0,#0x21'),(0x215a338,'r0','r0,#0x20'),
        (0x215a40c,'r1','fp,r8'),(0x215a440,'r1','fp,r8'),
        (0x215a504,'r0','r0,#0x20'),(0x216ae20,'r1','r0,#0x21'),
        (0x216b038,'r1','r0,#0x20'),(0x216c540,'sb','r0,#4')):
        canon(at, f'ldrsb {reg},[{mem}]', reg)

    # Keep the native descriptor bounded to three remote peers plus its host.
    # Its fourth ID byte holds the count, not a fourth target. Extra local
    # characters are recognised by the same scoped owner check as item use.
    owner_patch = next(new for _,at,new,_ in inventory.build()[1] if at == 0x2153d5c)
    disp = struct.unpack('<I', owner_patch)[0] & 0xffffff
    if disp & 0x800000:
        disp -= 0x1000000
    owner_check = 0x2153d5c + 8 + disp*4
    direct(0x216c54c, 'bl 0x2086f00', f'bl {owner_check}')
    hook(0x216c558, 'add r0,sp,#0x10', 'cmp r7,#3; bhs 0x216c5f8; add r0,sp,#0x10')
    assert cursor < PERSIST-16, hex(cursor)
    assert len({a for _,a,_,_ in patches}) == len(patches)
    code.extend(((PERSIST-16,CONTEXT_GUARD),(PERSIST,bytes(CONTEXT_SIZE)),
                 (PERSIST+CONTEXT_SIZE,CONTEXT_GUARD),(BASE+SIZE-16,GUARD)))
    return code, patches


def run(emu):
    code, patches = build()
    for _, at, _, old in patches:
        assert bytes(emu.memory.read(at,at+len(old),1,False)) == old, hex(at)
    for at, data in code:
        emu.memory.write(at,at+len(data),1,data)
    for _, at, new, _ in patches:
        emu.memory.write(at,at+len(new),1,new)
    return dict(experimental=True, installed=False, context_bytes=CONTEXT_SIZE,
                pending=['native effect and message regression','Heal All party expansion'])
