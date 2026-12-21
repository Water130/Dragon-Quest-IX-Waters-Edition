# Historical Water’s Edition patch source. See README.md in this directory.
"""Incremental v8 candidate preserving all v7 data and resident neighbors."""
import json,shutil,struct,hashlib
from pathlib import Path
from build_mod import ROOT,asm
import ndspy.rom,ndspy.code
import party6_extended_memory as m
OUT=ROOT/'build/party6/extended_memory'
ROM=OUT/'Dragon Quest IX - Party6 extended memory.nds'
OLD='0cb769b33b4f57ff703b531e70728c6200a99bad547c84c09ed8f38d55711592'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    OUT.mkdir(exist_ok=True)
    source=Path(json.loads((ROOT/'build/installation.json').read_text())['installed_path'])
    assert sha(source)==OLD and shutil.disk_usage(ROOT).free-3*source.stat().st_size>5*1024**3
    rom=ndspy.rom.NintendoDSRom(source.read_bytes());original=rom.arm9
    main=ndspy.code.MainCodeFile(rom.arm9,rom.arm9RamAddress)
    patches=[]
    for at,blob in m.compiled()+[(0x20afe90,asm(f'b {m.FREE}',0x20afe90))]:
        s=next(s for s in main.sections if s.ramAddress<=at<s.ramAddress+len(s.data));off=at-s.ramAddress
        old=bytes(s.data[off:off+len(blob)])
        if at==m.FREE:assert old==bytes(len(old))
        if at==0x20afe90:assert old==asm('push {r3,lr}',at)
        s.data[off:off+len(blob)]=blob
        patches.append(dict(address=hex(at),before=old.hex(),after=blob.hex()))
    assert struct.unpack_from('<I',main.sections[0].data,0xc861c)[0]==0x23d6000
    rom.arm9=main.save(compress=True);rom.saveToFile(ROM)
    check=ndspy.rom.NintendoDSRom(ROM.read_bytes())
    assert check.files==rom.files and check.arm7==rom.arm7 and check.arm9OverlayTable==rom.arm9OverlayTable
    report=dict(sha256=sha(ROM),source_sha256=OLD,output=str(ROM),patches=patches,
        heap=[hex(m.HEAP),hex(m.END)],native_heap_bytes=m.END-m.HEAP,
        extra_low_ram_reserved=0,mode_detection=True,four_mib_fallback='v7',
        source_modules={n:sha(ROOT/'tools'/n) for n in ('party6_extended_memory.py','build_party6_extended_memory.py')})
    (OUT/'manifest.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print('Built',sha(ROM),'heap bytes',m.END-m.HEAP)
