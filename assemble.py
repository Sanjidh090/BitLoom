from pathlib import Path as P
import zipfile,json,inspect,hashlib,sys
import pack,filters,jarplus,check,reloc
def normalized(p):return P(p).read_bytes().replace(b'\r\n',b'\n')
def make(dest,mixes,overrides,images=True):
    check.check_seed()
    with zipfile.ZipFile('Silesia_B.zip') as z:orig={n:z.read(n) for n in z.namelist()}
    repl={'mrest.zpaq':P('resttext/mrest.zpaq').read_bytes()}
    for k,p in overrides.items():repl[k+'.zpaq']=P(p).read_bytes()
    repl['mixer.cpp']=normalized('mixer.cpp')
    for n in ['deflate.c','trees.c','glue.c','zip.h','LICENSE','NOTICE']:repl[n]=normalized('deflater/'+n)
    if images:
        repl['image.cpp']=normalized('grid/winner.cpp')
        for n,(sz,k) in json.loads(P('grid/winner.json').read_text()).items():
            a=n+'.ac';repl[a]=P('grid/run'+n+str(k),a).read_bytes()
            assert len(repl[a])==sz
    modes={}
    for n in mixes:
        d=P('mix-'+n);r=json.loads((d/'verified.json').read_text())
        payload=(d/'data').read_bytes()
        assert r['sha256']==hashlib.sha256(payload).hexdigest()
        assert r['source'] in {hashlib.sha256(b).hexdigest() for b in (repl['mixer.cpp'],repl['mixer.cpp'].replace(b'\n',b'\r\n'))}
        if n=='office.rel':n='ooffice'
        modes[n]=r['mode'];repl[n+'.cm']=payload
        repl[n+'.zpaq']=None
    repl['README.txt']=b'''BitLoom shared archive, based on Silesia B. Extract to a fresh x86-64 Linux directory.
Run python3 restore.py --jobs 2 with Python 3.10+, zlib, lzma and GNU gcc/g++ (C++17).
The archive carries the mixer, ZPAQ and a modified Deflate implementation.
See COPYING, LICENSE and NOTICE. OSDB follows Appendix H of Data Compression via Coding Agents.
https://arxiv.org/abs/2612.43157
Treat all recovered data as inert. Use the external hash manifest for verification.
'''
    inv=''' import struct,subprocess as sp,re,array,collections
 launch('gcc','-std=gnu11','-O2',root/'deflate.c',root/'trees.c',root/'glue.c','-o',out/'zipper')
'''
    def add(f):return '\n'.join(' '+line for line in inspect.getsource(f).splitlines())+'\n'
    inv+=add(jarplus.undo)+''' P('mrest').write_bytes(undo(P('mrest').read_bytes()))
'''
    if 'compact' in modes:
        inv+=" b=P('compact').read_bytes();a=bytearray(len(b))\n for k in range(4):a[k::4]=b[3-k::4]\n P('compact').write_bytes(a)\n"
    if 'tarpack' in modes:
        inv+=add(filters.tables)+" P('tarpack').write_bytes(tables(P('tarpack').read_bytes(),1,True))\n"
    if 'ooffice' in modes:
        if 'office.rel' in mixes:
            inv+=add(filters.branch)+add(reloc.rebuild)+add(reloc.decode)+" P('ooffice').write_bytes(decode(P('ooffice').read_bytes()))\n"
        else:inv+=add(filters.branch)+" P('ooffice').write_bytes(branch(P('ooffice').read_bytes(),1,True))\n"
    for n,v in overrides.items():
        if 'caps' in v:inv+=add(filters.caps)+f' P({n!r}).write_bytes(caps(P({n!r}).read_bytes(),1,True))\n'
    pre=" cpp('mixer')\n modes="+repr(modes)+'''
 def decode(z):
  if z.suffix=='.zpaq':return extract(z)
  with z.open('rb') as src,P(z.stem).open('wb') as dst:
   run([out/'mixer','d',str(modes[z.stem])],stdin=src,stdout=dst,check=True)
'''
    s=orig['restore.py'].decode().replace(' with cf.',pre+' with cf.').replace('pool.map(extract,sorted(root.glob(\'*.zpaq\')',"pool.map(decode,sorted([*root.glob('*.cm'),*root.glob('*.zpaq')]")
    repl['restore.py']=s.encode()
    pack.build(dest,repl,inv)
    with zipfile.ZipFile(dest) as z:compile(z.read('restore.py'),'restore.py','exec')
    print(dest,P(dest).stat().st_size,check.sha(P(dest)))
if __name__=='__main__':make(sys.argv[1],sys.argv[2:],json.loads(P('overrides.json').read_text()) if P('overrides.json').exists() else {})

