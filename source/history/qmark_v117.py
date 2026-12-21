# Historical Water’s Edition patch source. See README.md in this directory.
"""DQIX Water's Edition v117: Collision-Free Top-Right World Map Quest Badges & Inn Guest Sanitizer.

Reuses v116's verified 184-quest engine & .bmmp/World Map extractor, compiles
`qmark117.c`, moves `!1..!9` tiles to verified-free Sub OBJ VRAM `0x06603900`
(tiles `0x1C8..0x1EB`, zero collision with `obj_mm.NCGR`), uploads all badge
assets unconditionally, and places the crisp count pill on the TOP-RIGHT
(`x=9..15, y=0..8`) of every World Map `!` icon.
"""
import struct
import subprocess
import tempfile
from pathlib import Path

import qmark_v116 as q116

V117_BASE = q116.V116_BASE
V117_LIMIT = q116.V116_LIMIT
QMARK_BASE = q116.QMARK_BASE

# Verified 100% zero/unused in BOTH Minimap AND World Map modes (0x06603900..0x06603D80)
WM_DIGIT_TILE_BASE = 0x1C8
WM_PLUS_TILE_BASE = q116.WM_PLUS_TILE_BASE  # 0x1EC (0x06603D80)
WM_PAL_BANK = q116.WM_PAL_BANK              # 14

C_SRC = Path(__file__).resolve().parent / "qmark117.c"

# Bold 8x14 blue '!' at x=0..7, y=2..15 leaving a crisp 1px gutter at x=8 and
# generous space at TOP-RIGHT (x=9..15, y=0..8) for the rounded dark count pill!
_BASE_WM_EXCL_V117 = [
    "................",  # y=0  (badge top row)
    "................",  # y=1  (badge inner top)
    ".######.........",  # y=2  (badge digit row 0)
    "#4W3221#........",  # y=3  (badge digit row 1)
    "#432211#........",  # y=4  (badge digit row 2)
    "#322211#........",  # y=5  (badge digit row 3)
    ".#3211#.........",  # y=6  (badge digit row 4)
    ".#2211#.........",  # y=7  (badge inner bottom)
    ".#2111#.........",  # y=8  (badge bottom row)
    "..####..........",  # y=9
    "................",  # y=10
    ".######.........",  # y=11
    "#4W3211#........",  # y=12
    "#322111#........",  # y=13
    "#111111#........",  # y=14
    ".######.........",  # y=15
]


def build_worldmap_badge_tiles_v117():
    """Return (digit_tiles_1152B, plus_tile_128B, oam_cells_80B) with TOP-RIGHT badges."""
    lut = {".": 0, "#": 1, "W": 2, "1": 3, "2": 4, "3": 5, "4": 6}
    digit_tiles = bytearray()
    plus_tile = b""
    for sym in ("1", "2", "3", "4", "5", "6", "7", "8", "9", "+"):
        grid = [[lut[c] for c in row] for row in _BASE_WM_EXCL_V117]
        # Crisp 7x9 rounded dark pill (#1) at TOP-RIGHT: x=9..15, y=0..8
        for by in range(0, 9):
            for bx in range(9, 16):
                if (by in (0, 8)) and (bx in (9, 15)):
                    continue
                grid[by][bx] = 1
        # Pure-white (#2) 3x5 digit centered inside pill at x=11..13, y=2..6
        drows = q116._DIGITS_3X5[sym]
        for dy in range(5):
            for dx in range(3):
                if drows[dy][dx] == "W":
                    grid[2 + dy][11 + dx] = 2
        tile_bytes = q116._encode_16x16_4bpp(grid)
        if sym == "+":
            plus_tile = tile_bytes
        else:
            digit_tiles += tile_bytes

    assert len(digit_tiles) == 9 * 128 and len(plus_tile) == 128
    cells = bytearray()
    for i in range(9):
        tile = WM_DIGIT_TILE_BASE + i * 4
        cells += struct.pack("<4H", 0x0000, 0x4000, tile | (WM_PAL_BANK << 12), 0x8080)
    cells += struct.pack("<4H", 0x0000, 0x4000, WM_PLUS_TILE_BASE | (WM_PAL_BANK << 12), 0x8080)
    assert len(cells) == 80
    return bytes(digit_tiles), plus_tile, bytes(cells)


def compile_qmark117_code(base_addr=V117_BASE):
    assert q116.ZIG_EXE.exists() and C_SRC.exists()
    ld_script = f"""
SECTIONS {{
  . = 0x{base_addr:08X};
  .text : {{
    KEEP(*(.text.entry0))
    KEEP(*(.text.entry1))
    KEEP(*(.text.entry2))
    *(.text*)
  }}
  . = ALIGN(4);
  .rodata : {{ *(.rodata*) }}
  . = ALIGN(4);
  .data : {{
    KEEP(*(.data.hdr))
    *(.data*)
  }}
  . = ALIGN(4);
  .bss : {{ *(.bss*) *(COMMON) }}
  . = ALIGN(4);
  _v116_end = .;
  /DISCARD/ : {{ *(.ARM.exidx*) *(.ARM.extab*) *(.comment) *(.note*) }}
}}
"""
    with tempfile.TemporaryDirectory() as td:
        td_p = Path(td)
        ld_path = td_p / "link.ld"
        obj_path = td_p / "qmark117.o"
        elf_path = td_p / "qmark117.elf"
        ld_path.write_text(ld_script, encoding="ascii")

        r = subprocess.run(
            [
                str(q116.ZIG_EXE), "cc",
                "-target", "arm-freestanding-eabi",
                "-mcpu=arm946e_s", "-marm", "-Os",
                "-ffreestanding", "-fno-builtin", "-fno-stack-protector",
                "-fno-unwind-tables", "-fno-asynchronous-unwind-tables",
                "-ffunction-sections", "-fdata-sections",
                "-Wall", "-Wextra",
                "-c", str(C_SRC), "-o", str(obj_path),
            ],
            capture_output=True, text=True,
        )
        if r.returncode != 0:
            raise RuntimeError(f"zig cc failed:\n{r.stderr}\n{r.stdout}")

        r = subprocess.run(
            [
                str(q116.ZIG_EXE), "ld.lld",
                "-T", str(ld_path), "--gc-sections",
                "-o", str(elf_path), str(obj_path),
            ],
            capture_output=True, text=True,
        )
        if r.returncode != 0:
            raise RuntimeError(f"zig ld.lld failed:\n{r.stderr}\n{r.stdout}")

        elf = elf_path.read_bytes()
        syms = q116._parse_elf32_syms(elf)
        total_len = syms["_v116_end"] - base_addr
        assert total_len > 0
        out = bytearray(total_len)
        e_shoff = struct.unpack_from("<I", elf, 32)[0]
        e_shentsize, e_shnum = struct.unpack_from("<HH", elf, 46)
        for i in range(e_shnum):
            sh = struct.unpack_from("<10I", elf, e_shoff + i * e_shentsize)
            sh_type, sh_flags, sh_addr, sh_off, sh_size = sh[1], sh[2], sh[3], sh[4], sh[5]
            if sh_type == 1 and (sh_flags & 2) and sh_size > 0:
                rel = sh_addr - base_addr
                assert 0 <= rel and rel + sh_size <= total_len
                out[rel : rel + sh_size] = elf[sh_off : sh_off + sh_size]
        return bytes(out), syms


def build_v117_blob(rom, base_addr=V117_BASE):
    code_padded, syms = compile_qmark117_code(base_addr)
    data = q116.extract_v116_data(rom)
    digit_tiles, plus_tile, world_cells = build_worldmap_badge_tiles_v117()

    buf = bytearray(code_padded)
    while len(buf) & 3:
        buf.append(0)

    def append_aligned(b):
        while len(buf) & 3:
            buf.append(0)
        va = base_addr + len(buf)
        buf.extend(b)
        while len(buf) & 3:
            buf.append(0)
        return va

    digit_tiles_va = append_aligned(digit_tiles)
    plus_tile_va = append_aligned(plus_tile)
    world_cells_va = append_aligned(world_cells)

    chain_va_cache = {}

    def intern_cond_chain(chain):
        if not chain:
            return 0
        if chain in chain_va_cache:
            return chain_va_cache[chain]
        if chain[0][0] in (50, 82) and len(chain) >= 2:
            tail_va = intern_cond_chain(chain[2:])
            va1 = append_aligned(struct.pack("<6HI", *chain[1], tail_va))
            va0 = append_aligned(struct.pack("<6HI", *chain[0], va1))
            chain_va_cache[chain] = va0
            return va0
        tail_va = intern_cond_chain(chain[1:])
        va0 = append_aligned(struct.pack("<6HI", *chain[0], tail_va))
        chain_va_cache[chain] = va0
        return va0

    q_records = bytearray()
    for q in data["quests"]:
        och = q["offer_chains"]
        if len(och) == 0:
            offer_cnt, offer_ptr = 0, 0
        elif len(och) == 1:
            offer_cnt, offer_ptr = 1, intern_cond_chain(och[0])
        else:
            offer_cnt = len(och)
            ptrs = [intern_cond_chain(c) if c else 1 for c in och]
            offer_ptr = append_aligned(struct.pack(f"<{len(ptrs)}I", *ptrs))

        tch = q["turnin_chains"]
        if len(tch) == 0:
            turnin_cnt, turnin_ptr = 0, 0
        else:
            turnin_cnt = len(tch)
            tptrs = [intern_cond_chain(c) if c else 1 for c in tch]
            turnin_ptr = append_aligned(struct.pack(f"<{len(tptrs)}I", *tptrs))

        q_records += struct.pack(
            "<6H4B2I",
            q["qid"], q["map_id"], q["npc_id"],
            q["min_prog"], q["max_prog"], q["prereq"],
            q["flags"], offer_cnt, turnin_cnt, q["story_slot"],
            offer_ptr, turnin_ptr,
        )
    quests_va = append_aligned(q_records)
    tov_bytes = b"".join(struct.pack("<4H", qi, tm, tn, 0) for qi, tm, tn in data["turnin_overrides"])
    tov_va = append_aligned(tov_bytes) if tov_bytes else 0
    ctr_va = append_aligned(b"".join(struct.pack("<2H", cm, rm) for cm, rm in data["child_to_root"]))

    pin_q_pool = bytearray()
    map_dir_entries = []
    for mid, plist in sorted(data["map_pins"].items()):
        pbytes = bytearray()
        for p in plist:
            qoff = len(pin_q_pool)
            pin_q_pool.extend(p["q_indices"])
            pbytes += struct.pack(
                "<3i2BH",
                int(round(p["x"] * 4096.0)),
                int(round(p["y"] * 4096.0)),
                int(round(p["z"] * 4096.0)),
                p["flags"], len(p["q_indices"]), qoff,
            )
        pins_va = append_aligned(pbytes)
        map_dir_entries.append((mid, len(plist), pins_va))
    pin_q_idx_va = append_aligned(pin_q_pool)
    map_dir_va = append_aligned(b"".join(struct.pack("<2HI", m, c, vp) for m, c, vp in map_dir_entries))

    wm_q_pool = bytearray()
    wm_bytes = bytearray()
    for w in data["world_locs"]:
        qoff = len(wm_q_pool)
        wm_q_pool.extend(w["q_indices"])
        wm_bytes += struct.pack(
            "<2hH2B2H",
            w["scr_x"], w["scr_y"], w["visit_map_id"],
            len(w["q_indices"]), 0, qoff, 0,
        )
    world_q_idx_va = append_aligned(wm_q_pool)
    world_loc_va = append_aligned(wm_bytes)

    hdr_off = syms["g_hdr_placeholder"] - base_addr
    assert struct.unpack_from("<I", buf, hdr_off)[0] == 0x36314D51
    hdr_packed = struct.pack(
        "<16I",
        0x36314D51,
        len(data["quests"]), quests_va,
        len(data["turnin_overrides"]), tov_va,
        len(data["child_to_root"]), ctr_va,
        len(map_dir_entries), map_dir_va,
        pin_q_idx_va,
        len(data["world_locs"]), world_loc_va,
        world_q_idx_va,
        digit_tiles_va, plus_tile_va, world_cells_va,
    )
    buf[hdr_off : hdr_off + len(hdr_packed)] = hdr_packed

    end_va = base_addr + len(buf)
    assert end_va <= V117_LIMIT, f"v117 blob overflow: 0x{end_va:08X} > 0x{V117_LIMIT:08X}"
    stats = {
        "base": base_addr,
        "end": end_va,
        "total_bytes": len(buf),
        "headroom_bytes": V117_LIMIT - end_va,
        "code_bss_bytes": len(code_padded),
        "wm_digit_tile_base": WM_DIGIT_TILE_BASE,
    }
    return bytes(buf), syms, data, stats
