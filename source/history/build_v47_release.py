# Historical Water’s Edition patch source. See README.md in this directory.
"""Build v47 release ROM on top of installed v46:
  1. Move Fournaise / Inferno (951, slot 68) learn vocation to Mage Lv 52 (removing Armagicien/Sommité rows
     from spelltable.bin and hooking arm9 learn_spells_on_levelup + enum_vocation_spells_upto_level in
     freed sec[7] code cave so Mage safely learns a 21st spell without overflowing SpellTable's 20-slot array!).
  2. Extend dual-stat magic scaling in sec[7] to 949 (Pluie de météorites / Meteor Shower) and
     950 (Ultratornade / Kaswooshle) with 100% PMag + 50% PSoin (while keeping 946..948 Zap line at
     max(PMag, PSoin) + 50% min(PMag, PSoin)).
  3. Update FR + EN sky-blue descriptions for 949 & 950 (PMag+PSoin / MMig+MMend).
"""
import json
import pathlib
import struct
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "vendor"))

import extract_skill_text as est
import ndspy.rom
import party6_skill_descriptions as psd
from build_mod import asm
from inspect_rom import tagged
from install_party6 import sha

BASE_ROM = pathlib.Path(r"inputs/previous.nds")
EXPECTED_V46_SHA256 = "50f2fce99d16167c9b50173077fb88d16c3daa520d820445d3bbe5e6c080cd1c"
OUT_DIR = ROOT / "build" / "party6" / "v47_release"
OUT_ROM = OUT_DIR / "Dragon Quest IX - v47 candidate.nds"
MANIFEST = OUT_DIR / "manifest.json"

# Verified permanent code-only slots (strictly < 0x023D1E00 runtime scratch/DISPCNT area!)
MAGE_LEARN_ADDR = 0x023D196C    # 84B in sec[7] (0x023D196C..0x023D19C0, freed v40 TEST_SKILL_USABLE)
MAGE_ENUM_ADDR = 0x023D1BF8     # 72B in sec[7] (0x023D1BF8..0x023D1C40, freed v40 TEST_SKILL_APPEND)
DUAL_SEARCH_ADDR = 0x023D1CC0   # 96B in sec[7] (0x023D1CC0..0x023D1D20, existing ZAP_SEARCH slot)
DUAL_TAIL_ADDR = 0x023D1D40     # 32B in sec[7] (0x023D1D40..0x023D1D60, verified zero gap before OV4_PREVIEW_SEEDS)
ZAP_TABLE_ADDR = 0x023D4F98     # 60B in sec[5] (existing 946..948 rows, untouched!)
EXTRA_DUAL_TABLE = 0x023D3438   # 72B in sec[5] (0x023D3438..0x023D3480, freed v40 SHOW_TBL)

EXTRA_DUAL_ROWS = [
    # (aid, lo, hi, base, peak) -- lo/hi stored *2 because effective stat = 2*PMag + PSoin (100% PMag + 50% PSoin)
    (949, 280, 999, 210, 780),  # Pluie de météorites / Meteor Shower
    (950, 260, 999, 185, 690),  # Ultratornade / Kaswooshle
]

DESC_UPDATES = {
    "949": (
        "Invoque une pluie de m<'e>t<'e>orites. <PLTT=7>PMag+PSoin 210-780<PLTT=15>",
        "Calls down a rain of meteors on all foes. <PLTT=7>MMig+MMend 210-780<PLTT=15>",
    ),
    "950": (
        "D<'e>cha<^i>ne une tornade titanesque sur tous. <PLTT=7>PMag+PSoin 185-690<PLTT=15>",
        "Unleashes a titanic cyclone on all foes. <PLTT=7>MMig+MMend 185-690<PLTT=15>",
    ),
}


def patch_spelltable_v47(cur_raw: bytes) -> bytes:
    """Remove temporary v46 Armagicien (9) and Sommité (12) slot-68 rows (Mage learns slot 68 via arm9 hook)."""
    t = tagged(cur_raw)
    old_cnt, old_end, tail_len, unk = struct.unpack_from("<4I", cur_raw, 0)
    term_off = old_end - 4
    assert struct.unpack_from("<I", cur_raw, term_off)[0] == 0xFFFFFFFF

    recs_out = bytearray()
    removed = 0
    recs = t["records"]
    for idx, r in enumerate(recs):
        end_off = recs[idx + 1]["offset"] if idx + 1 < len(recs) else term_off
        if r["tag"] == 103 and r["values"][1] == 68 and r["values"][0] in (9, 12):
            removed += 1
            continue
        recs_out.extend(cur_raw[r["offset"] : end_off])
    assert removed == 2, f"Expected to remove 2 slot-68 rows (voc 9 & 12), removed {removed}"

    new_cnt = old_cnt - removed
    new_end = 16 + len(recs_out) + 4
    out = struct.pack("<4I", new_cnt, new_end, tail_len, unk) + bytes(recs_out) + cur_raw[term_off:]
    chk = tagged(out)
    assert len(chk["records"]) == new_cnt
    assert not any(r["tag"] == 103 and r["values"][1] == 68 for r in chk["records"])
    return out


def patch_actexp_v47(cur_gp2: bytes) -> bytes:
    _, cur_entries = est.archive(cur_gp2)
    cur_map = dict(cur_entries)
    replacements = {}
    for lang in ("de", "en", "es", "fr", "it"):
        nm = f"actexp_{lang}.nat"
        tbl = est.nat(cur_map[nm])
        for aid_s, (d_fr, d_en) in DESC_UPDATES.items():
            tbl[aid_s] = d_fr if lang == "fr" else d_en
        packed = psd.pack_nat(tbl)
        assert est.nat(packed) == tbl
        replacements[nm] = packed
    return psd.repack_actexp_gp2(cur_gp2, replacements)


def build_v47_blobs() -> tuple[bytes, bytes, bytes, bytes, bytes]:
    mage_learn = asm(
        """
        cmp r5, #3
        bne done
        add r1, r6, r5, lsl #1
        add r1, r1, #0x100
        ldrh r1, [r1, #0x6c]
        cmp r1, #52
        blt done
        ldr r0, [sp]
        cmp r0, #52
        bge done
        mov r0, r6
        mov r1, #68
        bl 0x02083b70
        mov r1, #68
        strb r1, [fp, sb]
        add sb, sb, #1
      done:
        mov r0, sb
        b 0x0209ab2c
        """,
        MAGE_LEARN_ADDR,
    )
    assert len(mage_learn) <= 84, len(mage_learn)

    mage_enum = asm(
        """
        cmp r1, #3
        bne done
        cmp r2, #52
        blt done
        mov r5, #68
        strb r5, [r3, r4]
        add r4, r4, #1
      done:
        mov r0, r4
        b 0x0209ab88
        """,
        MAGE_ENUM_ADDR,
    )
    assert len(mage_enum) <= 72, len(mage_enum)

    extra_table = bytearray()
    for aid, lo, hi, base, peak in EXTRA_DUAL_ROWS:
        extra_table.extend(struct.pack("<H6B6H", aid, 0, 0, 0, 0, 0, 0, lo * 2, hi * 2, base, peak, 1, 1))
    assert len(extra_table) == 40

    dual_search = asm(
        f"""
        sub r1, r0, #0x3B0
        sub r1, r1, #2
        cmp r1, #4
        bhi 0x023D4904
        mov r8, r1
        cmp r1, #2
        ldrls r7, ={ZAP_TABLE_ADDR}
        ldrhi r7, ={EXTRA_DUAL_TABLE}
        subhi r1, r1, #3
        add r7, r7, r1, lsl #4
        add r7, r7, r1, lsl #2
        bl 0x0200F398
        mov r1, r4
        bl 0x0200FF2C
        cmp r0, #0
        ldrne r1, [r0, #0x138]
        cmpne r1, #0
        beq 0x023D4904
        ldr r2, [r1, #0x10]
        mov r0, r2, lsl #12
        b {DUAL_TAIL_ADDR}
        .ltorg
        """,
        DUAL_SEARCH_ADDR,
    )
    assert len(dual_search) <= 96, len(dual_search)

    dual_tail = asm(
        """
        mov r0, r0, lsr #22
        mov r1, r2, lsl #2
        mov r1, r1, lsr #22
        cmp r8, #2
        cmpls r0, r1
        addge r0, r1, r0, lsl #1
        addlt r0, r0, r1, lsl #1
        b 0x023D4880
        """,
        DUAL_TAIL_ADDR,
    )
    assert len(dual_tail) == 32, len(dual_tail)
    return mage_learn, mage_enum, bytes(extra_table), dual_search, dual_tail


def main() -> None:
    base_sha = sha(BASE_ROM)
    assert base_sha == EXPECTED_V46_SHA256, f"Expected installed v46 ({EXPECTED_V46_SHA256}), got {base_sha}"

    rom = ndspy.rom.NintendoDSRom.fromFile(str(BASE_ROM))
    rom.setFileByName("data/prm/spelltable.bin", patch_spelltable_v47(bytes(rom.getFileByName("data/prm/spelltable.bin"))))
    rom.setFileByName("data/prm/actexp.gp2", patch_actexp_v47(bytes(rom.getFileByName("data/prm/actexp.gp2"))))

    arm9 = rom.loadArm9()
    s0 = arm9.sections[0]
    s5 = next(s for s in arm9.sections if s.ramAddress == 0x023D3000)
    s7 = next(s for s in arm9.sections if s.ramAddress == 0x023D1000)
    s0_buf, s5_buf, s7_buf = bytearray(s0.data), bytearray(s5.data), bytearray(s7.data)

    mage_learn, mage_enum, extra_table, dual_search, dual_tail = build_v47_blobs()
    # Verify DUAL_TAIL_ADDR (0x023D1D40..0x023D1D60) is clean zero padding!
    t_off = DUAL_TAIL_ADDR - s7.ramAddress
    assert all(b == 0 for b in s7_buf[t_off : t_off + 32]), "sec[7] 0x023D1D40..0x023D1D60 not zero!"
    for addr, blob in (
        (MAGE_LEARN_ADDR, mage_learn),
        (MAGE_ENUM_ADDR, mage_enum),
        (DUAL_SEARCH_ADDR, dual_search),
        (DUAL_TAIL_ADDR, dual_tail),
    ):
        off = addr - s7.ramAddress
        s7_buf[off : off + len(blob)] = blob
    s5_off = EXTRA_DUAL_TABLE - s5.ramAddress
    s5_buf[s5_off : s5_off + len(extra_table)] = extra_table

    # Hook learn_spells_on_levelup (0x0209ab28) & enum_vocation_spells_upto_level (0x0209ab84)
    for addr, old_asm, new_asm in (
        (0x0209AB28, "mov r0, sb", f"b {MAGE_LEARN_ADDR}"),
        (0x0209AB84, "mov r0, r4", f"b {MAGE_ENUM_ADDR}"),
    ):
        o, n = asm(old_asm, addr), asm(new_asm, addr)
        off = addr - s0.ramAddress
        assert bytes(s0_buf[off : off + 4]) == o, f"arm9 mismatch at {hex(addr)}"
        s0_buf[off : off + 4] = n

    # Verify sec[5]:0x023D485C already branches straight to DUAL_SEARCH_ADDR (0x023D1CC0)
    e_off = 0x023D485C - s5.ramAddress
    assert bytes(s5_buf[e_off : e_off + 4]) == asm(f"b {DUAL_SEARCH_ADDR}", 0x023D485C)

    s0.data, s5.data, s7.data = bytes(s0_buf), bytes(s5_buf), bytes(s7_buf)
    rom.arm9 = arm9.save(compress=True)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rom.saveToFile(str(OUT_ROM))
    cand_sha = sha(OUT_ROM)

    manifest = dict(
        installed=False,
        base_sha256=base_sha,
        candidate_rom=str(OUT_ROM),
        candidate_sha256=cand_sha,
        inferno_vocation="Mage (voc 3) Lv 52 (slot 68, 21st spell via arm9 hooks)",
        dual_scaling_949_950="100% PMag + 50% PSoin (2*PMag + PSoin, den=2)",
        dual_scaling_946_948="max(PMag, PSoin) + 50% min(PMag, PSoin)",
        descriptions_updated=list(DESC_UPDATES.keys()),
    )
    MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))
