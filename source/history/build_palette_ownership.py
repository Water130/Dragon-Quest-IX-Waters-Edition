# Historical Water’s Edition patch source. See README.md in this directory.
"""Incremental v11; only replaces descriptor palette reset code in v10."""
import struct,shutil
from build_mod import ROOT
from install_party6 import TARGET,sha,write
import ndspy.rom,ndspy.code
import party6_palette_pool as old
import party6_palette_ownership as fix
OLD='78d0fc7bb98c8e52ce5dc15df61c7e8f707bd5fd48dc565876d0809208e2c9e4'
OUT=ROOT/'build/party6/palette_ownership'
ROM=OUT/'Dragon Quest IX - Palette ownership.nds'

def main():
    assert sha(TARGET)==OLD
    assert shutil.disk_usage(ROOT).free-2*TARGET.stat().st_size>5*1024**3
    OUT.mkdir(exist_ok=True)
    rom=ndspy.rom.NintendoDSRom(TARGET.read_bytes())
    main=ndspy.code.MainCodeFile(rom.arm9,rom.arm9RamAddress)
    at,code=fix.compiled();previous=dict(old.compiled())[at]
    s=next(s for s in main.sections if s.ramAddress<=at<s.ramAddress+len(s.data))
    offset=at-s.ramAddress
    assert bytes(s.data[offset:offset+len(previous)])==previous
    assert not any(s.data[offset+len(previous):offset+0x100])
    s.data[offset:offset+0x100]=code+bytes(0x100-len(code))
    rom.arm9=main.save(compress=True);rom.saveToFile(ROM)
    after=ndspy.rom.NintendoDSRom(ROM.read_bytes());before=ndspy.rom.NintendoDSRom(TARGET.read_bytes())
    assert after.files==before.files and after.arm7==before.arm7
    assert after.arm9OverlayTable==before.arm9OverlayTable
    m0=ndspy.code.MainCodeFile(before.arm9,before.arm9RamAddress)
    m1=ndspy.code.MainCodeFile(after.arm9,after.arm9RamAddress)
    assert len(m0.sections)==len(m1.sections)
    differences=[]
    for a,b in zip(m0.sections,m1.sections):
        assert (a.ramAddress,a.bssSize,len(a.data))==(b.ramAddress,b.bssSize,len(b.data))
        differences.extend(a.ramAddress+i for i,(x,y) in enumerate(zip(a.data,b.data)) if x!=y)
    compression_field=before.arm9RamAddress+m0.codeSettingsOffs+0x14
    assert differences and all(at<=a<at+0x100 or compression_field<=a<compression_field+4 for a in differences)
    write(OUT/'manifest.json',dict(sha256=sha(ROM),source_sha256=OLD,output=str(ROM),
        changed_function=hex(at),changed_bytes=len(differences),compression_metadata=hex(compression_field),resident_budget_unchanged=True,
        all_rom_files_unchanged=True,save_format_unchanged=True,
        source_modules={n:sha(ROOT/'tools'/n) for n in ('party6_palette_ownership.py','build_palette_ownership.py')}))
    print('BUILT',sha(ROM),'changed decoded ARM bytes',len(differences),flush=True)
