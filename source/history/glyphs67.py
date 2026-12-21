# Historical Water’s Edition patch source. See README.md in this directory.
"""Hand-drawn spell symbols in the existing 4bpp text palette. No palette writes."""
import struct
# White F, light blue 7, green 5, orange B, red 9, purple C, gold D.
# Each character describes one native pixel of a nine-pixel symbol.
SPELLS={
'flame': '....9..../....B9.../...9DB.../.9.BDB.9./.B9DDBB9./.BDDFDB9./.9DFFDB9./..9BDD9../...9B9...',
'ice': '....7..../.F..F..F./..77F77../...7F7.../7FFFFFFF7/...7F7.../..77F77../.F..F..F./....7....',
'bolt': '....DDD../...DFD.../..DFD..../.DFD...../.DDFFFFD./.....DFD./....DFD../...DD..../..D......',
'wind': '....555../..55FFF5./.5F....F5/.....55F5/.555FFF5./5FFF555../5F..F5.../.5FF5..../..55.....',
'bang': '....B..../.9..D..B./..BDFDB../..DFFFD../BDFFFFFDB/..DFFFD../..BDFDB../.B..D..9./....B....',
'death': '...CCC.../..CFFFC../.CFFFFFC./.CF11F1C./.C11FF1C./..CFFFCC./...FCF.../...C.C.../.........',
'burst': '....C..../.C..F..C./..CDDDC../..DFFFD../CFDFFFDFC/..DFFFD../..CDDDC../.C..F..C./....C....',
'heal': '........./...555.../...5F5.../.555F555./.5FFFFF5./.555F555./...5F5.../...555.../.........',
'cure': '......5F./....55F5./...5FF55./..5FF555./..FF555../.5F555.../.F5....../.5......./.........',
'rise': '....D..../..DDFDD../F...D...F/FF..D..FF/.FF.D.FF./..FFDF.../....F..../...DFD.../....D....',
'guard': '...777.../.77FFF77./.7F77777./.7F77FF7./.7F77FF7./..777F7../..77777../...777.../....7....',
'break': '...999.../.99FFF99./.9F..999./.9F.9999./.99...99./..999.9../..99.99../...99..../....9....',
'up': '....5..../...5F5.../..5FFF5../.5FFFFF5./...5F5.../...5F5.../...5F5.../...555.../.........',
'down': '........./...999.../...9F9.../...9F9.../...9F9.../.9FFFFF9./..9FFF9../...9F9.../....9....',
'power': '......FF./.....F7F./....F77../...F77.../.DFF7..../..DD...../..B.D..../.B...D.../D........',
'confuse': '...CCC.../.CCFFFCC./.CF...FC./.C..C.FC./...CFFC../...CC..../........./...FF..../...CC....',
'sleep': '...CCCC../....F.C../.FFF.F.../...FCC.../..F....../.FFF..77./.......F./......77./.........',
'mirror': '....F..../...7F7.../..7FC77../.7FC77C7./7FC77C7F7/.7C7C7F7./..77CF7../...7F7.../....F....',
'ward': '....7..../...7F7.../.77FFF77./.7FCCCF7./.7FC7CF7./..7CCC7../..7FFF7../...7F7.../....7....',
'seal': '...999.../..9...9../.99...99./.9.9..F9./.9..9.F9./.9...9F9./.99...99./..9..99../...999...',
'eye': '........./........./..CCCCC../.CFCCCFC./CFF7F7FFC/.CF777FC./..CCCCC../........./.........',
'wing': '......FF./....FF7F./...F77F../..F7FF.../.F7F77.../.7F7F..../.F77...../.7......./.........',
'evac': '...DDDDD./...DB..D./...DB..D./.7.DBF.D./7FFFBB.D./.7.DB..D./...DB..D./...DDDDD./.........',
'safe': '....555../...5FF55./...5F555./...55555./...5555../....55.../...555.../....55.../.........',
'clock': '...DDD.../..DFFFD../.DF7FFFD./.DF7FFFD./.DFF77FD./.DFFFFFD./..DFFFD../...DDD.../.........'}
GROUPS={**{i:t for j,t in enumerate(('flame','ice','bolt','wind','bang')) for i in range(63+4*j,67+4*j)},
  **dict.fromkeys(range(83,86),'death'),86:'burst',87:'burst',88:'wind',
  **dict.fromkeys(range(89,95),'heal'),**dict.fromkeys(range(95,98),'cure'),
  **dict.fromkeys(range(98,101),'rise'),101:'guard',102:'guard',103:'break',104:'break',
  105:'up',106:'up',107:'down',108:'down',109:'power',110:'down',111:'confuse',112:'confuse',
  113:'sleep',114:'sleep',115:'mirror',116:'ward',117:'ward',118:'seal',119:'eye',120:'ward',
  121:'ward',122:'break',123:'wing',125:'clock',126:'evac',127:'safe'}
def pack(pixels):
    assert len(pixels)==100
    return bytes(x|(y<<4) for x,y in zip(pixels[::2],pixels[1::2]))
def shrink(tile,pixel,colors):
    result=[]
    for y in range(10):
        for x in range(10):
            # Overlap in fifths of a pixel. A thin staff must survive even
            # when its centre sits exactly on a sampling boundary.
            parts={}
            for yy in range(y*6//5,(y*6+10)//5):
                for xx in range(x*6//5,(x*6+10)//5):
                    shade=pixel(tile,xx,yy)
                    if shade<2:continue
                    area=(min(x*6+6,xx*5+5)-max(x*6,xx*5))*(min(y*6+6,yy*5+5)-max(y*6,yy*5))
                    parts[shade]=parts.get(shade,0)+area
            result.append(colors[max(parts,key=parts.get)] if sum(parts.values())>=12 else 0)
    return pack(result)

def icons():
    from party6_vocation_icon_colours import resources,pixel
    data=resources()[1]
    # Use the same colored 12px source as the party menus. Shrink once to
    # ten pixels to keep narrow details that the 9px version loses.
    result=bytearray()
    for j in range(1,13):
        tile=data[j*128:(j+1)*128]
        colors=[0,0,2,4,8,15,4,11,11,11,13,15,7,7,5,12]
        if j==6:colors[9:12]=[9,12,15]
        result.extend(shrink(tile,pixel,colors))
    for k,s in SPELLS.items():
        rows=s.split('/')
        assert len(rows)==9 and all(len(r)==9 for r in rows),k
        result.extend(pack([int(rows[y][x],16) if x<9 and y<9 and rows[y][x]!='.' else 0 for y in range(10)for x in range(10)]))
    return bytes(result)
