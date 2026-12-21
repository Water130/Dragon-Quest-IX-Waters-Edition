# Historical Water’s Edition patch source. See README.md in this directory.
"""Incremental v16: one allocation-icon descriptor, no shared palette writes."""
import shutil
from build_mod import ROOT
from install_party6 import TARGET,sha,write
import ndspy.rom,ndspy.code
import party6_skill_icon_palette as fix
OLD='447cb65700fad000d242199a3402a924fc4801a5a2e230373eac65a135e727b6'
OUT=ROOT/'build/party6/skill_icon_palette';ROM=OUT/'Dragon Quest IX - Skill icon palette.nds'

def main():
    assert sha(TARGET)==OLD
    assert shutil.disk_usage(ROOT).free-2*TARGET.stat().st_size>=5*1024**3
    OUT.mkdir(exist_ok=True)
    source=ndspy.rom.NintendoDSRom(TARGET.read_bytes());rom=ndspy.rom.NintendoDSRom(TARGET.read_bytes())
    ovs=ndspy.code.loadOverlayTable(rom.arm9OverlayTable,lambda i,f:rom.files[f]);ov=ovs[13]
    old=bytes(ov.data);changes=[]
    for at,new,expected in fix.patches():
        off=at-ov.ramAddress;assert bytes(ov.data[off:off+len(expected)])==expected,hex(at)
        ov.data[off:off+len(new)]=new
        changes.append(dict(address=hex(at),before=expected.hex(),after=new.hex()))
    allowed={at+i-ov.ramAddress for at,new,_ in fix.patches() for i in range(len(new))}
    assert {i for i,(a,b) in enumerate(zip(old,ov.data)) if a!=b}<=allowed
    rom.files[ov.fileID]=ov.save(compress=True);rom.arm9OverlayTable=ndspy.code.saveOverlayTable(ovs)
    rom.saveToFile(ROM)
    after=ndspy.rom.NintendoDSRom(ROM.read_bytes())
    assert after.arm9==source.arm9 and after.arm7==source.arm7
    assert [i for i,(a,b) in enumerate(zip(after.files,source.files)) if a!=b]==[ov.fileID]
    assert all(a==b for i,(a,b) in enumerate(zip(after.arm9OverlayTable,source.arm9OverlayTable)) if not 13*32<=i<14*32)
    check=ndspy.code.loadOverlayTable(after.arm9OverlayTable,lambda i,f:after.files[f])[13]
    assert check.data==ov.data and len(check.data)==len(old)
    write(OUT/'manifest.json',dict(sha256=sha(ROM),source_sha256=OLD,patches=changes,changed_file=ov.fileID,
        changed_overlay=13,additional_memory_bytes=0,arm9_and_other_files_unchanged=True,save_format_unchanged=True,
        source_modules={n:sha(ROOT/'tools'/n) for n in ('party6_skill_icon_palette.py','build_skill_icon_palette.py')}))
    print('BUILT',sha(ROM),flush=True)
