# Historical Water’s Edition patch source. See README.md in this directory.
"""Reproducible Water Mod v120 build (upgrades v119 -> v120, ov04 only!):
Replaces v119's 72-item curated preview with 100% of ALL 512 official DQVC items,
cumulatively unlocked across all 12 Reputation Levels (Lv.1 .. Lv.12), sorted by
progression & category, with live category tabs (Y = Next / X = Prev: All, Items,
Weapons, Armour, Accessories), partial-page safe row restore + cursor clamping,
Gold display intact, Q155 Christmas Cake early unlock, and -10% VIP discount at Lv.11+.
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
import vpc_catalogue120 as cat

V119_SHA = "ca579e5103362529a73c48668bb3c0ef3fc7a67898dfada0b56345395b067930"
OUT = STAGE / "v120"
CANDIDATE = OUT / "Dragon Quest IX - Water Mod v120.nds"
MANIFEST = OUT / "manifest.json"
ZIG = ROOT.parent / "tools/zig-x86_64-windows-0.15.2/zig.exe"

OV4_CODE_BASE = 0x02174C00
OV4_LIMIT = 0x021842A0


def compile_vpc120(rows: list[dict]) -> tuple[bytes, dict]:
    OUT.mkdir(parents=True, exist_ok=True)
    os.environ.update(
        ZIG_GLOBAL_CACHE_DIR=str(OUT / "zig_global"),
        ZIG_LOCAL_CACHE_DIR=str(OUT / "zig_local"),
        HOME=str(OUT),
    )
    cat.write_header(OUT / "vpc_tables120.h", rows)
    ld = (
        f"ENTRY(vpc120_api) SECTIONS {{ "
        f". = 0x{OV4_CODE_BASE:08x}; "
        f".mod : {{ KEEP(*(.start)) *(.text*) *(.rodata*) *(.data*) "
        f". = ALIGN(4); __bss_start = .; *(.bss*) *(COMMON) . = ALIGN(4); __bss_end = .; }} "
        f"/DISCARD/ : {{ *(.ARM.exidx*) *(.eh_frame*) *(.comment*) }} }}"
    )
    (OUT / "vpc120.ld").write_text(ld, encoding="ascii")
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
            "-Tvpc120.ld",
            f"-I{OUT}",
            "-Wl,-e,vpc120_api",
            "-o",
            "vpc120.elf",
            str(ROOT / "tools/vpc120.c"),
        ],
        cwd=OUT,
        check=True,
    )
    subprocess.run(
        [str(ZIG), "objcopy", "-O", "binary", "vpc120.elf", "vpc120.bin"],
        cwd=OUT,
        check=True,
    )
    raw = (OUT / "vpc120.bin").read_bytes()
    fields = struct.unpack_from("<16I", raw, 0)
    assert fields[0] == 0x30323156, hex(fields[0])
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
        bin_size=len(raw),
    )
    return raw, api


def apply(rom) -> dict:
    rows = cat.build_catalogue(rom)
    summary = cat.summarize(rows)
    blob, api = compile_vpc120(rows)

    ovs = rom.loadArm9Overlays()
    ov4 = ovs[4]
    assert ov4.ramAddress == 0x021536E0 and ov4.bssSize == 0
    # Verify this is v119's ov04 ('V119' at 0x02174c00) and v60 Win 28 VRAM fix is intact!
    code_off = OV4_CODE_BASE - ov4.ramAddress
    assert struct.unpack_from("<I", ov4.data, code_off)[0] == 0x39313156
    assert struct.unpack_from("<II", ov4.data, 0x021748D8 - ov4.ramAddress) == (0xB038, 13472)

    # Replace v119 payload at 0x02174C00 with v120 payload!
    ov4.data = bytearray(ov4.data[:code_off]) + blob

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

    # Re-point the exact 5 v119 hooks in ov04 to v120!
    hooks = [
        (0x02158278, "b 0x021761ec", f"b 0x{tramp_init:08x}"),
        (0x021570A4, "b 0x02174c50", f"b 0x{api['get_stock_slot']:08x}"),
        (0x02159020, "bl 0x021761fc", f"bl 0x{tramp_cb10_pre:08x}"),
        (0x02159328, "bl 0x02174f10", f"bl 0x{api['cb10_post']:08x}"),
        (0x02158BB0, "bl 0x02176210", f"bl 0x{tramp_cb7:08x}"),
    ]
    for at, old_ins, new_ins in hooks:
        patch(ov4, at, old_ins, new_ins)

    rom.files[ov4.fileID] = ov4.save(compress=False)
    rom.arm9OverlayTable = ndspy.code.saveOverlayTable(ovs)

    return dict(
        catalogue_total=summary["total"],
        per_tier={str(k): v for k, v in summary["per_tier"].items()},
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
