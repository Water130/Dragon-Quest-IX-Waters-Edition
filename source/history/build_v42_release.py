# Historical Water’s Edition patch source. See README.md in this directory.
"""Build v42 candidate ROM on top of installed v41:
  Fix missing spell/skill incantations, camera cuts & 3D VFX on Zap line (946..948)
  and the 7 temporary enemy showcase abilities (234, 298, 300, 553, 554, 556, 565):
    1. Preserve little-endian NARC header BOM `4E415243 FEFF 0001` (`endiannessOfBeginning = '>'`)
       when repacking `data/skill/actspl.nsarc` and `data/skill/actskl.nsarc` (v40 had used
       default `NARC()`, which wrote swapped BOM `FFFE 0100`, causing DQ9 to reject both archives).
    2. Relocate ALL non-zero string-table offsets in `.bact` templates (`magic` AND `0`)
       when replacing `effect/*.chr` with a longer 19-byte monster/boss `.chr` path.
"""
import json
import pathlib
import struct
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "vendor"))

import ndspy.fnt
import ndspy.narc
import ndspy.rom
from build_v40_release import SHOWCASE_SKILLS, ZAP_SPELLS
from inspect_rom import ROM as ORIG_ROM
from install_party6 import sha

BASE_ROM = pathlib.Path(r"inputs/previous.nds")
EXPECTED_V41_SHA256 = "0105f13d9063ea141e4906d126cce3cc525cebd561ba6b1fa0547fd0c3ca195c"
OUT_DIR = ROOT / "build" / "party6" / "v42_release"
OUT_ROM = OUT_DIR / "Dragon Quest IX - v42 candidate.nds"
MANIFEST = OUT_DIR / "manifest.json"


def make_bact_with_effect_fixed(tpl_bytes: bytes, new_chr: str) -> bytes:
    """Replace string 0 (effect/*.chr) and shift ALL subsequent string-table offsets cleanly."""
    str_off = struct.unpack_from("<I", tpl_bytes, 4)[0]
    code = bytearray(tpl_bytes[:str_off])
    str_tbl = tpl_bytes[str_off:]
    first_nul = str_tbl.index(0)
    old_chr = str_tbl[:first_nul].decode("ascii")
    assert old_chr.startswith("effect/") and old_chr.endswith(".chr"), old_chr

    # Parse all subsequent string offsets in the template string table
    raw_strs = str_tbl.rstrip(b"\xff")
    sub_offs = []
    pos = first_nul + 1
    while pos < len(raw_strs):
        end = raw_strs.index(0, pos)
        sub_offs.append((pos, raw_strs[pos:end].decode("ascii")))
        pos = end + 1

    tail = str_tbl[first_nul + 1 :]
    new_chr_b = new_chr.encode("ascii") + b"\x00"
    delta = len(new_chr_b) - (first_nul + 1)

    if delta != 0:
        # Update every exact string-offset reference in the known template opcodes:
        #   - 'magic' (off 18): opcode 0x0003 args (7, 18) -> pattern 03 00 02 01 07 00 00 00 <u32 off>
        #   - '0'     (off 24): appears at 0xb4 in sp021.bact (only single u32==24 occurrence in code!)
        for old_off, s in sub_offs:
            hits = [i for i in range(8, str_off, 4) if struct.unpack_from("<I", code, i)[0] == old_off]
            assert len(hits) == 1, f"Expected unique code ref to string {s!r} (off={old_off}), got {hits}"
            struct.pack_into("<I", code, hits[0], old_off + delta)

    new_str = bytearray(new_chr_b + tail)
    while new_str and new_str[-1] == 0xFF:
        new_str.pop()
    while (len(code) + len(new_str)) % 16 != 0:
        new_str.append(0xFF)
    return bytes(code) + bytes(new_str)


def add_narc_files_fixed(orig_narc_bytes: bytes, new_files: dict[str, bytes]) -> bytes:
    """Insert or replace files in a NARC archive, preserving exact NDS header BOM `NARC FEFF 0001`."""
    assert orig_narc_bytes[:8] == b"NARC\xfe\xff\x00\x01", orig_narc_bytes[:8].hex()
    narc = ndspy.narc.NARC(orig_narc_bytes)
    assert narc.endiannessOfBeginning == ">", repr(narc.endiannessOfBeginning)
    existing = {fn: bytes(narc.files[narc.filenames.idOf(fn)]) for fn in narc.filenames.files}
    existing.update(new_files)
    names = sorted(existing.keys())
    narc.filenames = ndspy.fnt.Folder(files=names)
    narc.files = [existing[nm] for nm in names]
    res = narc.save()
    assert res[:8] == b"NARC\xfe\xff\x00\x01", f"Bad NARC header BOM: {res[:8].hex()}"
    chk = ndspy.narc.NARC(res)
    assert chk.endiannessOfBeginning == ">"
    for nm, blob in new_files.items():
        assert bytes(chk.files[chk.filenames.idOf(nm)]) == blob
    return res


def main() -> None:
    base_sha = sha(BASE_ROM)
    assert base_sha == EXPECTED_V41_SHA256, f"Expected installed v41 ({EXPECTED_V41_SHA256}), got {base_sha}"

    orig_rom = ndspy.rom.NintendoDSRom.fromFile(str(ORIG_ROM))
    orig_actspl = bytes(orig_rom.getFileByName("data/skill/actspl.nsarc"))
    orig_actskl = bytes(orig_rom.getFileByName("data/skill/actskl.nsarc"))
    assert orig_actspl[:8] == b"NARC\xfe\xff\x00\x01"
    assert orig_actskl[:8] == b"NARC\xfe\xff\x00\x01"

    spl_narc = ndspy.narc.NARC(orig_actspl)
    tpl_cache = {
        fn: bytes(spl_narc.files[spl_narc.filenames.idOf(fn)])
        for fn in ("sp013.bact", "sp021.bact")
    }

    new_spl = {}
    new_skl = {}
    for sp in ZAP_SPELLS:
        new_spl[f"sp{sp['aid']:03d}.bact"] = make_bact_with_effect_fixed(tpl_cache[sp["bact_tpl"]], sp["vfx_chr"])
    for aid, arc, tpl, vfx_chr, _, _ in SHOWCASE_SKILLS:
        blob = make_bact_with_effect_fixed(tpl_cache[tpl], vfx_chr)
        if arc == "actspl":
            new_spl[f"sp{aid:03d}.bact"] = blob
        else:
            new_skl[f"sp{aid:03d}.bact"] = blob

    rom = ndspy.rom.NintendoDSRom.fromFile(str(BASE_ROM))
    fixed_spl = add_narc_files_fixed(orig_actspl, new_spl)
    fixed_skl = add_narc_files_fixed(orig_actskl, new_skl)
    rom.setFileByName("data/skill/actspl.nsarc", fixed_spl)
    rom.setFileByName("data/skill/actskl.nsarc", fixed_skl)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rom.saveToFile(str(OUT_ROM))
    cand_sha = sha(OUT_ROM)

    manifest = dict(
        installed=False,
        base_sha256=base_sha,
        candidate_rom=str(OUT_ROM),
        candidate_sha256=cand_sha,
        actspl_header=fixed_spl[:8].hex(),
        actskl_header=fixed_skl[:8].hex(),
        actspl_added=sorted(new_spl.keys()),
        actskl_added=sorted(new_skl.keys()),
    )
    MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))
