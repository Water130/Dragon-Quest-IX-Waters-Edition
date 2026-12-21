# Historical Water’s Edition patch source. See README.md in this directory.
from preimages import expected_hex
"""In-place ARM9 patch for transient colour changes on field HUD rows 5/6.

Run with Python -B and the path to a v124/v125 ROM for a read-only check.
No new memory, calls, tables or slots. The active-row RGB writer is unchanged.
"""
import hashlib
import struct
from pathlib import Path

ENTRY = 0x023D18E0
START = ENTRY + 4
END = 0x023D190C
LITERALS = 0x023D195C
LIMIT = 0x023D196C
V124_ROUTINE = 'f3a795a735c03b5f39405c575efaac597b86c040e1d849c518605f4f7a407101'
BEFORE = bytes.fromhex(expected_hex(40, "59dee80587dbbca12f222e58637a4f4c7fe082749528951d63eb8168303333fd"))


def patches():
    """Return one (VA, old, new) triple for the SHA-locked v124 builder."""
    from build_mod import asm
    # All scratch registers are already saved by the entry push. Load the
    # existing three adjacent constants together to reclaim one instruction.
    # r4 = SIDE is needed at END. r5 and r6 are reset at END and 0x023D1918.
    # Keep index 2 out of the copy even briefly: the actor-specific STRH at
    # 0x023D1944 is its sole writer. Masking it there would be too late.
    new = asm("""
        add r6, pc, #0x70
        ldmia r6, {r0, r1, r4}
        sub r5, r1, #96
        mov r2, #30
      copy:
        ldrh r3, [r0, r2]
        cmp r2, #4
        strhne r3, [r1, r2]
        strhne r3, [r5, r2]
        subs r2, r2, #2
        bpl copy
    """, START)
    if START + 8 + 0x70 != LITERALS or len(new) != len(BEFORE) or START + len(new) != END:
        raise ValueError('Unexpected field HUD layout')
    return [(START, BEFORE, new)]


def _routine(path):
    with path.open('rb') as f:
        f.seek(32)
        off, _, base, length = struct.unpack('<4I', f.read(16))
        assert 0 < length < 0x400000
        f.seek(off)
        arm = f.read(length)
    start, end, src = struct.unpack_from('<3I', arm, arm.index(struct.pack('<I', 0xDEC00621))-28)
    for pos in range(start, end, 12):
        addr, size, _ = struct.unpack_from('<3I', arm, pos-base)
        if addr <= ENTRY < LIMIT <= addr+size:
            return arm[src-base+ENTRY-addr:src-base+LIMIT-addr]
        src += size
    raise ValueError('Missing field HUD palette code')
