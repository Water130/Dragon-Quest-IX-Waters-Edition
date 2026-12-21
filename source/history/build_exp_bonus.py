# Historical Water’s Edition patch source. See README.md in this directory.
"""v12: individual combat EXP x1.5, keeping all v11 resident code intact."""
import shutil
from build_mod import ROOT
from install_party6 import TARGET,sha,write
import ndspy.rom
import party6_battle_bundle as bundle
OLD='05eb8fb6c7deb925d3a9bd5dee6cc4e9bf8eae846b252586b08b8736054531f8'
OUT=ROOT/'build/party6/exp_bonus'
ROM=OUT/'Dragon Quest IX - EXP bonus.nds'

def main():
    assert sha(TARGET)==OLD
    assert shutil.disk_usage(ROOT).free-3*TARGET.stat().st_size>5*1024**3
    OUT.mkdir(exist_ok=True)
    source=ndspy.rom.NintendoDSRom(TARGET.read_bytes())
    rom=ndspy.rom.NintendoDSRom(TARGET.read_bytes());rows=[];changed=set()
    for language,n in (('fr',2),('en',1)):
        for count in range(1,7):
            path=f'water/btl{count}_{language}.bin';fid=rom.filenames.idOf(path)
            before,_=bundle.package(n,count,exp_gauges=True)
            assert rom.files[fid]==before,('v11 exact reproduction failed',path)
            after,info=bundle.package(n,count,exp_gauges=True,exp_bonus=True)
            rom.files[fid]=after;changed.add(fid)
            rows.append(dict(path=path,before_bytes=len(before),**info))
    rom.saveToFile(ROM)
    check=ndspy.rom.NintendoDSRom(ROM.read_bytes())
    assert check.arm9==source.arm9 and check.arm7==source.arm7
    assert check.arm9OverlayTable==source.arm9OverlayTable and check.arm7OverlayTable==source.arm7OverlayTable
    assert {i for i,(a,b) in enumerate(zip(source.files,check.files)) if a!=b}==changed
    sources=('party6_battle_rewards.py','party6_battle_bundle.py','build_exp_bonus.py')
    write(OUT/'manifest.json',dict(sha256=sha(ROM),source_sha256=OLD,output=str(ROM),bundles=rows,
        formula='floor(native_individual_combat_exp * 3 / 2)',rounding='down',
        scope='All permanent party sizes 1..6, FR/EN, existing native eligibility filters',
        resident_arm9_unchanged=True,arm7_unchanged=True,overlay_files_unchanged=True,
        previous_palette_fix_unchanged=True,level_thresholds_unchanged=True,save_format_unchanged=True,
        source_modules={n:sha(ROOT/'tools'/n) for n in sources}))
    print('BUILT',sha(ROM),'max bundle growth',max(r['bytes']-r['before_bytes'] for r in rows),flush=True)
