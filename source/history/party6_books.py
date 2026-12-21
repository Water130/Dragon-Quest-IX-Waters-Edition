# Historical Water’s Edition patch source. See README.md in this directory.
"""V57 field markers. Books are matched by native (map ID, shelf ID)."""
import struct
import ndspy.narc
import ndspy.lz10
from extract_skill_text import archive
from party6_indoor_quests import parse_cfgbin


def shelves(rom):
    maps = {v[0]:v[4] for k,_,v in parse_cfgbin(rom.getFileByName('data/map/maplist9.bin')) if k == 103}
    books = {}
    for ch in 'CDHMRSX':
        members = dict(archive(rom.getFileByName('data/scenario/htana'+ch+'.gp2'))[1])
        def table(lang):
            return {(v[0],v[1]):tuple(v[7:]) for k,_,v in parse_cfgbin(members[f'htana{ch}_{lang}.bin'])
                    if k==102 and v[2]==1 and len(v)>7}
        assert table('fr') == table('en')
        books.update(table('fr'))
    assert len(books)==58
    records=[]
    for mid in sorted({k[0] for k in books}):
        code=maps[mid]
        asset=code.lower() if code=='M03M05' else code
        n=ndspy.narc.NARC(rom.getFileByName('data/map/'+asset+'.ambl'))
        found={}
        for name in n.filenames.files:
            if not name.endswith('.bmbl'):continue
            b=n.getFileByName(name)
            for k,_,v in parse_cfgbin(ndspy.lz10.decompress(b) if b[0]==16 else b):
                if k==115: point=v
                if k==116 and point[0]==8:
                    found[v[0]]=tuple(round(f*4096) for f in point[1:4])
        for (m,key),recipes in books.items():
            if m==mid:
                assert key in found,(m,key)
                records.append(dict(map=m,code=code,shelf=key,point=found[key],recipes=recipes))
    assert len(records)==len(books)
    packed=b''.join(struct.pack('<HH3i',e['map'],e['shelf'],*e['point']) for e in records)
    return packed+bytes(16),records


def badge(grid):
    # Keep the original blue exclamation mark intact. The small red R uses
    # palette slot 15, previously unused by all three pixel grids.
    g=[row[:] for row in grid]
    stamp=['#######','#RRRRR#','#RR#RR#','#RR#RR#','#RRRR##','#RRRR#.', '#RR#RR#','#RR#RR#','###.###'] if len(grid)==24 else [
        '#####','#RRR#','#R#R#','#RRR#','#RR##','#R#R#','#####']
    for y,row in enumerate(stamp):
        for x,c in enumerate(row):
            if c!='.':g[y][len(g)-len(row)+x]=15 if c=='R' else 1
    return g


def scroll():
    # Folded recipe parchment with a red wax seal and a blue ink title.
    art=[
        '...##############...',
        '..#WWWWWWWWWWWWW#..',
        '.#W###########W##..',
        '.#W#WWWWWWWWW#W#...',
        '..##WW44444WW#W#...',
        '...#WWWWWWWWW#W#...',
        '...#WW#####WW#W#...',
        '...#WWWWWWWWW#W#...',
        '...#WW###WWWW#W#...',
        '...#WWWWWW###W#....',
        '...#WW###WRRR##....',
        '...#WWWWW#RWRR#....',
        '..########RRRR#....',
        '.#WWWWWWW#RRR#.....',
        '.#W######R#R##.....',
        '..#######R#RR#.....',
        '.........#..##.....']
    g=[[0]*24 for _ in range(24)]
    for y,row in enumerate(art):
        for x,c in enumerate(row):g[3+y][2+x]={'.':0,'#':1,'W':2,'4':4,'R':15}[c]
    return g
