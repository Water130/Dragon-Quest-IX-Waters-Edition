# Historical Water’s Edition patch source. See README.md in this directory.
"""v118: Golden-Yellow Pixel EXP Gauge & 12 Distinct Pixel-Art Level Badges on the Reputation Panel.

Replaces the white ASCII `[=========-]` bar in `X -> Misc -> Profile Settings` (window `0x16`) with:
1) A true 80x7 px beveled golden-yellow pixel EXP gauge (76 interior pixels, warm amber bevel,
   bright white leading-edge glint, sparkling gold at Lv.12 MAX).
2) 12 handcrafted 16x16 multi-color pixel-art RPG badges (one distinct badge per Reputation level
   Lv.1..Lv.12 MAX: Iron Buckler, Bronze Medal, Silver Crest, Emerald Signet, Sapphire Star,
   Gold Shield, Amethyst Crest, Ruby Flame, Platinum Diadem, Royal Gold Crown, Celestrian Wings,
   Supreme Winged Halo Crown) plus crisp 5px `Nv.X` / `Lv.X` / `MAX` label (FR & EN).
3) Uses ONLY window 0x16's native Bank 0 palette inks — zero palette writes, zero OAM slots,
   zero extra VRAM allocations, zero side-effects on any other menu or screen.
"""
from build_v117 import (
    ROOT, TARGET, original, ORIGINAL_SHA, Reader, pack32, stream, STAGE,
    worker, safe_dir, stats, sha, read, write, U, fetch, asm,
    resident, SEC8_BASE, V117_SEC8_END,
)
from rep_badges118 import write_header
from pathlib import Path
import os
import struct
import subprocess

V117 = '17569e501333b507ba7c075ba1e8fb035d01c8c4fc55936b7d1078a4b2381f91'
OUT = safe_dir(STAGE / 'v118')
QA = safe_dir(STAGE / 'qa' / 'v118')
CANDIDATE = OUT / TARGET.name
MANIFEST = OUT / 'candidate.json'
REPORT = ROOT / 'build/party6/v118_release'
PREV = ROOT / 'build/rollback/Dragon Quest IX - Water Mod v117.nds'
PRIOR = ROOT / 'build/party6/v117_release/manifest.json'
SOURCES = ['build_v118.py', 'repui118.c', 'rep_badges118.py', 'build_v117.py']

REPUI118_BASE  = 0x027CB800   # >= V117_SEC8_END (0x027CB7F0), 16-byte aligned in sec[8]
REPUI118_LIMIT = 0x027CCA00   # 4,608 B budget (actual ~2.4 KiB; sec[8] ends at 0x027CD000)

OV2_PREP_HOOK_VA   = 0x02182C30  # existing v58 stub: bl 0x027860b4 -> bl rep_prepare_v118
OV2_RENDER_HOOK_VA = 0x0215BAD0  # ov02 Misc window text render: bl 0x0205d5e0 -> bl rep_post_render_v118


def compile_repui118():
    tools = ROOT / 'tools'
    write_header(OUT / 'rep_badges118.h')
    ld = OUT / 'repui118.ld'
    ld.write_text(
        f'ENTRY(rep_prepare_v118)\n'
        f'SECTIONS {{\n'
        f'  . = 0x{REPUI118_BASE:08X};\n'
        f'  .mod : {{\n'
        f'    KEEP(*(.text.rep_prepare_v118))\n'
        f'    KEEP(*(.text.rep_post_render_v118))\n'
        f'    *(.text*)\n'
        f'    *(.rodata*)\n'
        f'    *(.data*)\n'
        f'  }}\n'
        f'  /DISCARD/ : {{ *(.ARM.exidx*) *(.eh_frame*) *(.comment*) }}\n'
        f'}}\n',
        encoding='ascii',
    )
    zig = ROOT.parent / 'tools/zig-x86_64-windows-0.15.2/zig.exe'
    cache = STAGE / 'v58'
    env = dict(
        os.environ,
        ZIG_GLOBAL_CACHE_DIR=str(cache / 'global'),
        ZIG_LOCAL_CACHE_DIR=str(cache / 'local'),
        HOME=str(OUT),
    )
    subprocess.run(
        [
            str(zig), 'cc', '-target', 'arm-freestanding-eabi', '-mcpu=arm946e_s',
            '-Oz', '-g', '-Wall', '-Wextra', '-Wno-unused-parameter',
            '-fno-sanitize=all', '-ffreestanding', '-fno-stack-protector',
            '-fno-unwind-tables', '-marm', '-nostdlib', '-fno-builtin',
            '-ffunction-sections', '-fdata-sections',
            '-I', str(tools), '-I', str(OUT),
            '-T', str(ld), '-Wl,--gc-sections,-e,rep_prepare_v118',
            '-o', str(OUT / 'repui118.elf'), str(tools / 'repui118.c'),
        ],
        cwd=OUT, env=env, check=True,
    )
    elf = (OUT / 'repui118.elf').read_bytes()
    assert elf[:6] == b'\x7fELF\x01\x01' and U(elf, 24) == REPUI118_BASE
    stride, count = struct.unpack_from('<HH', elf, 46)
    sections = [struct.unpack_from('<10I', elf, U(elf, 32) + i * stride) for i in range(count)]
    syms = {}
    code = None
    for _, kind, flags, addr, offset, size, link, _, __, ent in sections:
        if flags & 2 and size:
            assert code is None and kind == 1 and addr == REPUI118_BASE and addr + size <= REPUI118_LIMIT, (
                hex(addr), size, REPUI118_LIMIT - REPUI118_BASE
            )
            code = elf[offset : offset + size]
        if kind == 2:
            for j in range(offset, offset + size, ent):
                name_off, value = struct.unpack_from('<2I', elf, j)
                a = sections[link][4] + name_off
                sname = elf[a : elf.index(0, a)].decode('ascii')
                if REPUI118_BASE <= value < REPUI118_LIMIT:
                    syms[sname] = value
    assert code is not None
    assert 'rep_prepare_v118' in syms and 'rep_post_render_v118' in syms, syms
    return code, syms


def edits(source):
    assert sha(source) == V117 and sha(original()) == ORIGINAL_SHA
    blob, syms = compile_repui118()
    prep_va = syms['rep_prepare_v118']
    post_va = syms['rep_post_render_v118']

    changes = []
    with source.open('rb') as f:
        r = Reader(f)
        sec8_pos, sec8_block = resident(f, r)
        sec8_rel = sec8_pos - SEC8_BASE

        def put(at, old, new, desc):
            got = fetch(f, at, len(old))
            assert got == old and len(new) == len(old) > 0, (
                desc, hex(at), got[:16].hex(), old[:16].hex()
            )
            if old != new:
                changes.append((at, len(old), new))

        # 1. Place compiled repui118.c + 12 badges in verified-free sec[8] (0x027CB800..0x027CCA00)
        slot_len = REPUI118_LIMIT - REPUI118_BASE
        assert len(blob) <= slot_len
        assert not any(sec8_block[REPUI118_BASE - SEC8_BASE : REPUI118_LIMIT - SEC8_BASE])
        put(sec8_rel + REPUI118_BASE, bytes(len(blob)), blob, 'repui118 code + 12 badges')

        # 2. Hook ov02 (2 instructions ONLY: v58 prep stub + 0x0215bad0 text render call)
        ov2_tbl = U(r.head, 0x50) + 32 * 2
        inf2 = struct.unpack('<8I', fetch(f, ov2_tbl, 32))
        lo2, hi2 = r.spans[inf2[6]]
        assert hi2 - lo2 == inf2[2] == inf2[7]
        ov2_rel = lo2 - inf2[1]

        put(
            ov2_rel + OV2_PREP_HOOK_VA,
            asm('bl 0x027860b4', OV2_PREP_HOOK_VA),
            asm(f'bl 0x{prep_va:08X}', OV2_PREP_HOOK_VA),
            'ov02 rep_prepare_v118 hook',
        )
        put(
            ov2_rel + OV2_RENDER_HOOK_VA,
            asm('bl 0x0205d5e0', OV2_RENDER_HOOK_VA),
            asm(f'bl 0x{post_va:08X}', OV2_RENDER_HOOK_VA),
            'ov02 rep_post_render_v118 hook',
        )

    changes.sort()
    assert all(a + n <= b for (a, n, _), (b, _, _) in zip(changes, changes[1:]))
    extra = dict(
        repui_base=hex(REPUI118_BASE),
        repui_bytes=len(blob),
        repui_headroom=REPUI118_LIMIT - (REPUI118_BASE + len(blob)),
        entries={k: hex(syms[k]) for k in ('rep_prepare_v118', 'rep_post_render_v118')},
        badges=12,
        gauge_px='80x7 (76 interior px)',
    )
    return changes, syms, extra
