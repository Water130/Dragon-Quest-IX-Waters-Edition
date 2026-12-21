# Historical Water’s Edition patch source. See README.md in this directory.
"""Bounded extension of native battle glyph banks (not installed yet).

Retain cells/tiles used by the original four actors. Append independent job
and level banks for the two extra permanent actors and the separate guest.
This changes resources only; allocation, OAM keys and layout need matching
engine changes before this can be enabled in the ROM builder.
"""
import struct

CAPACITY = 7
CELL_COUNT = 46
TILE_COUNT = 86  # 128-byte units, the game's OBJ 1D mapping mode.
DESCRIPTOR_SIZE = 0x28


def pac_entries(raw):
    entries = []
    p = 0
    while True:
        assert p + 0x50 <= len(raw), 'PAC terminator/header truncated'
        h = raw[p:p + 0x50]
        if not h[0]:
            return entries, raw[p:]
        name = h[:64].split(b'\0', 1)[0].decode('ascii')
        off, size, step = struct.unpack_from('<III', h, 0x40)
        assert off == 0x50 and step % 16 == 0
        assert off + size <= step and p + step <= len(raw)
        entries.append((name, h, raw[p + off:p + off + size],
                        raw[p + off + size:p + step]))
        p += step


def pack_pac(entries, tail):
    out = bytearray()
    for name, old_header, data, old_padding in entries:
        h = bytearray(old_header)
        assert h[:64].split(b'\0', 1)[0].decode('ascii') == name
        step = (0x50 + len(data) + 15) & ~15
        struct.pack_into('<III', h, 0x40, 0x50, len(data), step)
        padding_size = step - 0x50 - len(data)
        padding = old_padding if len(old_padding) == padding_size else bytes(padding_size)
        out.extend(h + data + padding)
    return bytes(out) + tail


def nitro_chunks(raw, magic):
    assert raw[:4] == magic and raw[4:6] == b'\xff\xfe'
    size, offset, count = struct.unpack_from('<IHH', raw, 8)
    assert size == len(raw) and offset == 16
    chunks = []
    for _ in range(count):
        assert offset + 8 <= len(raw)
        size = struct.unpack_from('<I', raw, offset + 4)[0]
        assert size >= 8 and offset + size <= len(raw)
        chunks.append(raw[offset:offset + size])
        offset += size
    assert offset == len(raw)
    return raw[:16], chunks


def pack_nitro(header, chunks):
    h = bytearray(header)
    struct.pack_into('<IHH', h, 8, 16 + sum(map(len, chunks)), 16, len(chunks))
    return bytes(h) + b''.join(chunks)


def cell_bank(raw):
    header, chunks = nitro_chunks(raw, b'RECN')
    c = chunks[0]
    assert c[:4] == b'KBEC'
    count, kind, table_offset, mapping = struct.unpack_from('<HHII', c, 8)
    assert kind == 0 and table_offset == 0x18 and mapping == 2
    table = 8 + table_offset
    end = table + count * 8
    assert end <= len(c)
    cells = [struct.unpack_from('<HHI', c, table + i * 8) for i in range(count)]
    for n, attr, offset in cells:
        assert n > 0 and offset + n * 6 <= len(c) - end
    return header, chunks, cells, c[end:]


def job_cell(slot):
    assert 0 <= slot < CAPACITY
    return 32 + slot if slot < 4 else 40 + slot - 4


def level_cell(slot):
    assert 0 <= slot < CAPACITY
    return 36 + slot if slot < 4 else 43 + slot - 4


def extend_ncer(raw):
    header, chunks, cells, oam = cell_bank(raw)
    assert len(cells) == 40
    c = chunks[0]
    table = 0x20
    new_oam = bytearray(oam)
    added = []
    for template, tile in [(32, 80 + i) for i in range(3)] + [(36, 83 + i) for i in range(3)]:
        n, attr, offset = cells[template]
        assert n == 1
        a0, a1, a2 = struct.unpack_from('<HHH', oam, offset)
        assert (a0, a1) == (0, 0x4000)
        added.append(struct.pack('<HHI', n, attr, len(new_oam)))
        new_oam.extend(struct.pack('<HHH', a0, a1, (a2 & ~0x3ff) | tile))
    expanded = bytearray(c[:table] + c[table:table + 40 * 8] + b''.join(added) + new_oam)
    struct.pack_into('<I', expanded, 4, len(expanded))
    struct.pack_into('<H', expanded, 8, CELL_COUNT)
    chunks[0] = bytes(expanded)
    return pack_nitro(header, chunks)


def extend_ncgr(raw):
    header, chunks = nitro_chunks(raw, b'RGCN')
    assert len(chunks) == 1 and chunks[0][:4] == b'RAHC'
    c = bytearray(chunks[0])
    size, offset = struct.unpack_from('<II', c, 0x18)
    assert size == 80 * 128 and offset == 0x18 and len(c) == 0x20 + size
    # Native uploads replace these blanks with the actual vocation/level.
    c.extend(bytes((TILE_COUNT - 80) * 128))
    struct.pack_into('<I', c, 4, len(c))
    struct.pack_into('<I', c, 0x18, TILE_COUNT * 128)
    return pack_nitro(header, [bytes(c)])


def extend_obj_pac(raw):
    entries, tail = pac_entries(raw)
    assert [n for n, *_ in entries] == ['obj_bt.NCER', 'obj_bt.NCGR', 'obj_bt.NCLR', 'obj_bt.NANR']
    result = []
    for name, header, data, padding in entries:
        if name.endswith('.NCER'):
            data = extend_ncer(data)
        elif name.endswith('.NCGR'):
            data = extend_ncgr(data)
        result.append((name, header, data, padding))
    return pack_pac(result, tail)


def allocation_patches():
    """Three inseparable native descriptor capacity changes (ARM overlay 0)."""
    from build_mod import asm
    specs = [
        (0x02172210, f'mov r1,#{CELL_COUNT * DESCRIPTOR_SIZE}', 'mov r1,#0x640'),
        (0x0217223c, f'cmp r7,#{CELL_COUNT}', 'cmp r7,#40'),
        (0x02172d60, f'mov r1,#{CELL_COUNT}', 'mov r1,#40'),
    ]
    return [('overlay0', at, asm(new, at), asm(old, at)) for at, new, old in specs]
