# Historical Water’s Edition patch source. See README.md in this directory.
"""Build v36 candidate ROM: Fix 4+ enemy battle crash (MP_WRAPPERS vs enemy CLONES overlap).

Root cause:
  `build_v20_release.py` placed `party6_endgame_balance.py`'s 13 MP-cost wrappers
  at `sec[6] 0x023D2CE0..0x023D2FB8`, thinking that zero-initialized tail was free.
  In reality, `0x023D2CE0..0x023D2FA0` is `party6_combat_resident.py`'s live
  8-enemy `stats.CLONES` buffer (`8 x 0x58 = 0x2C0` bytes)!
  Every battle with 4+ enemies wrote enemy #3's stats over `0x023D2E30`
  (the `ov0:0x02153854` battle MP-deduction wrapper), causing an instant ARM9
  Undefined Instruction crash the moment any character used an MP-costing action.

Fix (zero ArenaHi impact, zero battle bundle rebuild):
  1. Restore `sec[6] 0x023D2CE0..0x023D2FE0` back to clean all-zero `stats.CLONES`.
  2. Emit shared 72-byte `MP_DISPATCH` at `sec[5] 0x023D4F50..0x023D4F98`
     (inside `party6_endgame_balance.py`'s own verified free tail before GUARD).
  3. Emit all 13 compact 24-byte `MP_WRAPPERS` into `sec[5]` verified static
     code-only padding (between `party6_exp_v20.py` functions, zero runtime data):
       - Wrappers 0..8:  `0x023D3124..0x023D31FC` (216 B, between INIT and ROW)
       - Wrappers 9..12: `0x023D33D8..0x023D3438` (96 B, between BLIT_BARS and TICK)
  4. Repatch all 13 `MP_SITES` branches across `arm9`, `overlay0`, `overlay17`,
     and `overlay24` to jump to the relocated `wrapper_addr(index)`.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "vendor"))

import ndspy.code
import ndspy.rom
import party6_endgame_balance as eb
from build_mod import asm
from install_party6 import sha

BASE_ROM = pathlib.Path(r"inputs/previous.nds")
EXPECTED_V35_SHA256 = "8dbe7ab4309cda56a60beb9e97a5d7f161ee027989ad8ac9a1add24e543d8c87"
OUT_DIR = ROOT / "build" / "party6" / "v36_release"
OUT_ROM = OUT_DIR / "Dragon Quest IX - v36 candidate.nds"
MANIFEST = OUT_DIR / "manifest.json"


def apply_overlay_patches(rom, overlays, ov_id, edits):
    ov = overlays[ov_id]
    data = bytearray(ov.data)
    for addr, new_b, old_b, label in edits:
        off = addr - ov.ramAddress
        cur = bytes(data[off : off + len(old_b)])
        assert cur == old_b, f"ov{ov_id} mismatch at {hex(addr)} ({label}): got {cur.hex()}, expected {old_b.hex()}"
        data[off : off + len(new_b)] = new_b
    ov.data = bytes(data)
    rom.files[ov.fileID] = ov.save(compress=True)


def main():
    base_sha = sha(BASE_ROM)
    assert base_sha == EXPECTED_V35_SHA256, f"Base ROM SHA mismatch: {base_sha} != {EXPECTED_V35_SHA256}"

    rom = ndspy.rom.NintendoDSRom.fromFile(str(BASE_ROM))
    arm9 = rom.loadArm9()

    # 1. Restore sec[6] (0x023D2000..0x023D3000) enemy CLONES buffer 0x023D2CE0..0x023D2FE0 to clean zeroes
    sec6 = next(s for s in arm9.sections if s.ramAddress == 0x023D2000)
    sec6_buf = bytearray(sec6.data)
    clones_off = eb.OLD_MP_WRAPPERS_V20 - sec6.ramAddress  # 0xCE0
    clones_end = 0xFE0  # before GUARD at 0xFEF
    assert sec6_buf[0xFEF:0x1000] == b"P6-CALC-RESIDENT!", sec6_buf[0xFEF:0x1000]
    sec6_buf[clones_off:clones_end] = bytes(clones_end - clones_off)
    sec6.data = bytes(sec6_buf)

    # 2. Place MP_DISPATCH + all 13 compact 24-byte MP_WRAPPERS into sec[5] verified zero padding
    sec5 = next(s for s in arm9.sections if s.ramAddress == 0x023D3000)
    sec5_buf = bytearray(sec5.data)
    compiled_parts = dict(eb.compiled())

    dispatch_blob = compiled_parts[eb.MP_DISPATCH]
    d_off = eb.MP_DISPATCH - sec5.ramAddress
    assert not any(sec5_buf[d_off : d_off + len(dispatch_blob)]), "sec[5] MP_DISPATCH target not zero!"
    sec5_buf[d_off : d_off + len(dispatch_blob)] = dispatch_blob

    wrapper_records = []
    for addr, blob in eb.wrapper_blobs():
        off = addr - sec5.ramAddress
        assert not any(sec5_buf[off : off + len(blob)]), f"sec[5] wrapper target {hex(addr)} not zero!"
        sec5_buf[off : off + len(blob)] = blob
        wrapper_records.append(dict(addr=hex(addr), size=len(blob)))

    assert sec5_buf[0x1FF0:0x2000] == eb.GUARD, sec5_buf[0x1FF0:0x2000]
    sec5.data = bytes(sec5_buf)

    # 3. Repatch all 13 MP_SITES branches across arm9, ov0, ov17, ov24
    sec0 = arm9.sections[0]
    sec0_buf = bytearray(sec0.data)
    ov_edits = {0: [], 17: [], 24: []}
    repatched = []

    for index, (mod, at, dest, record, owner, obj_src) in enumerate(eb.MP_SITES):
        old_target = eb.OLD_MP_WRAPPERS_V20 + index * eb.OLD_MP_WRAPPER_STRIDE_V20
        new_target = eb.wrapper_addr(index)
        old_b = asm(f"b 0x{old_target:08X}", at)
        new_b = asm(f"b 0x{new_target:08X}", at)
        label = f"MP_SITE[{index}] {hex(old_target)} -> {hex(new_target)}"
        if mod is None:
            off = at - sec0.ramAddress
            cur = bytes(sec0_buf[off : off + 4])
            assert cur == old_b, f"arm9 mismatch at {hex(at)} ({label}): got {cur.hex()}, expected {old_b.hex()}"
            sec0_buf[off : off + 4] = new_b
        else:
            ov_edits[mod].append((at, new_b, old_b, label))
        repatched.append(dict(index=index, module="arm9" if mod is None else f"ov{mod}", addr=hex(at), old_target=hex(old_target), new_target=hex(new_target)))

    sec0.data = bytes(sec0_buf)
    rom.arm9 = arm9.save(compress=True)

    overlays = rom.loadArm9Overlays()
    for ov_id, edits in ov_edits.items():
        if edits:
            apply_overlay_patches(rom, overlays, ov_id, edits)
    rom.arm9OverlayTable = ndspy.code.saveOverlayTable(overlays)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rom.saveToFile(str(OUT_ROM))
    cand_sha = sha(OUT_ROM)

    manifest = dict(
        installed=False,
        base_sha256=base_sha,
        candidate_rom=str(OUT_ROM),
        candidate_sha256=cand_sha,
        sec6_clones_restored="0x023D2CE0..0x023D2FE0",
        mp_dispatch=dict(addr=hex(eb.MP_DISPATCH), size=len(dispatch_blob)),
        mp_wrappers=wrapper_records,
        repatched_sites=repatched,
    )
    MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))
