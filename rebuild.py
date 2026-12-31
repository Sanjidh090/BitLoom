"""Rebuild a published BitLoom recipe from an extracted handoff kit, with restartable stages."""
from pathlib import Path as P
import os,sys,shutil,subprocess as sp,hashlib,zipfile,json,re,fcntl
import check,assemble
def run(*args,cwd='.'):
    print('+',*args,flush=True);sp.run(args,cwd=cwd,check=True)
def valid(path,h):
    return path.is_file() and check.sha(path)==h
def main(recipe):
    f=open('rebuild.lock','a');fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
    check.check_seed()
    py=sys.executable
    if not P('baseline').exists():run(py,'check.py','--work','baseline','--jobs',os.getenv('WORKERS','2'))
    check.check_files(P('baseline/decoded'))
    cache=P('cache');cache.mkdir(exist_ok=True)
    names=recipe['mixes']
    for n in dict.fromkeys(['mrest',*names,*recipe.get('zpaq',{})]):
        run(py,'streams.py','ooffice' if n=='office.rel' else n)
    shutil.copy('baseline/decoded/mozilla',cache)
    for p in ['jar.py','tarx.py']:shutil.copy(P('baseline')/p,cache)
    for p in ['jarplus.py','filters.py','mix.py']:shutil.copy(p,cache)
    run('gcc','-std=gnu11','-O2','deflater/deflate.c','deflater/trees.c','deflater/glue.c','-o','cache/zipper')
    run(py,'jarplus.py',cwd=cache)
    if 'office.rel' in names:
        shutil.copy('reloc.py',cache)
        run(py,'reloc.py',cwd=cache)
    shutil.copy('mixer.cpp','cache/loom.cpp')
    run('g++','-O3','-std=c++17','-march=native','-ffp-contract=off','loom.cpp','-o','loom',cwd=cache)
    pending=[]
    for n in names:
        out=cache/('mix-'+n)
        if not ((out/'verified.json').exists() and valid(out/'data',names[n])):pending.append(n)
    if pending:run(py,'mix.py',*pending,cwd=cache)
    for n,h in names.items():
        out=cache/('mix-'+n)
        if not valid(out/'data',h):raise ValueError('payload mismatch '+n)
        dest=P('mix-'+n)
        if not dest.exists():dest.symlink_to(out,target_is_directory=True)
    archive=P('resttext/mrest.zpaq')
    if not valid(archive,recipe['rest']):
        d=P('resttext');d.mkdir(exist_ok=True)
        source=d/'mrest';shutil.copyfile('cache/expanded',source)
        source.chmod(0o644);os.utime(source,(1700000000,1700000000))
        if archive.exists():raise ValueError('Use a clean resttext directory')
        run('../cache/zpaq','a','mrest.zpaq','mrest','-m'+json.loads(P('methods.json').read_text())['seed']['webster.words'],'-t1',cwd=d)
        b=archive.read_bytes()
        b,k=re.subn(rb'jDC\d{14}(?=[cdhi]\d{10})',b'jDC'+recipe['rest_stamp'].encode(),b)
        assert k==4
        archive.write_bytes(b)
        if not valid(archive,recipe['rest']):raise ValueError('JAR stream mismatch')
    if not P('grid/winner.json').exists():
        P('grid').mkdir(exist_ok=True)
        if not P('d').exists():P('d').symlink_to('baseline/decoded',target_is_directory=True)
        for p in ['image.cpp','mr.par','x-ray.par']:shutil.copy(P('baseline')/p,'grid')
        run(py,'../images.py',cwd='grid')
    overrides={}
    for n,spec in recipe.get('zpaq',{}).items():
        import search
        d=P(n+'-'+spec['key']);d.mkdir(exist_ok=True)
        a=d/(n+'.zpaq');p=d/n
        if not valid(a,spec['sha256']):
            if a.exists():raise ValueError('Check stale '+str(a))
            fn,m,method=search.variants(n)[spec['key']]
            assert not fn
            shutil.copyfile(cache/n,p);p.chmod(0o644);os.utime(p,(1700000000,1700000000))
            run('../cache/zpaq','a',a.name,n,'-m'+method,'-t1',cwd=d)
            a.write_bytes(re.sub(rb'jDC\d{14}(?=[cdhi]\d{10})',b'jDC'+spec['stamp'].encode(),a.read_bytes()))
            if not valid(a,spec['sha256']):raise ValueError('stream digest mismatch '+str(a))
        overrides[n]=str(a)
    a=P('rebuilt-'+recipe['name']+'.zip')
    if not a.exists():assemble.make(a,list(names),overrides)
    print('Whole ZIP',a.stat().st_size,check.sha(a),flush=True)
    if not valid(a,recipe['sha256']):raise ValueError('Container differs. Check Python, zlib and liblzma versions.')
    run(py,'verify.py',a,os.getenv('WORKERS','2'))
if __name__=='__main__':main(json.loads(P(sys.argv[1]).read_text()))
