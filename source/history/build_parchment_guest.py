# Historical Water’s Edition patch source. See README.md in this directory.
"""v15 candidate: restore the battle canvas's original parchment."""
import shutil
from build_mod import ROOT
from install_party6 import TARGET,sha,write
import ndspy.rom,ndspy.code
import party6_battle_bundle as bundle
import party6_guest_field_return as guest_return
OLD='93c0db2b13bf895d67d35712b68dc1600fdfb44a957bd80e75842077ac165c07'
OUT=ROOT/'build/party6/parchment_guest';ROM=OUT/'Dragon Quest IX - Parchment and guest.nds'


def main():
    assert sha(TARGET)==OLD
    assert shutil.disk_usage(ROOT).free-2*TARGET.stat().st_size>=5*1024**3
    OUT.mkdir(exist_ok=True)
    source=ndspy.rom.NintendoDSRom(TARGET.read_bytes());rom=ndspy.rom.NintendoDSRom(TARGET.read_bytes())
    changed=[];infos=[]
    for language,n in (('fr',2),('en',1)):
        for count in range(1,7):
            fid=rom.filenames.idOf(f'water/btl{count}_{language}.bin')
            before,_=bundle.package(n,count,True,True,True)
            assert source.files[fid]==before
            data,info=bundle.package(n,count,True,True,True,True)
            rom.files[fid]=data;changed.append(fid);infos.append(info)
    main=ndspy.code.MainCodeFile(rom.arm9,rom.arm9RamAddress)
    guest_patches=[]
    for at,new,old in guest_return.patches():
        section=next(s for s in main.sections if s.ramAddress<=at< s.ramAddress+len(s.data));off=at-section.ramAddress
        assert bytes(section.data[off:off+len(old)])==old,hex(at)
        section.data[off:off+len(new)]=new
        guest_patches.append(dict(address=hex(at),before=old.hex(),after=new.hex()))
    rom.arm9=main.save(compress=True)
    rom.saveToFile(ROM);check=ndspy.rom.NintendoDSRom(ROM.read_bytes())
    assert check.arm7==source.arm7
    assert check.arm9OverlayTable==source.arm9OverlayTable
    assert [i for i,(a,b) in enumerate(zip(source.files,check.files)) if a!=b]==sorted(changed)
    sources=('build_parchment_guest.py','party6_battle_bundle.py','party6_battle_parchment.py','party6_battle_ui_vanilla_roomier_probe.py','party6_guest_field_return.py')
    write(OUT/'manifest.json',dict(sha256=sha(ROM),source_sha256=OLD,bundles=infos,changed_files=changed,
        guest_position_patches=guest_patches,additional_reserved_memory_bytes=0,
        source_modules={n:sha(ROOT/'tools'/n) for n in sources}))
    print('BUILT',sha(ROM),'largest bundle',max(i['bytes'] for i in infos),flush=True)
