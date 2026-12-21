# Historical Water’s Edition patch source. See README.md in this directory.
"""Extend audited calculation predicates to permanent actors 233 and 234.

Only the comparison changes. The physical ID used by every subsequent lookup
is retained. Guests, enemies, negative sentinels and the four native IDs keep
their original flags. No coefficient or table changes. See parity_audit.asm.txt.
"""
from build_mod import asm

BASE = 0x2185600
# Explicit actor-ID checks only; never replace numeric #3/#4 comparisons by scan.
SITES = []

def group(overlay, register, purpose, addresses):
    SITES.extend((overlay, address, register, purpose) for address in addresses)

group(0, 'r4', 'player live data / exclude monster parameters', [0x215371c, 0x2153768])
group(0, 'r6', 'MP cost and player attack/defence caps', [0x2153814, 0x2153868, 0x2155a78, 0x2155b1c])
group(0, 'r6', 'family immunity, shield and evasion', [0x215607c, 0x215615c, 0x21562b4])
group(0, 'r4', 'charm and vocation traits', [0x2156434, 0x21564e4])
group(0, 'r6', 'vocation avoidance trait', [0x2156584])
group(0, 'r9', 'accuracy and stat scaling', [0x21567e4, 0x2156884])
group(0, 'r5', 'critical calculation', [0x2156cfc])
group(0, 'r8', 'attacker shield bypass', [0x2156e80])
group(0, 'r6', 'defender shield mastery', [0x2156efc])
group(24, 'r1', 'level/stat skill handlers', [
    0x21d90d0, 0x21d93e4, 0x21d9484, 0x21d9524, 0x21d96d8,
    0x21d97b0, 0x21d98c0, 0x21d99d0, 0x21d9ae0, 0x21d9b94,
    0x21d9c84, 0x21d9d88, 0x21d9e68, 0x21d9f78, 0x21da088,
    0x21da170, 0x21da250, 0x21da330, 0x21da488])
group(24, 'r5', 'Wolf Whistle deftness', [0x21da40c])
group(24, 'r6', 'resurrection mending scaling', [0x21dd32c])
group(24, 'r5', 'resurrected player state', [0x21dd42c])
group(24, 'r9', 'final damage: tension, level, element, equipment', [
    0x21e6bfc, 0x21e6c54, 0x21e6ca0, 0x21e6dc4, 0x21e6f18,
    0x21e71e4, 0x21e76b0, 0x21e7978, 0x21e7a10])
group(24, 'r4', 'base spell and skill amount', [0x21e7bf4])
END = BASE + 32 * len(SITES)


def compiled():
    result = []
    for n, (_, at, reg, _) in enumerate(SITES):
        target = BASE + 32 * n
        code = asm(f'''push {{ip}}; mov ip,{reg};
            cmp ip,#233; cmpne ip,#234; moveq ip,#0;
            cmp ip,#3; pop {{ip}}; b {at+4}''', target)
        assert len(code) == 32
        result.append((target, code))
    return result


def patches():
    return [(ov, at, asm(f'b {BASE + 32*n}', at), asm(f'cmp {reg},#3', at))
            for n, (ov, at, reg, _) in enumerate(SITES)]
