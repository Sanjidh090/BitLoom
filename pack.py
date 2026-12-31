from pathlib import Path as P
import zipfile as Z, lzma, zlib, re, struct,json
CPP=b"""#include "libzpaq.h"
#include <cstdio>
#include <cstdlib>
void libzpaq::error(const char* s){fprintf(stderr,"%s",s);exit(1);}
struct In:libzpaq::Reader{int get(){return getchar();}};
struct Out:libzpaq::Writer{void put(int c){putchar(c);}};
int main(){In i;Out o;libzpaq::decompress(&i,&o);}
"""
CODE='''
 import struct
 def extract(z):
  from subprocess import check_output
  x=z.read_bytes()
  j=x.rindex(x[:16])
  def dec(v):return check_output([out/'zpaq'],input=v)
  b=dec(x[:j]);i=dec(x[j:])
  u=lambda k:struct.unpack_from('<I',i,k)[0]
  q=i.index(0,8)+1;q+=4+u(q)
  seq=struct.unpack_from('<%dI'%u(q),i,q+4)
  n,=struct.unpack_from('<I',b,len(b)-4)
  sizes=struct.unpack_from('<%dI'%n,b,len(b)-8-4*n)
  p=0;parts=[]
  for s in sizes:parts.append(b[p:p+s]);p+=s
  assert p==len(b)-8-4*n
  (out/z.stem).write_bytes(b''.join(parts[i-1] for i in seq))
''' 
def trim(d):
 loc=[m.start() for m in re.finditer(re.escape(d[:16]),d)]
 assert len(loc)==4
 a,b,c,e=loc
 return d[b:c]+d[e:]
def build(dest,changes={},inverse=''):
 with Z.ZipFile('Silesia_B.zip') as z: data={n:z.read(n) for n in z.namelist()}
 data.update(changes)
 data={n:b for n,b in data.items() if b is not None}
 for name,v in list(data.items()):
  if name.endswith('.zpaq'):
   data[name]=trim(v)
 data['zpaq.cpp']=CPP
 s=data['restore.py'].decode()
 s=s[:s.index(' def extract')]+CODE+s[s.index(' with cf.') if " cpp('mixer')" not in s else s.index(" cpp('mixer')"):]
 s=s.replace(' for ext in',inverse+'\n for ext in')
 data['restore.py']=s.encode()
 with Z.ZipFile(dest,'x') as z:
  for n,b in sorted(data.items()):
   m=Z.ZIP_STORED
   if len(zlib.compress(b,9))<len(b):m=Z.ZIP_DEFLATED
   if n.endswith(('.cpp','.h','.c')) and len(lzma.compress(b))+16<len(zlib.compress(b,9)):m=Z.ZIP_LZMA
   z.writestr(Z.ZipInfo(n),b,compress_type=m,compresslevel=9)
if __name__=='__main__':build('C.zip')
