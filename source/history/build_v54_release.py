# Historical Water’s Edition patch source. See README.md in this directory.
"""Build v54 candidate ROM on top of installed v53:
  Fix crash when opening any shop (Acheter / Vendre) in Ablithia & across the game.

  Root cause:
    In v41, updating walk_hud.+0xA00 (0x02181740) grew it by 20 bytes (0x02181740..0x021817EC)
    and zero-padded its full 0x200 window (0x02181740..0x02181940), which:
      1) Overwrote the 6-party shop widget children table (0x021817D8..0x02181884, 0xAC B)
         referenced by shop group_table (0x021810A4..0x02181114);
      2) Zeroed 5 shop_ui helper functions at 0x02181884..0x0218193C (4 signed-byte load
         adapters called from 7 sites in ov3 + the equipment-preview adapter at 0x02181924
         called from 0x02175418). Calling 0x02181924 slid through zeroes into an unrelated
         ov3 function at 0x02181940, smashing the stack and jumping into an ITCM mirror.

  Fix (100% inside overlay_003's existing mod-owned tail, zero ArenaHi impact):
    1) Relocate the 0xAC-byte shop children table to 0x02183E80..0x02183F2C (verified zero
       padding inside ov3's audited free gap 0x02183D2C..0x02184030, right after shop setup)
       and update all 6 children pointers in group_table (0x021810B0..0x02181100).
    2) Restore the 5 exact shop_ui code stubs at their original addresses 0x02181884..0x0218193C
       (0x98 bytes clear of walk_hud.+0xA00 end at 0x021817EC) so all 8 existing bl/bleq call
       sites in ov3 work untouched.
"""
import json
import pathlib
import struct
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.append(str(ROOT / "vendor"))

import ndspy.code
import ndspy.rom
import party6_npc_menus
from build_mod import asm
from install_party6 import sha
from party6_object_probe import canonical

BASE_ROM = pathlib.Path(r"inputs/previous.nds")
EXPECTED_V53_SHA256 = "f2137d090270948934d9ca30d90470c62a7c1014321edaf00809e485c18b4d56"
OUT_DIR = ROOT / "build" / "party6" / "v54_release"
OUT_ROM = OUT_DIR / "Dragon Quest IX - v54 candidate.nds"
MANIFEST = OUT_DIR / "manifest.json"

OLD_CHILDREN_BASE = 0x021817D8
NEW_CHILDREN_BASE = 0x02183E80
DELTA = NEW_CHILDREN_BASE - OLD_CHILDREN_BASE

# Exact group children arrays from party6_shop_ui.extend()
GROUPS_CHILDREN = (
    list(range(28, 59)) + list(range(325, 337)),
    [98, *range(92, 98)],
    [127, *range(120, 127)],
    list(range(233, 260)),
    [],
    [],
)

# Exact 5 wiped stubs and their original addresses (verified against all 8 ov3 bl/bleq targets)
WIPED_STUBS = (
    (0x02181884, f"push {{ip}}; mrs ip,cpsr; ldrsb r0, [r1, #0x43]; {canonical('r0')} msr cpsr_f,ip; pop {{ip}}; bx lr"),
    (0x021818AC, f"push {{ip}}; mrs ip,cpsr; ldrsb r2, [r1, #0x43]; {canonical('r2')} msr cpsr_f,ip; pop {{ip}}; bx lr"),
    (0x021818D4, f"push {{ip}}; mrs ip,cpsr; ldrsb r2, [r1, #0x44]; {canonical('r2')} msr cpsr_f,ip; pop {{ip}}; bx lr"),
    (0x021818FC, f"push {{ip}}; mrs ip,cpsr; ldrsb r3, [r3, #0x43]; {canonical('r3')} msr cpsr_f,ip; pop {{ip}}; bx lr"),
    (0x02181924, "cmp r1,#233; cmpne r1,#234; bne 0x20dd8c4; push {r4,r5,r6,lr}; mov r6,r0; b 0x20dd8ec"),
)

# Exact 6 pointer slots in group_table (0x021810A4 + i*16 + 12)
GROUP_PTR_SLOTS = (
    (0x021810B0, 0x021817D8),
    (0x021810C0, 0x0218182E),
    (0x021810D0, 0x0218183C),
    (0x021810E0, 0x0218184C),
    (0x021810F0, 0x02181882),
    (0x02181100, 0x02181882),
)


def main() -> None:
    base_sha = sha(BASE_ROM)
    assert base_sha == EXPECTED_V53_SHA256, f"Expected installed v53 ({EXPECTED_V53_SHA256}), got {base_sha}"

    rom = ndspy.rom.NintendoDSRom.fromFile(str(BASE_ROM))
    overlays = rom.loadArm9Overlays()
    ov3 = overlays[3]
    buf = bytearray(ov3.data)
    base = ov3.ramAddress

    # 1. Build and write relocated shop children table at 0x02183E80..0x02183F2C
    children_blob = b"".join(struct.pack("<" + "H" * len(ids), *ids) for ids in GROUPS_CHILDREN)
    children_blob += bytes((-len(children_blob)) % 4)
    assert len(children_blob) == 0xAC, hex(len(children_blob))

    dst_off = NEW_CHILDREN_BASE - base
    assert all(b == 0 for b in buf[dst_off : dst_off + len(children_blob)]), "Target 0x02183E80 not zero!"
    buf[dst_off : dst_off + len(children_blob)] = children_blob

    # 2. Relocate all 6 children pointers in group_table
    for slot_addr, expected_old in GROUP_PTR_SLOTS:
        off = slot_addr - base
        cur = struct.unpack_from("<I", buf, off)[0]
        assert cur == expected_old, f"Unexpected group_table ptr at {slot_addr:#x}: {cur:#x} != {expected_old:#x}"
        struct.pack_into("<I", buf, off, expected_old + DELTA)

    # 3. Restore all 5 wiped stubs at 0x02181884..0x0218193C (verified zero in v53)
    restored = {}
    for stub_addr, src in WIPED_STUBS:
        blob = asm(src + "; .ltorg", stub_addr)
        off = stub_addr - base
        assert all(b == 0 for b in buf[off : off + len(blob)]), f"Stub slot {stub_addr:#x} not zero!"
        buf[off : off + len(blob)] = blob
        restored[hex(stub_addr)] = len(blob)
    assert 0x02181924 + restored["0x2181924"] <= 0x02181940, "Preview stub overlaps 0x02181940!"

    # 4. Verify ZERO remaining zeroed branch targets in ov3!
    from capstone import Cs, CS_ARCH_ARM, CS_MODE_ARM
    van_ov3 = (ROOT / "analysis" / "overlay_003.bin").read_bytes()
    cs = Cs(CS_ARCH_ARM, CS_MODE_ARM)
    for off in range(0, min(len(van_ov3), len(buf)), 4):
        if struct.unpack_from("<I", van_ov3, off)[0] != struct.unpack_from("<I", buf, off)[0]:
            addr = base + off
            ins = list(cs.disasm(bytes(buf[off : off + 4]), addr))
            if ins and ins[0].mnemonic in ("b", "bl", "beq", "bne", "bleq", "blne", "bls", "bhs", "blt", "bge"):
                ts = ins[0].op_str.lstrip("#")
                if ts.startswith("0x"):
                    tgt = int(ts, 16)
                    if base <= tgt < base + len(buf):
                        assert struct.unpack_from("<I", buf, tgt - base)[0] != 0, f"Zeroed target at {addr:#x} -> {tgt:#x}"

    # Verify walk_hud.+0xA00 (0x02181740..0x021817EC) was untouched!
    assert any(b != 0 for b in buf[0x02181740 - base : 0x021817EC - base])

    ov3.data = bytes(buf)
    rom.files[ov3.fileID] = ov3.save(compress=False)
    rom.arm9OverlayTable = ndspy.code.saveOverlayTable(overlays)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rom.saveToFile(str(OUT_ROM))
    cand_sha = sha(OUT_ROM)

    manifest = dict(
        installed=False,
        base_sha256=base_sha,
        candidate_rom=str(OUT_ROM),
        candidate_sha256=cand_sha,
        relocated_children=dict(
            old=hex(OLD_CHILDREN_BASE),
            new=hex(NEW_CHILDREN_BASE),
            size=len(children_blob),
            updated_ptrs=[hex(a) for a, _ in GROUP_PTR_SLOTS],
        ),
        restored_stubs=restored,
    )
    MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))
