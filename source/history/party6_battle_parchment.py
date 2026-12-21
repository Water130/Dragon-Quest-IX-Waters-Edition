# Historical Water’s Edition patch source. See README.md in this directory.
"""Exact native parchment composited behind the accepted compact cards,
with live dynamic custom menu colours for all 1..6 battle rows.

Keep the native parchment tiles/palette15; cards use BG palettes 6..11 (one
bank per row, entry 9 = own row custom colour, entry 14 = next row custom
colour for 28px straddling tiles). Mixed parchment/card tiles use BG palette 12
(up to 9 static colours + entries 10..15 = rows 0..5 live custom colours) and
BG palette 13 (up to 14 static colours + entry 15 = last row live custom
colour for odd party sizes). Palette 14 (font) and OBJ palettes stay untouched.
"""
import struct
from build_mod import ROOT
from party6_battle_ui_assets import pac_entries


def tile_pixels(texture, entry):
    out = []
    for y in range(8):
        for x in range(8):
            xx = 7 - x if entry & 1024 else x
            yy = 7 - y if entry & 2048 else y
            out.append(texture[(entry & 1023) * 32 + yy * 4 + xx // 2] >> (4 * (xx % 2)) & 15)
    return out


def backgrounds(texture, palette, language, party_count=6, top_aligned=True):
    assert 1 <= party_count <= 6
    es, _ = pac_entries((ROOT / 'analysis/party6_ui_assets/bg_btl3.pac').read_bytes())
    assets = {n: d for n, h, d, p in es}
    native = assets['bg_bt.bncg'][16:]
    card_tex = texture if language == 2 else native
    back = struct.unpack('<768H', assets['bg_bt.bnsc'][16:])
    colours = struct.unpack('<256H', palette)
    assert not any(colours[7 * 16 : 14 * 16]), 'A reserved BG palette is already used'

    # 9 shared neutral card RGBs mapped to fixed indices 1..5, 10..13 in banks 6..11.
    neutral_indices = (1, 2, 3, 4, 5, 10, 11, 12, 13)
    neutral_map = {colours[2 * 16 + i]: i for i in neutral_indices}
    default_row_rgb = [colours[(2 + (i & 3)) * 16 + 9] for i in range(6)]

    maps = {n: d for n, h, d, p in es if n.endswith('.bnsc')}

    def decode(name):
        raw = maps[name]
        w, h = struct.unpack_from('<HH', raw, 4)
        tiles = struct.unpack('<' + 'H' * (w * h), raw[16:])
        result = []
        for y in range(h * 8):
            row = []
            for x in range(w * 8):
                t = tiles[y // 8 * w + x // 8]
                xx = x % 8
                yy = y % 8
                if t & 1024:
                    xx = 7 - xx
                if t & 2048:
                    yy = 7 - yy
                b = card_tex[(t & 1023) * 32 + yy * 4 + xx // 2]
                row.append(b >> (4 * (xx % 2)) & 15)
            result.append(row)
        return result

    large = decode('bg_bt_large.bnsc')
    small = decode('bg_bt_small.bnsc')
    level = decode('bg_bt_lv_fr.bnsc' if language == 2 else 'bg_bt_lv_en.bnsc')
    active_y = [0, 1, 2, *range(8, 13), 20, 21, *range(24, 36), 35, 35,
                *range(36, 49), *range(51, 64), 70, 71]
    inactive_y = [0, 1, 8, 9, *range(10, 16), 16, 16, 18, 19, 22, 23,
                  *range(24, 30), 30, 30, 32, 33, 38, 39]
    summary_y = [5, 6, 7, *range(8, 30), 33, 34, 35]

    prepared = []
    mixed12_static = set()
    mixed13_static = set()
    for selected in range(party_count + 1):
        canvas = [[None] * 256 for _ in range(192)]
        top = (24 if selected == party_count else 0) if top_aligned else (
            192 - party_count * 28 if selected == party_count else (6 - party_count) * 28)
        spans = []
        for r in range(party_count):
            is_sel = (r == selected)
            pixels = large if is_sel else small
            ys = active_y if is_sel else inactive_y
            x0 = 0 if is_sel else 8
            spans.append((top, top + len(ys), x0, x0 + len(pixels[0])))

            def sym(i, row_idx=r):
                if i == 0:
                    return None
                if i == 9:
                    return ('row', row_idx)
                return ('rgb', colours[2 * 16 + i])

            for dy, sy in enumerate(ys):
                canvas[top + dy][x0 : x0 + len(pixels[sy])] = [sym(i) for i in pixels[sy]]
                if not is_sel:
                    canvas[top + dy][x0 + 112 : x0 + 232] = [sym(i) for i in small[summary_y[dy]][112:232]]
            label_y = 14
            for dy, line in enumerate(level):
                canvas[top + label_y + dy][32:48] = [sym(i) for i in line]
            top += len(ys)

        frame = []
        for pos in range(768):
            tx, ty = (pos % 32) * 8, (pos // 32) * 8
            outside = [not any(lo <= ty + y < hi and left <= tx + x < right for lo, hi, left, right in spans)
                       for y in range(8) for x in range(8)]
            if all(outside):
                frame.append(('native', back[pos]))
                continue
            fg = [canvas[ty + y][tx + x] for y in range(8) for x in range(8)]
            if not any(outside):
                frame.append(('front', fg))
                continue
            bg = tile_pixels(native, back[pos])
            bank = back[pos] >> 12
            pix = [('rgb', colours[bank * 16 + b]) if empty else f for f, b, empty in zip(fg, bg, outside)]
            rtags = {p[1] for p in pix if p is not None and p[0] == 'row'}
            srgbs = {p[1] for p in pix if p is not None and p[0] == 'rgb'}
            # Route corner mixed tiles (rows 0..party_count-2, 6 static RGBs) to bank 12;
            # route bottom-edge mixed tiles (last row or border-only, <= 13 static RGBs) to bank 13.
            if rtags and rtags != {party_count - 1}:
                mixed12_static |= srgbs
                frame.append(('mixed12', pix))
            else:
                assert rtags <= {party_count - 1}, ('mixed13 row tag', pos, rtags)
                mixed13_static |= srgbs
                frame.append(('mixed13', pix))
        prepared.append(frame)

    assert len(mixed12_static) <= 9, ('bank 12 static RGB overflow', len(mixed12_static))
    assert len(mixed13_static) <= 14, ('bank 13 static RGB overflow', len(mixed13_static))

    # Build the 8 BG palettes (banks 6..13 -> 0x050004C0..0x050005BF)
    palettes = []
    for r in range(6):
        p = [0] * 16
        p[0] = colours[2 * 16 + 0]
        for i in neutral_indices:
            p[i] = colours[2 * 16 + i]
        p[9] = default_row_rgb[r]
        p[14] = default_row_rgb[r + 1] if r + 1 < 6 else default_row_rgb[r]
        p[15] = 0x7FFF
        palettes.append(p)

    # Bank 12: [0] + up to 9 static RGBs (1..9) + rows 0..5 dynamic colors (10..15)
    m12_list = sorted(mixed12_static)
    p12 = [0] + m12_list + [0] * (9 - len(m12_list)) + list(default_row_rgb)
    assert len(p12) == 16
    palettes.append(p12)
    lut12 = {c: 1 + i for i, c in enumerate(m12_list)}

    # Bank 13: [0] + up to 14 static RGBs (1..14) + last row dynamic color (15)
    m13_list = sorted(mixed13_static)
    p13 = [0] + m13_list + [0] * (14 - len(m13_list)) + [default_row_rgb[party_count - 1]]
    assert len(p13) == 16
    palettes.append(p13)
    lut13 = {c: 1 + i for i, c in enumerate(m13_list)}

    preserve = set(range(119))
    for n, d in assets.items():
        if n.endswith('.bnsc') and n not in ('bg_bt_large.bnsc', 'bg_bt_small.bnsc'):
            preserve.update(e & 1023 for e in struct.unpack('<' + 'H' * ((len(d) - 16) // 2), d[16:]))
    available = [i for i in range(119, 320) if i not in preserve]
    unique = {}
    out = []
    tiles = []

    def flipped(data, h, v):
        rows = [data[y * 4 : y * 4 + 4] for y in range(8)]
        if v:
            rows.reverse()
        if h:
            rows = [bytes(((b & 15) << 4) | (b >> 4) for b in reversed(r)) for r in rows]
        return b''.join(rows)

    for frame in prepared:
        mapping = []
        for kind, pix in frame:
            if kind == 'native':
                mapping.append(pix)
                continue
            if kind == 'front':
                rows_in = sorted({p[1] for p in pix if p is not None and p[0] == 'row'})
                r0 = rows_in[0] if rows_in else 0
                assert all(r in (r0, r0 + 1) for r in rows_in), rows_in
                bank = 6 + r0
                idxs = [
                    0 if p is None else (9 if p[1] == r0 else 14) if p[0] == 'row' else neutral_map[p[1]]
                    for p in pix
                ]
            elif kind == 'mixed12':
                bank = 12
                idxs = [
                    0 if p is None else (10 + p[1]) if p[0] == 'row' else lut12[p[1]]
                    for p in pix
                ]
            else:
                bank = 13
                idxs = [
                    0 if p is None else 15 if p[0] == 'row' else lut13[p[1]]
                    for p in pix
                ]
            data = bytes(a | (b << 4) for a, b in zip(idxs[::2], idxs[1::2]))
            if data not in unique:
                assert available, ('BG tile capacity', len(tiles))
                index = available.pop(0)
                tiles.append((index, data))
                for h, v in ((False, False), (True, False), (False, True), (True, True)):
                    unique.setdefault(flipped(data, h, v), index | (1024 if h else 0) | (2048 if v else 0))
            mapping.append((bank << 12) | unique[data])
        out.append(struct.pack('<768H', *mapping))
    return out, tiles, struct.pack('<128H', *(c for p in palettes for c in p))
