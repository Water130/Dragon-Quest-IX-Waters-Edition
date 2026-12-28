"""Build 154 (PR #25): centre status ailment icons and hide the level on battle cards.

Credit to @simplysanatori (Sana).
Updates the 136-byte ailment hook block at offset 0x168 inside all 12 battle bundles
(water/btl1..6_{fr,en}.bin) in-place with zero extra RAM and zero NitroFS repack:
  - Leaves the ailment icon centred under the hero's name (original game X coordinate).
  - Clears the level label tiles (columns 4..6 on rows (r4+8)>>3 and (r4+3)>>3) in the
    battle menu's per-frame tilemap ([r7, #0x8D8]) using the blank box background tile
    from column 7, so the vocation icons and level return automatically once cured.
"""
from pathlib import Path
import zlib

from formats import Reader

NOMINAL_BTL = 0x023B0000
AILMENT_OFF = 0x168
AILMENT_CRC = 0x0A6F0A4A

AILMENT_CODE = """
    push {r0-r3,r12,lr}; bl card; str r1,[sp,#4]; pop {r0-r3,r12,lr}; b first
card:
    and r1,r6,#255
    cmp r1,#206; moveq r1,#6
    cmp r1,#233; subhs r1,r1,#229
    add r1,r1,#68
    ldr r0,[r7,#0x8D8]
    mov r2,#8
    b row
    mov r0,r0; mov r0,r0
first:
    b 0x0217438C
    push {r0-r3,r12,lr}; bl card; str r1,[sp]; cmp r1,#0; pop {r0-r3,r12,lr}; b second
row:
    add r3,r4,r2; bic r3,r3,#7; add r3,r0,r3,lsl #3
    ldrh r12,[r3,#14]
    strh r12,[r3,#8]; strh r12,[r3,#10]; strh r12,[r3,#12]
    subs r2,r2,#5; bpl row
    bx lr
second:
    b 0x021743D0
"""


def apply(path, asm):
    at = NOMINAL_BTL + AILMENT_OFF
    code = asm(AILMENT_CODE, at)
    assert len(code) == 136
    with Path(path).open("r+b") as f:
        r = Reader(f)
        for lang in ("fr", "en"):
            for n in range(1, 7):
                name = f"water/btl{n}_{lang}.bin"
                fid = r.fs.idOf(name)
                lo, hi = r.spans[fid]
                pos = lo + AILMENT_OFF
                assert pos + len(code) <= hi, name
                f.seek(pos)
                old = f.read(len(code))
                assert zlib.crc32(old) == AILMENT_CRC, (name, hex(zlib.crc32(old)))
                for jump in (64, 132):  # Preserved relocation entries inside btl*.bin
                    assert code[jump : jump + 4] == old[jump : jump + 4], (name, jump)
                f.seek(pos)
                f.write(code)
                f.seek(pos)
                assert f.read(len(code)) == code, name
        f.flush()
