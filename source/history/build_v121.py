# Historical Water’s Edition patch source. See README.md in this directory.
"""Reproducible Water Mod v121 build (upgrades v120 -> v121, ov04 only!):
Recalibrates all 512 official DQVC items strictly by real ROM equipment stats
(ATK, DEF, Deftness, Agility, Magical Might/Mending, Evasion, Block) and vanilla
town shop progression (T1..T13 + 5 Postgame tiers) so every Reputation Level
matches the exact equipment power available in towns at that point in the story.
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

V120_SHA = "5d097958fcc394d505cb94913402131a4d3e37c980fe0257af52ea7e23f19f85"
OUT = STAGE / "v121"
CANDIDATE = OUT / "Dragon Quest IX - Water Mod v121.nds"
MANIFEST = OUT / "manifest.json"
ZIG = ROOT.parent / "tools/zig-x86_64-windows-0.15.2/zig.exe"

OV4_CODE_BASE = 0x02174C00
OV4_LIMIT = 0x021842A0


def compile_vpc121(rows: list[dict]) -> tuple[bytes, dict]:
    OUT.mkdir(parents=True, exist_ok=True)
    os.environ.update(
        ZIG_GLOBAL_CACHE_DIR=str(OUT / "zig_global"),
        ZIG_LOCAL_CACHE_DIR=str(OUT / "zig_local"),
        HOME=str(OUT),
    )
    cat.write_header(OUT / "vpc_tables121.h", rows)
    ld = (
        f"ENTRY(vpc121_api) SECTIONS {{ "
        f". = 0x{OV4_CODE_BASE:08x}; "
        f".mod : {{ KEEP(*(.start)) *(.text*) *(.rodata*) *(.data*) "
        f". = ALIGN(4); __bss_start = .; *(.bss*) *(COMMON) . = ALIGN(4); __bss_end = .; }} "
        f"/DISCARD/ : {{ *(.ARM.exidx*) *(.eh_frame*) *(.comment*) }} }}"
    )
    (OUT / "vpc121.ld").write_text(ld, encoding="ascii")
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
            "-Tvpc121.ld",
            f"-I{OUT}",
            "-Wl,-e,vpc121_api",
            "-o",
            "vpc121.elf",
            str(ROOT / "tools/vpc121.c"),
        ],
        cwd=OUT,
        check=True,
    )
    subprocess.run(
        [str(ZIG), "objcopy", "-O", "binary", "vpc121.elf", "vpc121.bin"],
        cwd=OUT,
        check=True,
    )
    raw = (OUT / "vpc121.bin").read_bytes()
    fields = struct.unpack_from("<16I", raw, 0)
    assert fields[0] == 0x31323156, hex(fields[0])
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
    blob, api = compile_vpc121(rows)

    ovs = rom.loadArm9Overlays()
    ov4 = ovs[4]
    assert ov4.ramAddress == 0x021536E0 and ov4.bssSize == 0
    # Verify this is v120's ov04 ('V120' at 0x02174c00) and v60 Win 28 VRAM fix is intact!
    code_off = OV4_CODE_BASE - ov4.ramAddress
    assert struct.unpack_from("<I", ov4.data, code_off)[0] == 0x30323156
    assert struct.unpack_from("<II", ov4.data, 0x021748D8 - ov4.ramAddress) == (0xB038, 13472)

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

    # Re-point the exact 5 v120 hooks in ov04 to v121!
    hooks = [
        (0x02158278, "b 0x0217bf00", f"b 0x{tramp_init:08x}"),
        (0x021570A4, "b 0x02174c60", f"b 0x{api['get_stock_slot']:08x}"),
        (0x02159020, "bl 0x0217bf10", f"bl 0x{tramp_cb10_pre:08x}"),
        (0x02159328, "bl 0x02175094", f"bl 0x{api['cb10_post']:08x}"),
        (0x02158BB0, "bl 0x0217bf24", f"bl 0x{tramp_cb7:08x}"),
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
