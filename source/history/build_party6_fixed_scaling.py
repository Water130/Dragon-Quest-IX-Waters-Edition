# Historical Water’s Edition patch source. See README.md in this directory.
"""Build v6 on the verified v5 ROM; only overlays 0/24 change."""
import json,shutil,hashlib
from pathlib import Path
import party6_fixed_scaling as m
import ndspy.rom,ndspy.code

OLD=m.OLD
OUT=m.ROOT/'build/party6/fixed_scaling'
ROM=OUT/'Dragon Quest IX - Party6 fixed scaling.nds'

def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def main():
    installed=json.loads((m.ROOT/'build/installation.json').read_text())
    source=Path(installed['installed_path'])
    if sha(source)!=OLD:source=m.ROOT/'build/rollback/Dragon Quest IX - Water Mod v5.nds'
    assert sha(source)==OLD
    tests=json.loads((OUT/'arm_tests.json').read_text())
    assert tests['passed'] and tests['module_sha256']==sha(m.ROOT/'tools/party6_fixed_scaling.py')
    free=shutil.disk_usage(OUT).free
    assert free-2*source.stat().st_size>=5*1024**3
    rom=ndspy.rom.NintendoDSRom(source.read_bytes());ovs=rom.loadArm9Overlays()
    before=[hashlib.sha256(f).hexdigest() for f in rom.files]
    ov=ovs[0]
    assert ov.ramAddress+len(ov.data)==0x2186cc0 and ov.bssSize==0
    assert m.END<ovs[17].ramAddress==0x218b5a0
    ov.data.extend(bytes(m.END-ov.ramAddress-len(ov.data)))
    for at,code in m.compiled():
        p=at-ov.ramAddress;assert not any(ov.data[p:p+len(code)]);ov.data[p:p+len(code)]=code
    proof=[]
    for ident,at,new,old in m.patches():
        data=ovs[ident].data;p=at-ovs[ident].ramAddress
        assert data[p:p+len(old)]==old,(ident,hex(at))
        data[p:p+len(new)]=new
        proof.append(dict(overlay=ident,address=hex(at),before=old.hex(),after=new.hex()))
    for i in (0,24):rom.files[ovs[i].fileID]=ovs[i].save(compress=False)
    rom.arm9OverlayTable=ndspy.code.saveOverlayTable(ovs);rom.saveToFile(ROM)
    check=ndspy.rom.NintendoDSRom(ROM.read_bytes())
    assert [i for i,f in enumerate(check.files) if hashlib.sha256(f).hexdigest()!=before[i]]==[0,24]
    assert check.arm9==rom.arm9 and sha(source)==OLD
    report=dict(output=str(ROM),sha256=sha(ROM),bytes=ROM.stat().st_size,source=str(source),source_sha256=OLD,
        code_range=[hex(m.BASE),hex(m.END)],profiles=m.PROFILES,
        scope='Eight player offensive fixed bases; original RNG and subsequent native modifiers retained.',
        healing_unchanged=True,enemy_and_guest_formulas_unchanged=True,action_tables_unchanged=True,
        source_modules={name:sha(m.ROOT/'tools'/name) for name in
            ('party6_fixed_scaling.py','test_party6_fixed_scaling.py','build_party6_fixed_scaling.py')},patches=proof,
        free_bytes_at_projected_peak=free-2*source.stat().st_size)
    (OUT/'manifest.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k not in ('profiles','source_modules')},indent=2))
