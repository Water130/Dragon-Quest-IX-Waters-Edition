# Historical Water’s Edition patch source. See README.md in this directory.
"""Incremental v10, hash-locked v9 plus native read-only EXP bars."""
import json,struct,shutil
from build_mod import ROOT
from install_party6 import TARGET,sha,write
import ndspy.rom,ndspy.code
import party6_exp_gauges as bars
import party6_battle_bundle as bundle
import party6_battle_loader as loader
from party6_guest_all_sizes import EXTENDED_LOAD,compiled as old_loader
from party6_campaign_memory import MODEL_ALLOC
OLD='2baf88e744f398f6e7966279f0df6b04179d4182263afe5054f6726abcea582b'
OUT=ROOT/'build/party6/exp_gauges'
ROM=OUT/'Dragon Quest IX - EXP gauges.nds'

def main():
    assert sha(TARGET)==OLD
    assert shutil.disk_usage(ROOT).free-3*TARGET.stat().st_size>5*1024**3
    OUT.mkdir(exist_ok=True)
    rom=ndspy.rom.NintendoDSRom(TARGET.read_bytes());main=ndspy.code.MainCodeFile(rom.arm9,rom.arm9RamAddress)
    assert all(bars.BASE+bars.SIZE<=s.ramAddress or bars.BASE>=s.ramAddress+len(s.data)+s.bssSize for s in main.sections)
    main.sections.append(ndspy.code.MainCodeFile.Section(bars.image(),bars.BASE,0))
    assert struct.unpack_from('<I',main.sections[0].data,0xc861c)[0]==0x23d5000
    struct.pack_into('<I',main.sections[0].data,0xc861c,bars.BASE)
    address,old=old_loader()[0]
    new=loader.compiled(load_address=EXTENDED_LOAD,all_guest_sizes=True,allocator=MODEL_ALLOC,all_party_sizes=True)[0][1]
    assert address==EXTENDED_LOAD and len(new)<=len(old)
    s=next(s for s in main.sections if s.ramAddress<=address< s.ramAddress+len(s.data));o=address-s.ramAddress
    assert bytes(s.data[o:o+len(old)])==old
    s.data[o:o+len(old)]=new+bytes(len(old)-len(new))
    rows=[]
    for language,n in (('fr',2),('en',1)):
        for count in range(1,7):
            path=f'water/btl{count}_{language}.bin';fid=rom.filenames.idOf(path)
            old,oldinfo=bundle.package(n,count)
            assert rom.files[fid]==old,('v9 bundle reproduction differs',path)
            new,info=bundle.package(n,count,exp_gauges=True);rom.files[fid]=new
            rows.append(dict(path=path,before_bytes=len(old),**info))
    rom.arm9=main.save(compress=True);rom.saveToFile(ROM)
    check=ndspy.rom.NintendoDSRom(ROM.read_bytes())
    assert check.arm7==rom.arm7 and check.files==rom.files and check.arm9OverlayTable==rom.arm9OverlayTable
    sources=('party6_exp_gauges.py','party6_battle_rewards.py','party6_battle_bundle.py','party6_battle_loader.py','build_exp_gauges.py')
    write(OUT/'manifest.json',dict(sha256=sha(ROM),source_sha256=OLD,output=str(ROM),
        resident_bytes=bars.SIZE,root_heap_end=hex(bars.BASE),bars_inline=True,gameplay_xp_unchanged=True,
        palette_unchanged=True,bundles=rows,source_modules={n:sha(ROOT/'tools'/n) for n in sources}))
    print('BUILT',sha(ROM),'max bundle',max(r['bytes'] for r in rows),flush=True)
