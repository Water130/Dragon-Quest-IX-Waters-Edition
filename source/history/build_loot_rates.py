# Historical Water’s Edition patch source. See README.md in this directory.
"""Build a small, reversible v57 change on the exact installed v56 image."""
import hashlib
import json
import shutil
from v57_stage import STAGE as WORK
from pathlib import Path
from build_mod import ROOT
import ndspy.rom
import ndspy.code
from party6_loot_rates import V56, apply

SOURCE = Path('inputs/previous.nds')
OUT = WORK/'build'
STAGE = OUT
CANDIDATE = STAGE / 'Dragon Quest IX - v57 candidate.nds'


def main():
    raw = SOURCE.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == V56
    assert shutil.disk_usage(ROOT).free - len(raw)*2 >= 5*1024**3
    rom = ndspy.rom.NintendoDSRom(raw)
    before_arm9, before_table = rom.arm9, rom.arm9OverlayTable
    before_files = [hashlib.sha256(b).hexdigest() for b in rom.files]
    ovs = rom.loadArm9Overlays()
    patch_report = apply(ovs)
    changed = {ovs[oid].fileID for oid in (23, 24)}
    for oid in (23, 24):
        ov = ovs[oid]
        rom.files[ov.fileID] = ov.save(compress=False)
    rom.arm9OverlayTable = ndspy.code.saveOverlayTable(ovs)
    assert rom.arm9 == before_arm9
    assert all(hashlib.sha256(b).hexdigest()==before_files[i] for i,b in enumerate(rom.files) if i not in changed)
    OUT.mkdir(parents=True, exist_ok=True)
    rom.saveToFile(str(CANDIDATE))
    check = ndspy.rom.NintendoDSRom.fromFile(str(CANDIDATE))
    assert check.arm9 == before_arm9
    check_ovs = check.loadArm9Overlays()
    for oid in ovs:
        assert bytes(check_ovs[oid].data) == bytes(ovs[oid].data)
        assert check_ovs[oid].ramAddress == ovs[oid].ramAddress
        assert check_ovs[oid].bssSize == ovs[oid].bssSize
    manifest = dict(version=57, installed=False, base_sha256=V56,
        candidate_rom=str(CANDIDATE), candidate_sha256=hashlib.sha256(CANDIDATE.read_bytes()).hexdigest(),
        bytes=CANDIDATE.stat().st_size, patches=patch_report,
        arm9_unchanged=True, other_files_unchanged=True, save_format_unchanged=True,
        additional_ram_bytes=0, changed_file_ids=sorted(changed),
        source_hashes={p:hashlib.sha256((ROOT/'tools'/p).read_bytes()).hexdigest()
                       for p in ('party6_loot_rates.py','build_loot_rates.py')})
    (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    print(json.dumps(manifest,indent=2))
