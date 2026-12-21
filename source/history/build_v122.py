# Historical Water’s Edition patch source. See README.md in this directory.
"""Reproducible Water Mod v122 build (upgrades v121 -> v122, ov04 + auction.stb only!):
Fixes VRAM tilemap corruption on equipment purchase ("Combien ?" / "How many?" opening
after hovering consumables) by eliminating ALL VRAM sharing between Win 23 (Equip) and
Win 28 (Consumable). Restores vanilla Win 22 (Gold box 11x2 @ 2208..2912), moves the
bilingual header into dedicated native Win 24 (19x2 @ 26592..27808), trims 1 empty bottom
row from Win 27 (11x4) and 2 empty right tiles from Win 28 (14x11 6p / 15x9 4p), yielding
100% pairwise-disjoint BG VRAM (< 32,768 B) across ALL windows in BOTH 6-party & 4-party modes!
"""
import gc
import json
import os
import struct
import subprocess
from pathlib import Path

from build_loot_rates import ROOT, SOURCE
from build_v57_release import asm, ndspy, patch
from install_party6 import read, sha, write
from v57_stage import STAGE, stats, worker
import vpc_catalogue121 as cat

V121_SHA = "3ebe9bfd079143f4560af5bafac057069ff4e386405ec51cf1a0dc24c4807adf"
OUT = STAGE / "v122"
CANDIDATE = OUT / "Dragon Quest IX - Water Mod v122.nds"
MANIFEST = OUT / "manifest.json"
ZIG = ROOT.parent / "tools/zig-x86_64-windows-0.15.2/zig.exe"

OV4_CODE_BASE = 0x02174C00
OV4_LIMIT = 0x021842A0

# Exact verified 32-bit literal patches inside data/menu/auction.stb (token_off, old_in_v121, new_in_v122)
AUCTION_STB_PATCHES = [
    # Restore Win 22 (Gold box) to 100% vanilla 11x2 @ 2208..2912!
    (0x07164, 30, 11),
    (0x071F4, 227, 75),
    (0x07260, 225, 73),
    (0x07320, 23040, 2208),
    (0x0732C, 1, 20),
    (0x07344, 30, 11),
    # Trim 1 empty bottom tile row from Win 27 (Number Held): 11x5 -> 11x4 (saves 352 B!)
    (0x0A764, 5, 4),
    (0x0AA10, 5, 4),
    (0x0A974, 4, 3),
    (0x0A8E4, 16, 15),
    (0x0A7DC, 22, 18),
    (0x0A878, 24, 20),
    # Give Win 28 its own 100% disjoint VRAM in 4-party mode (22272..26592, 15x9 tiles)!
    (0x0B030, 15392, 22272),
    (0x0AB5C, 18, 15),
    (0x0B03C, 7, 8),
    (0x0AD78, 125, 111),
    (0x0AE5C, 127, 113),
    (0x0AF28, 75, 64),
]

# Exact verified updates to v60's 6-party auction.stb override table inside ov04
# Gives Win 28 its own 100% disjoint VRAM in 6-party mode (21568..26496, 14x11 tiles, x=9)!
OV4_V60_PATCHES = [
    (0x021748D8, 0x0B038, 13472, 21568),
    (0x021748E0, 0x0B044, 8, 9),
    (0x021748E8, 0x0AB64, 16, 14),
    (0x021748F0, 0x0AD80, 109, 103),
    (0x021748F8, 0x0AE64, 111, 105),
    (0x02174900, 0x0AF30, 64, 60),
]

# Complete mathematical VRAM maps (every single range verified pairwise disjoint & <= 32768!)
VRAM_MAP_6P = [
    ("system", 0, 2208),
    ("Win22_Gold", 2208, 2208 + 11 * 2 * 32),
    ("Win21_List", 2912, 2912 + 30 * 11 * 32),
    ("Win23_Equip", 13472, 13472 + 19 * 11 * 32),
    ("Win27_Held", 20160, 20160 + 11 * 4 * 32),
    ("Win28_Item", 21568, 21568 + 14 * 11 * 32),
    ("Win24_Header", 26592, 26592 + 19 * 2 * 32),
    ("Win25_Qty", 27808, 27808 + 14 * 6 * 32),
    ("Win26_OkCan", 30496, 30496 + 14 * 5 * 32),
]

VRAM_MAP_4P = [
    ("system", 0, 2208),
    ("Win22_Gold", 2208, 2208 + 11 * 2 * 32),
    ("Win21_List", 2912, 2912 + 30 * 13 * 32),
    ("Win23_Equip", 15392, 15392 + 19 * 9 * 32),
    ("Win27_Held", 20864, 20864 + 11 * 4 * 32),
    ("Win28_Item", 22272, 22272 + 15 * 9 * 32),
    ("Win24_Header", 26592, 26592 + 19 * 2 * 32),
    ("Win25_Qty", 27808, 27808 + 14 * 6 * 32),
    ("Win26_OkCan", 30496, 30496 + 14 * 5 * 32),
]


def verify_vram_maps():
    for label, vmap in (("6p", VRAM_MAP_6P), ("4p", VRAM_MAP_4P)):
        prev_hi = 0
        for name, lo, hi in vmap:
            assert lo >= prev_hi, f"{label} overlap: {name} starts at {lo} < {prev_hi}!"
            assert hi <= 32768, f"{label} overflow: {name} ends at {hi} > 32768!"
            prev_hi = hi


def compile_vpc122(rows: list[dict]) -> tuple[bytes, dict]:
    OUT.mkdir(parents=True, exist_ok=True)
    os.environ.update(
        ZIG_GLOBAL_CACHE_DIR=str(OUT / "zig_global"),
        ZIG_LOCAL_CACHE_DIR=str(OUT / "zig_local"),
        HOME=str(OUT),
    )
    cat.write_header(OUT / "vpc_tables121.h", rows)
    ld = (
        f"ENTRY(vpc122_api) SECTIONS {{ "
        f". = 0x{OV4_CODE_BASE:08x}; "
        f".mod : {{ KEEP(*(.start)) *(.text*) *(.rodata*) *(.data*) "
        f". = ALIGN(4); __bss_start = .; *(.bss*) *(COMMON) . = ALIGN(4); __bss_end = .; }} "
        f"/DISCARD/ : {{ *(.ARM.exidx*) *(.eh_frame*) *(.comment*) }} }}"
    )
    (OUT / "vpc122.ld").write_text(ld, encoding="ascii")
    subprocess.run(
        [
            str(ZIG),
            "cc",
            "-target",
            "arm-freestanding-eabi",
            "-mcpu=arm946e_s",
            "-Os",
            "-fno-sanitize=all",
            "-ffreestanding",
            "-fno-stack-protector",
            "-fno-unwind-tables",
            "-marm",
            "-nostdlib",
            "-fno-builtin",
            "-Tvpc122.ld",
            f"-I{OUT}",
            "-Wl,-e,vpc122_api",
            "-o",
            "vpc122.elf",
            str(ROOT / "tools/vpc122.c"),
        ],
        cwd=OUT,
        check=True,
    )
    subprocess.run(
        [str(ZIG), "objcopy", "-O", "binary", "vpc122.elf", "vpc122.bin"],
        cwd=OUT,
        check=True,
    )
    raw = (OUT / "vpc122.bin").read_bytes()
    fields = struct.unpack_from("<17I", raw, 0)
    assert fields[0] == 0x32323156, hex(fields[0])
    bss_start, bss_end = fields[14], fields[15]
    assert OV4_CODE_BASE <= bss_start <= bss_end, (hex(bss_start), hex(bss_end))
    total_size = (bss_end - OV4_CODE_BASE + 3) & ~3
    assert len(raw) <= total_size, (len(raw), total_size)
    if len(raw) < total_size:
        raw = raw + bytes(total_size - len(raw))
    assert len(raw) % 4 == 0

    api = dict(
        magic=hex(fields[0]),
        on_init=fields[1],
        get_stock_slot=fields[2],
        cb10_pre=fields[3],
        cb10_post=fields[4],
        cb7_hook=fields[5],
        cb_next_cat=fields[6],
        cb_prev_cat=fields[7],
        stock_buf=fields[8],
        header_buf=fields[9],
        pages_ptr=fields[10],
        cat_ptr=fields[11],
        filtered_cnt_ptr=fields[12],
        discount_ptr=fields[13],
        bss_start=bss_start,
        bss_end=bss_end,
        cb8_order=fields[16],
        bin_size=len(raw),
    )
    return raw, api


def apply(rom) -> dict:
    verify_vram_maps()
    rows = cat.build_catalogue(rom)
    summary = cat.summarize(rows)
    blob, api = compile_vpc122(rows)

    # 1. Patch data/menu/auction.stb (strict 32-bit literal updates, zero size change!)
    stb = bytearray(rom.getFileByName("data/menu/auction.stb"))
    for off, old_val, new_val in AUCTION_STB_PATCHES:
        a, b, cur = struct.unpack_from("<3I", stb, off)
        assert a == 3 and b == 1 and cur == old_val, (hex(off), (a, b, cur), old_val)
        struct.pack_into("<I", stb, off + 8, new_val)
    rom.setFileByName("data/menu/auction.stb", bytes(stb))

    # 2. Patch ov04 (v60 6-party table + v122 payload + 6 hooks!)
    ovs = rom.loadArm9Overlays()
    ov4 = ovs[4]
    assert ov4.ramAddress == 0x021536E0 and ov4.bssSize == 0
    code_off = OV4_CODE_BASE - ov4.ramAddress
    assert struct.unpack_from("<I", ov4.data, code_off)[0] == 0x31323156

    ov4.data = bytearray(ov4.data[:code_off]) + blob

    for addr, exp_off, old_val, new_val in OV4_V60_PATCHES:
        o, cur = struct.unpack_from("<II", ov4.data, addr - ov4.ramAddress)
        assert o == exp_off and cur == old_val, (hex(addr), hex(o), cur, old_val)
        struct.pack_into("<I", ov4.data, addr - ov4.ramAddress + 4, new_val)

    def emit(source: str) -> int:
        at = ov4.ramAddress + len(ov4.data)
        code = asm(source + "\n.ltorg", at)
        assert len(code) % 4 == 0
        ov4.data += code
        return at

    tramp_init = emit(
        f"""
        push {{r0-r3,ip,lr}}
        bl 0x{api['on_init']:08x}
        pop {{r0-r3,ip,lr}}
        b 0x021749e8
        """
    )
    tramp_cb10_pre = emit(
        f"""
        push {{r1-r3,lr}}
        mov r0,sl
        mov r1,r7
        bl 0x{api['cb10_pre']:08x}
        pop {{r1-r3,pc}}
        """
    )
    tramp_cb7 = emit(
        f"""
        push {{r1-r3,lr}}
        mov r0,r5
        bl 0x{api['cb7_hook']:08x}
        mov r0,r5
        pop {{r1-r3,pc}}
        """
    )

    ov4_end = ov4.ramAddress + len(ov4.data)
    assert ov4_end <= OV4_LIMIT, (hex(ov4_end), hex(OV4_LIMIT))

    hooks = [
        (0x02158278, "b 0x0217bf00", f"b 0x{tramp_init:08x}"),
        (0x021570A4, "b 0x02174c60", f"b 0x{api['get_stock_slot']:08x}"),
        (0x02159020, "bl 0x0217bf10", f"bl 0x{tramp_cb10_pre:08x}"),
        (0x02159328, "bl 0x02175094", f"bl 0x{api['cb10_post']:08x}"),
        (0x02158BB0, "bl 0x0217bf24", f"bl 0x{tramp_cb7:08x}"),
        (0x02158DB8, "bl 0x021f6e90", f"bl 0x{api['cb8_order']:08x}"),
    ]
    for at, old_ins, new_ins in hooks:
        patch(ov4, at, old_ins, new_ins)

    rom.files[ov4.fileID] = ov4.save(compress=False)
    rom.arm9OverlayTable = ndspy.code.saveOverlayTable(ovs)

    return dict(
        catalogue_total=summary["total"],
        vram_map_6p=VRAM_MAP_6P,
        vram_map_4p=VRAM_MAP_4P,
        ov4_base=hex(OV4_CODE_BASE),
        ov4_new_end=hex(ov4_end),
        ov4_size=len(ov4.data),
        ov4_free_remaining=OV4_LIMIT - ov4_end,
        api={k: (hex(v) if isinstance(v, int) else v) for k, v in api.items()},
        tramps=dict(
            init=hex(tramp_init),
            cb10_pre=hex(tramp_cb10_pre),
            cb7=hex(tramp_cb7),
        ),
        hooks=[(hex(a), o, n) for a, o, n in hooks],
    )
