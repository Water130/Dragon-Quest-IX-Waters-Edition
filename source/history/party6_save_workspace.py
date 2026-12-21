# Historical Water’s Edition patch source. See README.md in this directory.
"""Serialize the native character block directly into its existing save bank.

With six field actors, allocation of save013 (0x2ca8 bytes) can fail. The
native routine then silently keeps the old four-character block. The bank
has already been read into owned file scratch space and is the destination
of every synchronous write through 02075ADC. Use its exact +0x88 slice, then
skip freeing that borrowed slice. Direct EEPROM callers retain allocation.
Only the two save013 call sites change; no global allocator override.
"""
from build_mod import ROOT,asm

BASE=0x23da6f0
SIZE=0x50
ALLOC=BASE
FREE=BASE+0x20
BLOCK_SIZE=0x2ca8

def build():
    allocate=asm('''ldr ip,[sp]; ldr ip,[ip,#4]; cmp ip,#0
        addne r0,ip,#0x88; bxne lr; b 0x2012d98''',ALLOC)
    release=asm('''ldr ip,[sp]; ldr ip,[ip,#4]; cmp ip,#0; beq native
        add ip,ip,#0x88; cmp r1,ip; bxeq lr
      native: b 0x2012db4''',FREE)
    assert len(allocate)<=0x20 and len(release)<=0x30
    raw=(ROOT/'analysis/arm9.bin').read_bytes()
    patches=[]
    for at,dest,old in ((0x20aa0b8,ALLOC,0x2012d98),(0x20aa668,FREE,0x2012db4)):
        expected=asm(f'bl {old}',at)
        assert raw[at-0x2000000:at-0x2000000+4]==expected
        patches.append(('arm9',at,asm(f'bl {dest}',at),expected))
    return [(ALLOC,allocate),(FREE,release)],patches
