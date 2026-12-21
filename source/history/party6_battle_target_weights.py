# Historical Water’s Edition patch source. See README.md in this directory.
"""Eight bounded target weights, matching the native eight-ID input capacity.

2154f30 has shorts[8] at SP+8 and weights[4] at SP+18. Six eligible
allies wrote weights 4/5 over saved R3/R4. The restored R4=2 subsequently
replaced the battle/RNG context and wrote to ITCM address 0x1e.
Only locals grow; this function takes four register arguments, no stack args.
"""
from build_mod import asm


def compiled():
    return []


def patches():
    return [('overlay0', at, asm(new, at), asm(old, at)) for at,new,old in (
        (0x02154f34, 'sub sp,sp,#0x38', 'sub sp,sp,#0x28'),
        (0x02155144, 'add sp,sp,#0x38', 'add sp,sp,#0x28'),
    )]
