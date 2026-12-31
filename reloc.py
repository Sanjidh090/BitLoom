"""Predict PE relocation records from pointer-shaped words, storing an exact exception map."""
from pathlib import Path as P
import struct,re,collections
from filters import branch
def rebuild(body,flags):
    pages=collections.defaultdict(list)
    for j,m in enumerate(re.finditer(b'\x1e',body)):
        p=m.start()-3
        if p>=0 and body[p+2]<96 and not next(flags):pages[p//4096].append(12288+(p%4096))
    out=bytearray(body)
    for page,arr in pages.items():
        if len(arr)%2:arr.append(0)
        out+=struct.pack('<II%dH'%len(arr),page*4096,8+2*len(arr),*arr)
    return bytes(out).ljust(6152192,b'\0')
def decode(b):
    return rebuild(branch(b[:5914624],1,True),iter(b[5914624:]))
def encode(b):
    off=5914624;real=set()
    while off+8<=len(b):
        p,s=struct.unpack_from('<II',b,off)
        if s<8 or s%2 or off+s>len(b):break
        for x, in struct.iter_unpack('<H',b[off+8:off+s]):
            if x:real.add(p+(x&4095))
        off+=s
    data=b[:5914624]
    flags=bytes(m.start()-3 not in real for m in re.finditer(b'\x1e',data) if m.start()>=3 and data[m.start()-1]<96)
    result=branch(data,1,False)+flags
    assert decode(result)==b
    print('real',len(real),'exceptions',sum(flags),'length',len(result),flush=True)
    return result
if __name__=='__main__':P('office.rel').write_bytes(encode(P('ooffice').read_bytes()))
