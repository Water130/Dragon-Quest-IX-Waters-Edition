# Historical Water’s Edition patch source. See README.md in this directory.
"""Small checked ARM-only linker for generated battle-addon pieces.

Each input piece retains its own PC-relative literal pool. Piece order is
explicit; only absolute internal pointers and immediate ARM branches change.
No compiled Nintendo code is moved by this helper.
"""
import struct

class Linker:
    def __init__(self, base):
        self.base=base;self.parts=[];self.length=0;self.pointers={}

    def add(self,address,data,code=False,offset=None,name='',pointer_offsets=()):
        data=bytes(data)
        assert address%4==0 and len(data)%4==0,(name,hex(address),len(data))
        offset=(self.length+3)&~3 if offset is None else offset
        assert offset>=0 and offset%4==0
        assert all(address+len(data)<=a or address>=a+len(b) for a,b,_,_,_ in self.parts),name
        assert all(offset+len(data)<=o or offset>=o+len(b) for _,b,_,o,_ in self.parts),name
        self.parts.append((address,data,code,offset,name))
        assert all(i%4==0 and 0<=i<=len(data)-4 for i in pointer_offsets)
        self.pointers[address]=set(pointer_offsets)
        self.length=max(self.length,offset+len(data))
        return self.base+offset

    def address(self,value):
        for at,data,code,offset,name in self.parts:
            if at<=value<at+len(data):return self.base+offset+value-at
        return value

    @staticmethod
    def branch_target(word,address):
        delta=word&0xffffff
        if delta&0x800000:delta-=0x1000000
        return address+8+delta*4

    @staticmethod
    def branch(word,address,target):
        delta=target-address-8
        assert delta%4==0 and -0x2000000<=delta<0x2000000,(hex(address),hex(target))
        return word&0xff000000|(delta//4&0xffffff)

    def instruction(self,word,address,new_address=None):
        new_address=self.address(address) if new_address is None else new_address
        if word&0x0e000000==0x0a000000:
            assert word>>28!=15,'BLX immediate requires explicit handling'
            return self.branch(word,new_address,self.address(self.branch_target(word,address)))
        return self.address(word)

    def link(self):
        out=bytearray(self.length)
        for address,data,code,offset,name in self.parts:
            for i in range(0,len(data),4):
                word=struct.unpack_from('<I',data,i)[0]
                # All literal words in generated executable pieces are
                # addresses or small constants, never embedded branch opcodes.
                value=(self.instruction(word,address+i,self.base+offset+i) if code else
                    self.address(word) if i in self.pointers[address] else word)
                struct.pack_into('<I',out,offset+i,value)
        return bytes(out)

    def patch(self,address,new):
        assert len(new)%4==0
        return b''.join(
                struct.pack('<I',self.instruction(struct.unpack_from('<I',new,i)[0],address+i,address+i))
                for i in range(0,len(new),4))


def relocations(first,second,delta):
    """Infer and verify relocation kinds from two independently linked images.

    0: absolute pointer + delta; 1: branch from addon to fixed game address
    - delta/4; 2: branch in a patch table, fixed game to addon + delta/4.
    Offsets and all non-address constants must agree between both builds.
    """
    assert len(first)==len(second) and len(first)%4==0 and delta%4==0
    result=[]
    for i in range(0,len(first),4):
        a=struct.unpack_from('<I',first,i)[0];b=struct.unpack_from('<I',second,i)[0]
        if a==b:continue
        if (a+delta)&0xffffffff==b:kind=0
        else:
            assert a>>24==b>>24 and a&0x0e000000==0x0a000000,(hex(i),hex(a),hex(b))
            step=((b-a)&0xffffff)
            if step==(-delta//4)&0xffffff:kind=1
            else:
                assert step==(delta//4)&0xffffff,(hex(i),hex(a),hex(b))
                kind=2
        result.append((i,kind))
    return result


def relocate(data,entries,delta):
    out=bytearray(data)
    for offset,kind in entries:
        word=struct.unpack_from('<I',out,offset)[0]
        if kind==0:word=(word+delta)&0xffffffff
        else:word=word&0xff000000|((word&0xffffff)+(-delta//4 if kind==1 else delta//4))&0xffffff
        struct.pack_into('<I',out,offset,word)
    return bytes(out)
