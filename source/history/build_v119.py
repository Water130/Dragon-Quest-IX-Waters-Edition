# Historical Water’s Edition patch source. See README.md in this directory.
"""Reproducible Water Mod v119 build:
1. Fixes missing Gold display in DQVC (VPC) by expanding auction.stb heap 3
   from 10 KiB to 20 KiB (exhausted by v60's +20 6-party widgets right before
   Gold number widget 201).
2. Replaces the 20-victory rotating 6-item VPC shop with a cumulative 12-level
   Reputation-gated catalogue (Lv.1 = 1 page / 6 items .. Lv.12 MAX = 12 pages /
   72 curated progression-coherent items, -10% VIP discount at Lv.11+, Q155
   Christmas Cake safeguard, native LEFT/RIGHT and L/R page flipping, and
   bilingual FR/EN top header bar integrated into widened Win 22).
"""
import gc
import hashlib
import json
import os
import struct
import subprocess
from pathlib import Path

from build_loot_rates import ROOT, SOURCE
from build_v57_release import asm, ndspy, patch
from install_party6 import read, sha, write
from v57_stage import STAGE, stats, worker
import vpc_catalogue119 as cat

V118_SHA = "9da8f301d8e683a01eef1c488786548a69ccc62045f40d2a493e6f76f32a7e49"
OUT = STAGE / "v119"
CANDIDATE = OUT / "Dragon Quest IX - Water Mod v119.nds"
MANIFEST = OUT / "manifest.json"
ZIG = ROOT.parent / "tools/zig-x86_64-windows-0.15.2/zig.exe"

OV4_OLD_END = 0x02174BE8
OV4_CODE_BASE = 0x02174C00
OV4_LIMIT = 0x021842A0

# Exact verified 32-bit literal patches inside data/menu/auction.stb (no size change):
#   0x15a6c: CreateSubHeap(parent=0, id=3, 10*1024) -> 20*1024 (fixes Gold widget 201!)
#   fn 91 (Win 22 top header bar): widen x=20..31 (w=11) -> x=1..31 (w=30) at VRAM 27808,
#   shifting Gold coin (wid 200) and Gold number (wid 201) +152 px right so Gold stays
#   pinned top-right while x=6..168 displays bilingual Reputation Level + Page indicator.
AUCTION_STB_PATCHES = [
    (0x15A6C, 10, 20),       # heap 3: 10 KiB -> 20 KiB
    (0x07164, 11, 30),       # Win 22 width: 11 -> 30 tiles
    (0x071F4, 75, 227),      # wid 200 ('G' icon) x: 75 -> 227 px
    (0x07260, 73, 225),      # wid 201 (Gold number) x: 73 -> 225 px
    (0x07320, 2208, 23040),  # Win 22 VRAM offset: 2208 -> 23040 (23040..24960, disjoint from Win21/23/27/28/25/26!)
    (0x0732C, 20, 1),        # Win 22 x_tile: 20 -> 1
    (0x07344, 11, 30),       # Win 22 w_tiles: 11 -> 30
    (0x0B030, 22624, 15392), # Win 28 (mutually exclusive with Win 23/27) shares Win 23 VRAM (4-party fallback)
]


def compile_vpc119() -> tuple[bytes, dict]:
    OUT.mkdir(parents=True, exist_ok=True)
    os.environ.update(
        ZIG_GLOBAL_CACHE_DIR=str(OUT / "zig_global"),
        ZIG_LOCAL_CACHE_DIR=str(OUT / "zig_local"),
        HOME=str(OUT),
    )
    cat.write_header(OUT / "vpc_tables119.h")
    ld = (
        f"ENTRY(vpc119_api) SECTIONS {{ "
        f". = 0x{OV4_CODE_BASE:08x}; "
        f".mod : {{ KEEP(*(.start)) *(.text*) *(.rodata*) *(.data*) "
        f". = ALIGN(4); __bss_start = .; *(.bss*) *(COMMON) . = ALIGN(4); __bss_end = .; }} "
        f"/DISCARD/ : {{ *(.ARM.exidx*) *(.eh_frame*) *(.comment*) }} }}"
    )
    (OUT / "vpc119.ld").write_text(ld, encoding="ascii")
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
            "-Tvpc119.ld",
            f"-I{OUT}",
            "-Wl,-e,vpc119_api",
            "-o",
            "vpc119.elf",
            str(ROOT / "tools/vpc119.c"),
        ],
        cwd=OUT,
        check=True,
    )
    subprocess.run(
        [str(ZIG), "objcopy", "-O", "binary", "vpc119.elf", "vpc119.bin"],
        cwd=OUT,
        check=True,
    )
    raw = (OUT / "vpc119.bin").read_bytes()
    fields = struct.unpack_from("<12I", raw, 0)
    assert fields[0] == 0x39313156, hex(fields[0])
    bss_start, bss_end = fields[10], fields[11]
    assert OV4_CODE_BASE <= bss_start <= bss_end, (hex(bss_start), hex(bss_end))
    total_size = (bss_end - OV4_CODE_BASE + 3) & ~3
    assert len(raw) <= total_size, (len(raw), total_size, hex(bss_start), hex(bss_end))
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
        stock_buf=fields[6],
        header_buf=fields[7],
        pages_ptr=fields[8],
        discount_ptr=fields[9],
        bss_start=bss_start,
        bss_end=bss_end,
        bin_size=len(raw),
    )
    return raw, api


def patch_auction_stb(stb_bytes: bytes) -> bytes:
    buf = bytearray(stb_bytes)
    for off, old_val, new_val in AUCTION_STB_PATCHES:
        op, sub, val = struct.unpack_from("<III", buf, off)
        assert (op, sub, val) == (3, 1, old_val), (hex(off), (op, sub, val), old_val)
        struct.pack_into("<I", buf, off + 8, new_val)
    return bytes(buf)


def apply(rom) -> dict:
    cat_info = cat.verify_catalogue(rom)
    stb_old = rom.getFileByName("data/menu/auction.stb")
    stb_new = patch_auction_stb(stb_old)
    assert len(stb_new) == len(stb_old)
    rom.setFileByName("data/menu/auction.stb", stb_new)

    blob, api = compile_vpc119()
    ovs = rom.loadArm9Overlays()
    ov4 = ovs[4]
    assert ov4.ramAddress == 0x021536E0
    assert ov4.ramAddress + len(ov4.data) == OV4_OLD_END, hex(ov4.ramAddress + len(ov4.data))
    assert ov4.bssSize == 0

    # Update v60's Win 28 VRAM table entry (0x021748d8: (0xb038, 21920) -> 13472) so mutually-exclusive
    # Win 28 shares Win 23's 6-party VRAM (13472..20160), leaving 23040..24960 100% exclusive to Win 22!
    v60_w28_off = 0x021748D8 - ov4.ramAddress
    assert struct.unpack_from("<II", ov4.data, v60_w28_off) == (0xB038, 21920)
    struct.pack_into("<I", ov4.data, v60_w28_off + 4, 13472)

    # Align to OV4_CODE_BASE (0x02174C00) and append compiled C module + zeroed BSS
    pad = OV4_CODE_BASE - (ov4.ramAddress + len(ov4.data))
    assert 0 <= pad < 64
    ov4.data += bytes(pad) + blob

    def emit(source: str) -> int:
        at = ov4.ramAddress + len(ov4.data)
        code = asm(source + "\n.ltorg", at)
        assert len(code) % 4 == 0
        ov4.data += code
        return at

    # Tiny register-preserving ARM shims for the 3 mid-function hooks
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
        (0x02158278, "b 0x021749e8", f"b 0x{tramp_init:08x}"),
        (0x021570A4, "push {r3,r4,r5,lr}", f"b 0x{api['get_stock_slot']:08x}"),
        (0x02159020, "ldrsh r0,[r7,#0x5e]", f"bl 0x{tramp_cb10_pre:08x}"),
        (0x02159328, "bl 0x02158bd4", f"bl 0x{api['cb10_post']:08x}"),
        (0x02158BB0, "mov r0,r5", f"bl 0x{tramp_cb7:08x}"),
    ]
    for at, old_ins, new_ins in hooks:
        patch(ov4, at, old_ins, new_ins)

    rom.files[ov4.fileID] = ov4.save(compress=False)
    rom.arm9OverlayTable = ndspy.code.saveOverlayTable(ovs)

    return dict(
        catalogue_items=cat_info["count"],
        catalogue_tiers=cat_info["tiers"],
        auction_stb_sha256_before=hashlib.sha256(stb_old).hexdigest(),
        auction_stb_sha256_after=hashlib.sha256(stb_new).hexdigest(),
        auction_stb_patches=[(hex(a), o, n) for a, o, n in AUCTION_STB_PATCHES],
        ov4_base=hex(OV4_CODE_BASE),
        ov4_old_end=hex(OV4_OLD_END),
        ov4_new_end=hex(ov4_end),
        ov4_added_bytes=ov4_end - OV4_OLD_END,
        ov4_free_remaining=OV4_LIMIT - ov4_end,
        api={k: (hex(v) if isinstance(v, int) else v) for k, v in api.items()},
        tramps=dict(
            init=hex(tramp_init),
            cb10_pre=hex(tramp_cb10_pre),
            cb7=hex(tramp_cb7),
        ),
        hooks=[(hex(a), o, n) for a, o, n in hooks],
    )
