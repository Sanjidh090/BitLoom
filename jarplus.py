from pathlib import Path as P
import struct,tarfile,zipfile,io,zlib,subprocess as sp,collections
def entries():
 with tarfile.open('mozilla') as f:
  for t in f:
   if not t.isfile():continue
   b=f.extractfile(t).read()
   if b[:4]!=b'PK\x03\x04':continue
   z=zipfile.ZipFile(io.BytesIO(b))
   for e in z.infolist():
    if e.compress_type!=8:continue
    i=e.header_offset
    k=i+30+sum(struct.unpack_from('<HH',b,i+26))
    q=b[k:k+e.compress_size];raw=z.read(e)
    obj=zlib.compressobj(6,8,-15)
    if obj.compress(raw)+obj.flush()!=q:yield t.offset_data+k,q,raw
def undo(b):
 import jar
 count,s=struct.unpack_from('<II',b)
 pos=8+count*8
 raw=jar.dec(b[pos:pos+s]);rest=b[pos+s:]
 out=bytearray();p=0
 for i,n in struct.iter_unpack('<II',b[8:pos]):
  gap=i-len(out);out+=rest[:gap];rest=rest[gap:]
  out+=sp.check_output(['./zipper'],input=raw[p:p+n]);p+=n
 return out+rest
def encode(b):
 import jar
 chunks=[];p=4;end=4+struct.unpack_from('<I',b)[0]
 while p<end:
  o,s,n,i,k=struct.unpack_from('<IIIBB',b,p);p+=14+k
  chunks.append((o,s))
 chunks.sort();offset=end;j=0;prev=0
 meta=bytearray();data=bytearray();rest=bytearray()
 for off,q,raw in sorted(entries()):
  while j<len(chunks) and chunks[j][0]<off:offset-=chunks[j][1];j+=1
  idx=off+offset
  assert b[idx:idx+len(q)]==q
  meta+=struct.pack('<II',idx,len(raw));data+=raw;rest+=b[prev:idx];prev=idx+len(q)
 rest+=b[prev:]
 coded=jar.enc(bytes(data))
 print('entries',len(meta)//8,'extracted',len(b)-len(rest),'plain',len(data),'GIF',len(coded))
 return struct.pack('<II',len(meta)//8,len(coded))+meta+coded+rest
if __name__=='__main__':
 b=P('mrest').read_bytes();x=encode(b)
 assert undo(x)==b
 P('expanded').write_bytes(x);print('exact',len(x))
