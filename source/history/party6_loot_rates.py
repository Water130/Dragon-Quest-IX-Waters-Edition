# Historical Water’s Edition patch source. See README.md in this directory.
"""Independent x2 loot / Half-Inch / automatic theft, on audited v56 code.

No monster tables, save fields, RNG call counts, resident RAM or overlay sizes
change. Natural drops and automatic theft share rolls but receive ONE x2.
Half-Inch interpolates capped endpoints: doubling endpoints AND the cap makes
its resulting chance exactly twice v56 (including the native accessory).
"""
from build_mod import asm

V56 = 'd0c36c7b02ec6ddc37c3c6dd8087d5914287b804571c835846e92e59d2a2c257'
SIDE = 0x023DBF00

# (overlay, address, original instruction(s), replacement, purpose)
SPECS = (
    (24, 0x021DF9F0, 'sub r0,r0,#0x2080000', 'sub r0,r0,#0x1880000', 'Half-Inch high factor 6 -> 12'),
    (24, 0x021DFA00, 'sub r0,r0,#0x800000', 'mov r0,r0', 'Half-Inch endpoint cap 50 -> 100'),
    # r0 is the existing 100.0f literal, r1 is a binary-exact rarity fraction.
    # 0x42c80000 + 0x01000000 = 0x43c80000 = 400.0f. One native multiply
    # yields 4*p percent without allocating a new float literal or code cave.
    (24, 0x021DFAE8,
     'bl 0x0200c7d4; mov r1,r0; mov r0,#0x40000000; bl 0x0200c7d4',
     'add r0,r0,#0x1000000; bl 0x0200c7d4; mov r0,r0; mov r0,r0',
     'Half-Inch low factor 2 -> 4'),
    (23, 0x021F47EC, 'cmp r0,r8', 'cmp r0,r8,lsl #1', 'Boss item/map percent threshold x2'),
    (23, 0x021F4A08, 'cmp r0,#0; bne 0x021F4A6C', 'cmp r0,#1; bhi 0x021F4A6C', 'Rare drop / automatic theft x2'),
    (23, 0x021F4AD0, 'cmp r0,#0; bne 0x021F4B30', 'cmp r0,#1; bhi 0x021F4B30', 'Common drop / automatic theft x2'),
    # Read the already-published permanent formation; no guest or reserve actor.
    # SIDE's unused slots are FF. The existing actor lookup rejects them, and
    # the existing battle-membership check additionally rejects nonparticipants.
    (23, 0x021F4628,
     'sub r1,r7,#1; ldr r0,[sp,#0x28]; and r1,r1,#255; bl 0x02011528; mov r5,r0',
     'sub r1,r7,#1; mov r0,#0x02300000; add r0,r0,#0xdb000; add r0,r0,#0xf00; ldrb r5,[r0,r1]',
     'Automatic theft uses six-member permanent formation'),
    (23, 0x021F4B60, 'cmp r7,#5', 'cmp r7,#7', 'One natural pass plus six possible thieves'),
    # Native signed-byte owners confuse sparse IDs E9/EA with the FF sentinel.
    # Use unsigned IDs and test FF explicitly in BOTH award and message paths.
    (23, 0x021EEDD0, 'ldrsb r11,[r6,#5]; cmp r11,#0; bge 0x021EEDF4',
     'ldrb r11,[r6,#5]; cmp r11,#255; bne 0x021EEDF4', 'Award stolen loot to sparse party owner'),
    (23, 0x021F2ADC, 'ldrsb r7,[r7,#5]', 'ldrb r7,[r7,#5]', 'Read unsigned theft owner for message'),
    (23, 0x021F2C14, 'cmp r7,#0; blt 0x021F2C5C',
     'cmp r7,#255; beq 0x021F2C5C', 'Only FF is a natural chest; E9/EA are thieves'),
)


def patches():
    result = []
    for oid, addr, old, new, purpose in SPECS:
        before, after = asm(old, addr), asm(new, addr)
        assert len(before) == len(after)
        result.append((oid, addr, before, after, purpose))
    return result


def apply(overlays):
    report = []
    for oid, addr, before, after, purpose in patches():
        ov = overlays[oid]
        offset = addr - ov.ramAddress
        assert bytes(ov.data[offset:offset+len(before)]) == before, (oid, hex(addr), 'Unexpected base code')
        ov.data[offset:offset+len(after)] = after
        report.append(dict(overlay=oid, address=hex(addr), before=before.hex(), after=after.hex(), purpose=purpose))
    return report
