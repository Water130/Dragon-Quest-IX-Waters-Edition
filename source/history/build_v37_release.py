# Historical Water’s Edition patch source. See README.md in this directory.
"""Early Minstrel growth adjustment."""
import struct
from inspect_rom import tagged

def patch_minstrel_mp(rom):
    """Update data/prm/level6.bin stat 9 (MP) from v1 baseline with smooth Lv 2..99 ramp to 275."""
    v1 = ndspy.rom.NintendoDSRom.fromFile(str(V1_ROM))
    v1_raw = bytes(v1.getFileByName("data/prm/level6.bin"))
    cur_raw = bytearray(rom.getFileByName("data/prm/level6.bin"))

    v1_rows = [r for r in tagged(v1_raw)["records"] if r["tag"] == 102]
    cur_rows = [r for r in tagged(cur_raw)["records"] if r["tag"] == 102]
    assert len(v1_rows) == 99 and len(cur_rows) == 99

    base_lv99_mp = v1_rows[-1]["values"][9]
    delta = MINSTREL_MP_TARGET - base_lv99_mp
    assert delta > 0

    samples = {}
    prev_mp = 0
    for level, (v1_r, cur_r) in enumerate(zip(v1_rows, cur_rows), 1):
        new_mp = v1_r["values"][9] + delta * (level - 1) // 98
        assert new_mp >= prev_mp, (level, new_mp, prev_mp)
        prev_mp = new_mp
        offset = cur_r["offset"] + 8 + 9 * 4
        assert struct.unpack_from("<I", cur_raw, offset)[0] == cur_r["values"][9]
        struct.pack_into("<I", cur_raw, offset, new_mp)
        if level in (1, 5, 7, 10, 15, 20, 30, 50, 75, 99):
            samples[f"lv{level}"] = dict(before=cur_r["values"][9], after=new_mp)

    # Verify non-MP stats (Charm, Might, etc.) untouched
    decoded = [r["values"] for r in tagged(bytes(cur_raw))["records"] if r["tag"] == 102]
    for cur_r, dec_v in zip(cur_rows, decoded):
        for s_idx in range(11):
            if s_idx != 9:
                assert dec_v[s_idx] == cur_r["values"][s_idx]
    assert decoded[-1][9] == MINSTREL_MP_TARGET
    rom.setFileByName("data/prm/level6.bin", bytes(cur_raw))
    return samples
