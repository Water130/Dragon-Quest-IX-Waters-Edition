# Historical Water’s Edition patch source. See README.md in this directory.
"""Build the bounded enemy-only patch on the verified installed six-member ROM."""
import hashlib
import json
import shutil
from pathlib import Path
import party6_enemy_balance as m
import party6_calculation_identity as identity
import ndspy.rom
import ndspy.code

SOURCE_SHA = 'b51c356bc8c9cfedb16aafacd2fd304e361302938e11d8cd8e8040a8c8bb7374'
OUT = m.ROOT / 'build/party6/enemy_balance'
ROM = OUT / 'Dragon Quest IX - Party6 enemy balance.nds'


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def main():
    installed = json.loads((m.ROOT / 'build/installation.json').read_text())
    source = Path(installed['installed_path'])
    assert sha(source) == SOURCE_SHA
    assert json.loads((OUT / 'arm_tests.json').read_text())['passed']
    assert json.loads((OUT / 'identity_tests.json').read_text())['passed']
    peak = source.stat().st_size * 2
    free = shutil.disk_usage(OUT).free
    assert free - peak >= 5 * 1024**3
    rom = ndspy.rom.NintendoDSRom(source.read_bytes())
    original_files = [hashlib.sha256(f).hexdigest() for f in rom.files]
    ovs = rom.loadArm9Overlays()
    ov = ovs[0]
    old_end = ov.ramAddress + len(ov.data) + ov.bssSize
    assert old_end == 0x21842a0 and m.END <= identity.BASE < identity.END <= ovs[17].ramAddress == 0x218b5a0
    ov.data.extend(bytes(identity.END - ov.ramAddress - len(ov.data)))
    ov.bssSize = 0
    for at, code in m.compiled() + identity.compiled():
        p = at - ov.ramAddress
        assert not any(ov.data[p:p + len(code)])
        ov.data[p:p + len(code)] = code
    proof = []
    for module, address, new, old in m.patches() + identity.patches():
        data = ovs[module].data
        offset = address - ovs[module].ramAddress
        assert bytes(data[offset:offset + len(old)]) == old, (module, hex(address))
        data[offset:offset + len(new)] = new
        proof.append(dict(overlay=module, address=hex(address), before=old.hex(), after=new.hex()))
    for ident in (0, 24):
        rom.files[ovs[ident].fileID] = ovs[ident].save(compress=False)
    rom.arm9OverlayTable = ndspy.code.saveOverlayTable(ovs)
    rom.saveToFile(ROM)
    verified = ndspy.rom.NintendoDSRom(ROM.read_bytes())
    loaded = verified.loadArm9Overlays()
    assert all(loaded[i].data == ovs[i].data for i in (0, 24))
    changed = [i for i, f in enumerate(verified.files) if hashlib.sha256(f).hexdigest() != original_files[i]]
    assert changed == sorted(ovs[i].fileID for i in (0, 24))
    assert verified.arm9 == rom.arm9 and sha(source) == SOURCE_SHA
    manifest = dict(installed=False, source=str(source), source_sha256=SOURCE_SHA,
        output=str(ROM), sha256=sha(ROM), bytes=ROM.stat().st_size,
        changed_overlays=[0, 24], changed_file_ids=changed, patches=proof,
        code_range=[hex(m.BASE), hex(identity.END)], native_partition_end=hex(ovs[17].ramAddress),
        gate='native last field in 20002..20099; Angel Falls region stays vanilla; no story-stage or party-count dependency',
        hp_factor=1.5, single_target_damage_factor=1.25, area_damage_factor=1,
        enemy_to_enemy_healing_factor=1.5, player_formulas_changed=False,
        extra_player_calculation_identity_corrected=True, identity_predicates=len(identity.SITES),
        rewards_changed=False, saves_changed=False, random_draws_added=0,
        source_modules={name:sha(m.ROOT / 'tools' / name) for name in
            ('party6_enemy_balance.py', 'party6_calculation_identity.py', 'build_party6_enemy_balance.py', 'test_party6_enemy_balance.py', 'test_party6_calculation_identity.py')},
        free_bytes_at_projected_peak=free-peak)
    (OUT / 'manifest.json').write_text(json.dumps(manifest, indent=2))
    print(json.dumps(manifest, indent=2))
