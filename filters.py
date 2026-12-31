"""Small reversible filters. Only chosen inverse functions are shipped."""
import re,struct,array,collections
from pathlib import Path as P

def alpha(b,mode,rev):
    # Rotate the high halfword ahead of the immediate, or group by opcode.
    if mode==1:return b''.join(b[i+3:i+4]+b[i+2:i+3]+b[i:i+2] for i in range(0,len(b),4)) if not rev else b''.join(b[i+2:i+4]+b[i+1:i+2]+b[i:i+1] for i in range(0,len(b),4))
    if mode==2:
        a=bytearray(len(b))
        for k in range(4):a[k::4]=b[3-k::4]
        return a
    a=array.array('H',b); n=len(a)//2
    if not rev:
        hi=a[1::2];lo=[array.array('H') for _ in range(64)]
        for x,y in zip(hi,a[::2]):lo[x>>10].append(y)
        return hi.tobytes()+b''.join(v.tobytes() for v in lo)
    hi=a[:n];counts=collections.Counter(x>>10 for x in hi)
    ix=[];p=n
    for k in range(64):ix.append(p);p+=counts[k]
    out=array.array('H')
    for x in hi:
        k=x>>10;out.append(a[ix[k]]);out.append(x);ix[k]+=1
    return out.tobytes()

def tables(b,mode,rev):
    # Transform runs of tab-delimited code page pairs and retain exact tails.
    if rev:
        size,=struct.unpack_from('<I',b)
        body=b[4:4+size];p=4+size;out=bytearray();i=0
        while p<len(b):
            pos,n=struct.unpack_from('<II',b,p);p+=8
            out+=body[i:pos];i=pos
            x=y=0
            for j in range(n):
                x=(x+b[p+j]+256*b[p+n+j])&65535
                y=(y+b[p+2*n+j]+256*b[p+3*n+j])&65535
                end=body.index(b'\n',i)+1
                out+=b'0x%04X\t0x%04X\t'%(x,y)+body[i:end];i=end
            p+=4*n
        return out+body[i:]
    meta=bytearray();out=bytearray();i=0
    for m in re.finditer(rb'(?:0x[0-9A-F]{4}\t0x[0-9A-F]{4}\t[^\n]*\n){20,}',b):
        out+=b[i:m.start()];i=m.end()
        rows=m[0][:-1].split(b'\n')
        meta+=struct.pack('<II',len(out),len(rows))
        for k in (2,9):
            a=array.array('H');v=0
            for row in rows:
                t=int(row[k:k+4],16);a.append((t-v)&65535);v=t
            r=a.tobytes();meta+=r[::2]+r[1::2]
        for row in rows:out+=row[14:]+b'\n'
    out+=b[i:]
    return struct.pack('<I',len(out))+out+meta

def caps(b,mode,rev):
    if rev:return re.sub(rb'\x00(.)',lambda m:m[1].upper(),b,flags=re.S)
    return re.sub(rb'[A-Z\x00]',lambda m:b'\0'+m[0].lower(),b)

def branch(b,mode,rev):
    # OOffice .text boundaries, only near x86 call and jump operands.
    a=bytearray(b);i=4096
    while i+5<=min(len(b),5287936):
        if a[i] in (232,233) :
            x=int.from_bytes(a[i+1:i+4],'little')
            a[i+1:i+4]=((x+(-i if rev else i))&16777215).to_bytes(3,'little')
            i+=5
        else:i+=1
    return bytes(a)

def lanes(b,mode,rev):
    n=len(b)//mode*mode;a=bytearray(b);m=n//mode
    for i in range(mode):
        if rev:a[i:n:mode]=b[i*m:i*m+m]
        else:a[i*m:i*m+m]=b[i:n:mode]
    return bytes(a)

