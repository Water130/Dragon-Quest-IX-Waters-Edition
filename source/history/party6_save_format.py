# Historical Water’s Edition patch source. See README.md in this directory.
"""Dependency-free description/validation of the private six-member format."""
MAGIC=b'DQ9W6SV1'
EXT=0x7000
END=0x74e4

def bank_layout(data,base=0):
    """Return checksum end and additional character offsets for one bank."""
    head=data[base+EXT:base+EXT+8]
    if head!=MAGIC:
        if head[:4]==b'DQ9W':raise ValueError('Unknown Water Mod save extension')
        return 0x6fe4,[]
    count=data[base+EXT+14];valid=data[base+EXT+15];mask=data[base+EXT+16]
    if valid not in (0,1) or mask&~3:raise ValueError('Invalid extended-party header')
    if not valid:
        if count or mask:raise ValueError('Inactive extension contains active characters')
        return END,[]
    order=list(data[base+EXT+8:base+EXT+8+count])
    if not 1<=count<=6 or len(set(order))!=count or any(p not in (0,1,2,3,233,234) for p in order):
        raise ValueError('Invalid extended-party order')
    expected=sum(1<<n for n,p in enumerate((233,234)) if p in order)
    if mask!=expected:raise ValueError('Extended-party mask disagrees with order')
    return END,[base+EXT+0x20+n*0x24c for n in range(2) if mask>>n&1]
