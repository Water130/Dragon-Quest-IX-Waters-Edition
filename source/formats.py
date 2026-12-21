"""Read the specific NDS, GPC2 and parameter layouts used by this mod."""
import struct
import zlib

import ndspy.code
import ndspy.fnt


def fetch(file, offset, size):
    file.seek(offset)
    data = file.read(size)
    if len(data) != size:
        raise ValueError(f"Short read at {offset:#x}")
    return data


class Reader:
    def __init__(self, file):
        self.file = file
        self.head = fetch(file, 0, 0x200)
        names, length, table, size = struct.unpack_from("<4I", self.head, 0x40)
        self.fs = ndspy.fnt.load(fetch(file, names, length))
        self.spans = list(struct.iter_unpack("<II", fetch(file, table, size)))

    def getFileByName(self, name):
        start, end = self.spans[self.fs.idOf(name)]
        return fetch(self.file, start, end - start)

    def locate(self, address, length):
        offset, _, base, size = struct.unpack_from("<4I", self.head, 0x20)
        data = fetch(self.file, offset, size)
        segment, = (s for s in ndspy.code.MainCodeFile(data, base).sections
                    if s.ramAddress <= address and
                    address + length <= s.ramAddress + len(s.data))
        assert data.count(segment.data) == 1
        return offset + data.index(segment.data) + address - segment.ramAddress


def tagged(data):
    n,offset,count,strings=struct.unpack_from('<IIII',data,0)
    # Header's exact string-section location is logged for format checking.
    rows=[];p=16
    while p<offset:
        if data[p:p+4]==b'\xff'*4:
            p+=4
            continue
        start=p;tag,argc=struct.unpack_from('<HB',data,p)
        types=data[p+3:p+3+(argc*2+7)//8]
        p=(p+3+len(types)+3)&~3
        values=list(struct.unpack_from('<'+'I'*argc,data,p));p+=argc*4
        rows.append(dict(offset=start,tag=tag,types=types.hex(),values=values))
    assert p==offset,(p,offset)
    assert len(rows)==n,(len(rows),n)
    return dict(header=[n,offset,count,strings],records=rows)

def u32(b,p=0):return struct.unpack_from('<I',b,p)[0]
def decode(b,size,codec):
    assert 0<=size<10_000_000
    o=bytearray();p=0
    if codec==0:return b[:size]
    if codec==1:
        while len(o)<size:
            flags=b[p];p+=1
            for bit in range(7,-1,-1):
                if len(o)>=size:break
                if flags&(1<<bit):
                    a,c=b[p:p+2];p+=2;n=(a>>4)+3;d=((a&15)<<8|c)+1
                    assert 0<d<=len(o) and len(o)+n<=size
                    for _ in range(n):o.append(o[-d])
                else:o.append(b[p]);p+=1
    elif codec==4:
        while len(o)<size:
            f=b[p];p+=1;n=(f&127)+(3 if f&128 else 1)
            if f&128:o.extend([b[p]]*n);p+=1
            else:o.extend(b[p:p+n]);p+=n
    elif codec in (2,3):
        p=(b[0]+1)*2;node=1;symbols=[]
        need=size*(2 if codec==2 else 1)
        while len(symbols)<need:
            word=u32(b,p);p+=4
            for bit in range(31,-1,-1):
                v=(word>>bit)&1;n=b[node];child=(node&~1)+((n&63)+1)*2+v
                assert child<(b[0]+1)*2
                if n&(0x80>>v):
                    symbols.append(b[child]);node=1
                    if len(symbols)==need:break
                else:node=child
        if codec==2:
            assert all(x<16 for x in symbols)
            o=bytearray(symbols[i]|symbols[i+1]<<4 for i in range(0,need,2))
        else:o=bytearray(symbols)
    else:raise ValueError(codec)
    assert len(o)==size,(codec,len(o),size)
    return bytes(o)
def region(b):
    h=u32(b);return decode(b[4:],h>>3,h&7)
def archive(b):
    assert b[:4]==b'GPC2'
    n=struct.unpack_from('<H',b,4)[0]&4095
    no,do,ns=struct.unpack_from('<HHH',b,8);no*=4;do*=4
    assert ns==3*n
    names=region(b[no:do]);valid=[]
    for codec in ([0] if no-24==n*12 else [1,2,3]):
        try:
            index=decode(b[24:no],12*n,codec);entries=[];last=-1
            for i in range(n):
                crc,a,c=struct.unpack_from('<III',index,12*i)
                off=(a>>24)|((c>>24)<<8);end=names.index(0,off)
                name=names[off:end].decode('ascii')
                assert zlib.crc32(name.encode())==crc and crc>last
                last=crc;start=do+(a&0xffffff)*4;length=c&0xffffff
                assert start>=do and start+length<=len(b)
                raw=b[start:start+length]
                data=raw if u32(b,16)&(1<<28) else region(raw)
                entries.append((name,data))
            valid.append((codec,entries))
        except (AssertionError,ValueError,IndexError,struct.error):pass
    assert len(valid)==1,[(c,len(e)) for c,e in valid]
    return valid[0]

LANGS=('fr','en','de','it','es')
# Indexed by skill tree, not vocation ID. Each tuple is (panel, threshold, action, previous MP).
SIG={15:(44,8,146,4),16:(77,8,208,0),17:(102,8,156,5),18:(143,4,160,6),
     19:(155,10,165,3),20:(165,4,167,2),21:(199,10,172,1),22:(220,4,177,4),
     23:(231,4,476,6),24:(254,10,215,3),25:(265,10,477,0),26:(277,4,198,2)}

def parts(path):
    with path.open('rb') as f:
        f.seek(32)
        off,_,ram,size=struct.unpack('<4I',f.read(16))
        f.seek(off)
        arm=f.read(size)
        f.seek(0x40)
        s,l,t,n=struct.unpack('<4I',f.read(16))
        f.seek(s)
        files=ndspy.fnt.load(f.read(l))
        entries={}
        for name in ('skilltable.bin','actdt_a.gp2','actdt_b.gp2'):
            i=files.idOf('data/prm/'+name)
            assert i is not None and 8*i<n
            f.seek(t+8*i)
            start,stop=struct.unpack('<II',f.read(8))
            f.seek(start)
            entries[name]=(start,f.read(stop-start))
    return off,arm,ndspy.code.MainCodeFile(arm,ram),entries

def rows(entries):
    for half in 'ab':
        start,buf=entries['actdt_'+half+'.gp2']
        files=dict(archive(buf)[1])
        for lang in LANGS:
            raw=files[f'actdt_{half}_{lang}.nat']
            p=buf.find(raw)
            assert p>=0 and buf.count(raw)==1
            for i in range(struct.unpack_from('<I',raw)[0]&4095):
                pos=4+60*i
                record=raw[pos:pos+60]
                aid=struct.unpack_from('<I',record,4)[0]&4095
                yield lang,aid,start+p+pos,record
