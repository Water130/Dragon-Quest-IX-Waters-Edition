# Historical Water’s Edition patch source. See README.md in this directory.
"""Nintendo DS LZ10 body encoder for the GPC2 regions used by DQIX."""
from collections import defaultdict,deque
import struct
from extract_skill_text import decode

def encode(raw):
    # At every source position, find the longest legal match. All shorter
    # lengths down to three can use the same distance. No distance-one copy.
    n=len(raw)
    seen=defaultdict(deque)
    spans=bytearray(n)
    disp=[0]*n
    for i in range(n-2):
        ps=seen[raw[i:i+3]]
        while ps and i-ps[0]>4096:ps.popleft()
        limit=min(18,n-i)
        best=2
        for p in reversed(ps):
            if i-p<2:continue
            if raw[p+best]!=raw[i+best]:continue
            k=3
            while k<limit and raw[i+k]==raw[p+k]:k+=1
            if k>best:
                best=k
                spans[i]=best
                disp[i]=i-p-1
                if k==limit:break
        ps.append(i)
    # Exact suffix cost for each bit in the flags byte.
    cost=[[0]*(n+1) for _ in range(8)]
    step=[bytearray(n) for _ in range(8)]
    for i in range(n-1,-1,-1):
        m=spans[i]
        for j in range(8):
            c=cost[(j+1)&7]
            price=c[i+1]+1
            if m and c[i+m]+2<=price:
                # The cost of the same stream starting one byte later can
                # occasionally increase (a 3-byte copy becomes two literals).
                # Check all prefixes including any that beat the longest one.
                best=min(c[i+3:i+m+1])
                price=2+best
                for run in range(m,2,-1):
                    if c[i+run]==best:break
                step[j][i]=run
            elif m>3:
                best=min(c[i+3:i+m])
                if best+2<price:
                    price=best+2
                    step[j][i]=c.index(best,i+3,i+m)-i
            cost[j][i]=price+(j==0)
    out=bytearray(struct.pack('<I',n*8+1))
    i=0
    while i<n:
        idx=len(out)
        out.append(0)
        for j in range(8):
            if i==n:break
            run=step[j][i]
            if run:
                out[idx]|=128>>j
                out.extend(struct.pack('>H',(run-3)*4096+disp[i]))
                i+=run
            else:
                out.append(raw[i])
                i+=1
    assert len(out)==cost[0][0]+4 and decode(out[4:],n,1)==raw
    return bytes(out)
