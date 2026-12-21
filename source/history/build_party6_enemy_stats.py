# Historical Water’s Edition patch source. See README.md in this directory.
"""Apply v5 statistics to the verified v4 ROM, with bounded resident storage."""
import json,shutil,hashlib
from pathlib import Path
import party6_enemy_stats as m
import ndspy.rom,ndspy.code

OLD='9940378a64d9bc30ef790745555ad2ad08634f044e6c73db6de07ba6b3258e95'
OUT=m.ROOT/'build/party6/enemy_stats'
ROM=OUT/'Dragon Quest IX - Party6 enemy stats.nds'

def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def main():
    installed=json.loads((m.ROOT/'build/installation.json').read_text())
    source=Path(installed['installed_path'])
    if sha(source)!=OLD:source=m.ROOT/'build/rollback/Dragon Quest IX - Water Mod v4.nds'
    assert sha(source)==OLD
    tests=json.loads((OUT/'arm_tests.json').read_text())
    assert tests['passed'] and tests['module_sha256']==sha(m.ROOT/'tools/party6_enemy_stats.py')
    free=shutil.disk_usage(OUT).free
    assert free-2*source.stat().st_size>=5*1024**3
    rom=ndspy.rom.NintendoDSRom(source.read_bytes());ovs=rom.loadArm9Overlays()
    before=[hashlib.sha256(f).hexdigest() for f in rom.files]
    ov=ovs[0]
    assert ov.ramAddress+len(ov.data)==0x2185c20 and ov.bssSize==0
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
        code_range=[hex(m.BASE),hex(m.CLONES)],base_copy_range=[hex(m.CLONES),hex(m.END)],
        hp_factor=1.5,stat_factor=1.2,fixed_enemy_spell_base_factor=1.2,
        final_damage_multiplier_removed=True,final_healing_multiplier_removed=True,
        region_gate='native last outdoor field 20002..20099; 20001 remains vanilla',
        mp_infinity_preserved=True,player_coefficients_unchanged=True,monster_tables_unchanged=True,
        rewards_ai_resistances_unchanged=True,source_modules={name:sha(m.ROOT/'tools'/name) for name in
            ('party6_enemy_stats.py','test_party6_enemy_stats.py','build_party6_enemy_stats.py')},patches=proof,
        free_bytes_at_projected_peak=free-2*source.stat().st_size)
    (OUT/'manifest.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
