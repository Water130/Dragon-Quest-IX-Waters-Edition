# Historical Water’s Edition patch source. See README.md in this directory.
"""Approved offensive magic progression: Priest/Paladin = floor(90% Sage).

Only level-table magical-might values are changed. Healing, XP, skill points
and every other stat are copied exactly from the currently installed mod.
"""
import struct
from inspect_rom import tagged
def compare_loading(before,after):
    """Existing saves recalculate base might; all other packed data is exact."""
    import json,hashlib
    from build_mod import ROOT
    from party6_progression_evidence import packed
    sage=[r['values'][6] for r in json.loads((ROOT/'analysis/tables.json').read_text())['level10']['records'] if r['tag']==102]
    old,new=packed(before),packed(after)
    assert before['order']==after['order']
    for physical,raw in old.items():
        expected=bytearray(raw);m=before['members'][physical]
        if m['vocation'] in (2,9):
            value=struct.unpack_from('<H',expected,0x154)[0]+sage[m['level']-1]*9//10
            struct.pack_into('<H',expected,0x154,value)
        assert bytes(expected)==new[physical],(physical,[(hex(i),a,b) for i,(a,b) in enumerate(zip(expected,new[physical])) if a!=b])
    for key in ('gold','bag','guest_present','guest_type'):assert before[key]==after[key]
    return {p:hashlib.sha256(v).hexdigest() for p,v in new.items()}

def apply(rom):
    sage=tagged(rom.getFileByName('data/prm/level10.bin'))
    mage=tagged(rom.getFileByName('data/prm/level3.bin'))
    sages=[r for r in sage['records'] if r['tag']==102]
    mages=[r for r in mage['records'] if r['tag']==102]
    assert len(sages)==len(mages)==99
    rows=[]
    for vocation in (2,9):
        path=f'data/prm/level{vocation}.bin';old=rom.getFileByName(path);new=bytearray(old)
        levels=[r for r in tagged(old)['records'] if r['tag']==102]
        assert len(levels)==99
        for i,(r,s,m) in enumerate(zip(levels,sages,mages),1):
            value=s['values'][6]*9//10
            assert r['values'][6]==0 and 0<value<s['values'][6]<=m['values'][6]
            # 3-byte record header + 3-byte type bitmap, aligned to 4.
            offset=(r['offset']+6+3)&~3;offset+=6*4
            assert struct.unpack_from('<I',old,offset)[0]==r['values'][6]
            struct.pack_into('<I',new,offset,value)
            rows.append(dict(vocation=vocation,level=i,might=value,sage=s['values'][6],mage=m['values'][6]))
        decoded=tagged(new)
        for a,b in zip(tagged(old)['records'],decoded['records']):
            wanted=list(a['values'])
            if a['tag']==102:wanted[6]=sages[(a['offset']-32)//52]['values'][6]*9//10
            assert b['values']==wanted
        rom.setFileByName(path,bytes(new))
    return dict(numerator=9,denominator=10,rounding='floor',vocations=[2,9],
                healing_unchanged=True,other_stats_unchanged=True,rows=rows)
