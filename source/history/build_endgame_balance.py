# Historical Water’s Edition patch source. See README.md in this directory.
"""Build the isolated endgame candidate from the verified v16 installation."""
import hashlib
import json
from pathlib import Path
import shutil
import struct

from build_mod import ROOT
from endgame_native import V16
from report_endgame_balance import TARGETS, EARLY_MP_VOCATIONS
from inspect_rom import tagged
from extract_skill_text import archive
import party6_endgame_balance as patch
import ndspy.rom
import ndspy.code

OUT = ROOT / "build/party6/endgame_balance"
ROM = OUT / "Dragon Quest IX - Endgame candidate.nds"


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def natural_stats(rom):
    originals = {v: bytes(rom.getFileByName(f"data/prm/level{v}.bin")) for v in range(1, 13)}
    records = {v: [row for row in tagged(raw)["records"] if row["tag"] == 102]
               for v, raw in originals.items()}
    values = {v: [list(row["values"]) for row in rows] for v, rows in records.items()}
    for vocation, targets in TARGETS.items():
        for stat, target in targets.items():
            if vocation in (2, 9) and stat == 6:
                continue
            delta = target - records[vocation][-1]["values"][stat]
            assert delta >= 0
            for level in range(1, 100):
                if stat == 9 and vocation in EARLY_MP_VOCATIONS:
                    values[vocation][level - 1][stat] += delta * (level - 1) // 98
                else:
                    values[vocation][level - 1][stat] += delta * max(0, level - 20) // 79
    for vocation in (2, 9):
        for index in range(99):
            values[vocation][index][6] = values[10][index][6] * 9 // 10
    changed = []
    proof = []
    for vocation, rows in records.items():
        raw = bytearray(originals[vocation])
        for level, (row, target) in enumerate(zip(rows, values[vocation]), 1):
            offset = row["offset"] + 8
            assert len(target) == 11 and tuple(row["values"]) == struct.unpack_from("<11I", raw, offset)
            assert target[0] == row["values"][0] and target[10] == row["values"][10]
            if level == 1:
                assert target == row["values"]
            elif level <= 20:
                for stat, value in enumerate(target):
                    if not (stat == 9 and vocation in EARLY_MP_VOCATIONS):
                        assert value == row["values"][stat]
            for stat, value in enumerate(target):
                if value != row["values"][stat]:
                    assert stat in TARGETS[vocation]
                    struct.pack_into("<I", raw, offset + stat * 4, value)
            proof.append({"vocation": vocation, "level": level,
                          "before": row["values"], "after": target})
        decoded = [row["values"] for row in tagged(raw)["records"] if row["tag"] == 102]
        assert decoded == values[vocation]
        for index in range(1, 99):
            assert all(a <= b for a, b in zip(decoded[index - 1], decoded[index]))
        if raw != originals[vocation]:
            path = f"data/prm/level{vocation}.bin"
            rom.setFileByName(path, bytes(raw))
            changed.append(path)
    return changed, proof


def mp_tables(rom):
    changed = []
    rows = []
    for half in "ab":
        path = f"data/prm/actdt_{half}.gp2"
        old = bytes(rom.getFileByName(path))
        assert struct.unpack_from("<I", old, 16)[0] & (1 << 28), "Action members must be stored whole"
        members = archive(old)[1]
        output = bytearray(old)
        expected = {}
        for name, raw in members:
            result = bytearray(raw)
            if name.startswith(f"actdt_{half}_"):
                count = struct.unpack_from("<I", raw)[0] & 4095
                for index in range(count):
                    offset = 4 + index * 60
                    aid = struct.unpack_from("<I", raw, offset + 4)[0] & 4095
                    if aid in patch.MP_CHANGES:
                        before, after = patch.MP_CHANGES[aid]
                        assert raw[offset + 8] == before
                        result[offset + 8] = after
                        rows.append({"action": aid, "member": name, "old_mp": before, "player_mp": after})
            expected[name] = bytes(result)
            if result != raw:
                start = old.find(raw)
                assert start >= 0 and old.find(raw, start + 1) == -1
                output[start:start + len(raw)] = result
        assert dict(archive(output)[1]) == expected
        assert all(expected[name] == raw for name, raw in members if name.startswith("actdamage"))
        if output != old:
            rom.setFileByName(path, bytes(output))
            changed.append(path)
    assert len(rows) == len(patch.MP_CHANGES) * 5
    return changed, rows


def main():
    installed = json.loads((ROOT / "build/installation.json").read_text(encoding="utf-8"))
    source_path = Path(installed["installed_path"])
    assert sha(source_path) == V16
    assert shutil.disk_usage(ROOT).free - 2 * source_path.stat().st_size >= 5 * 1024**3
    OUT.mkdir(parents=True, exist_ok=True)
    for name in ("native_arithmetic.json", "native_mp.json"):
        evidence = json.loads((OUT / name).read_text())
        assert evidence["passed"]
        assert evidence["payload_sha256"] == hashlib.sha256(patch.payload()).hexdigest(), name
    source = ndspy.rom.NintendoDSRom(source_path.read_bytes())
    rom = ndspy.rom.NintendoDSRom(source_path.read_bytes())
    main_code = ndspy.code.MainCodeFile(rom.arm9, rom.arm9RamAddress)
    overlays = rom.loadArm9Overlays()
    root_section = main_code.sections[0]
    assert struct.unpack_from("<I", root_section.data, 0xC861C)[0] == patch.BASE + patch.SIZE
    assert all(patch.BASE + patch.SIZE <= section.ramAddress or
               patch.BASE >= section.ramAddress + len(section.data) + section.bssSize
               for section in main_code.sections)
    struct.pack_into("<I", root_section.data, 0xC861C, patch.BASE)
    main_code.sections.append(ndspy.code.MainCodeFile.Section(patch.payload(), patch.BASE, 0))
    modifications = []
    changed_overlays = set()
    for module, address, replacement, original in patch.patches():
        if module is None:
            section = next(s for s in main_code.sections
                           if s.ramAddress <= address < s.ramAddress + len(s.data))
            data, base = section.data, section.ramAddress
        else:
            data, base = overlays[module].data, overlays[module].ramAddress
            changed_overlays.add(module)
        offset = address - base
        assert bytes(data[offset:offset + len(original)]) == original, (module, hex(address))
        data[offset:offset + len(replacement)] = replacement
        modifications.append({"module": module, "address": hex(address),
                              "before": original.hex(), "after": replacement.hex()})
    for index in changed_overlays:
        rom.files[overlays[index].fileID] = overlays[index].save(compress=False)
    stat_paths, stat_evidence = natural_stats(rom)
    mp_paths, mp_evidence = mp_tables(rom)
    rom.arm9OverlayTable = ndspy.code.saveOverlayTable(overlays)
    rom.arm9 = main_code.save(compress=True)
    temporary = ROM.with_suffix(".nds.building")
    assert not temporary.exists()
    try:
        rom.saveToFile(temporary)
        checked = ndspy.rom.NintendoDSRom(temporary.read_bytes())
        assert checked.arm7 == source.arm7
        expected_files = {overlays[index].fileID for index in changed_overlays}
        expected_files.update(rom.filenames.idOf(path) for path in (*stat_paths, *mp_paths))
        changed_files = {index for index, (before, after) in enumerate(zip(source.files, checked.files))
                         if before != after}
        assert changed_files == expected_files
        assert len(source.files) == len(checked.files)
        sections = ndspy.code.MainCodeFile(checked.arm9, checked.arm9RamAddress).sections
        assert next(bytes(s.data) for s in sections if s.ramAddress == patch.BASE) == patch.payload()
        assert sha(source_path) == V16
        temporary.replace(ROM)
    finally:
        if temporary.exists():
            temporary.unlink()
    report = {"status": "experimental candidate; not installed",
              "source": str(source_path), "source_sha256": V16,
              "output": str(ROM), "sha256": sha(ROM), "bytes": ROM.stat().st_size,
              "resident_range": [hex(patch.BASE), hex(patch.BASE + patch.SIZE)],
              "additional_root_heap_reservation": patch.SIZE,
              "compiled_bytes": sum(len(data) for _, data in patch.compiled()),
              "changed_files": sorted(changed_files), "changed_overlays": sorted(changed_overlays),
              "stat_files": stat_paths, "mp_files": mp_paths, "patches": modifications,
              "level_1_preserved_all_stats": True,
              "level_1_to_20_preserved_non_mp_and_casters": True,
              "early_mp_ramp_vocations": list(EARLY_MP_VOCATIONS),
              "xp_and_skill_point_curves_preserved": True,
              "priest_paladin_might_is_90_percent_sage": True,
              "old_resident_combat_module_preserved": True,
              "progression_loading_tests": "pending", "emulator_tests": "pending",
              "fr_en_descriptions": "pending",
              "stat_targets": TARGETS, "mp_changes": mp_evidence}
    (OUT / "stats.json").write_text(json.dumps(stat_evidence, indent=2) + "\n", encoding="utf-8")
    (OUT / "manifest.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in report.items() if key not in ("patches", "mp_changes")},
                     indent=2))
