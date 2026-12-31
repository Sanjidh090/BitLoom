"""Compare an aligned context mixer on complete streams. Run in a stream cache."""
import time,subprocess as sp,json,concurrent.futures as cf,os,hashlib,sys
from pathlib import Path as P
import filters
def bench(n):
    mode={'compact':2,'webster.words':1,'dickens.words':1,'tarpack':1,'pdf':1,'xml.p':1}.get(n,0)
    prefix=P('mix-'+n);prefix.mkdir(exist_ok=True)
    inp=prefix/'input';enc=prefix/'data';dec=prefix/'decoded'
    data=P(n).read_bytes()
    if mode==2:data=filters.alpha(data,2,False)
    if n=='tarpack':data=filters.tables(data,1,False)
    if n=='ooffice':data=filters.branch(data,1,False)
    inp.write_bytes(data)
    row=dict(name=n,mode=mode,input=hashlib.sha256(data).hexdigest(),source=hashlib.sha256(P('loom.cpp').read_bytes()).hexdigest())
    for op,x,y in [('e',inp,enc),('d',enc,dec)]:
        t=time.monotonic()
        with x.open('rb') as a,y.open('wb') as b:
            p=sp.Popen(['./loom',op,str(mode)],stdin=a,stdout=b)
            _,c,u=os.wait4(p.pid,0);p.returncode=os.waitstatus_to_exitcode(c)
            assert p.returncode==0
        row[op]=[round(time.monotonic()-t,2),u.ru_maxrss]
        print(n,op,y.stat().st_size,row[op],flush=True)
    assert dec.read_bytes()==data
    if mode==2:assert filters.alpha(data,2,True)==P(n).read_bytes()
    if n=='tarpack':assert filters.tables(data,1,True)==P(n).read_bytes()
    if n=='ooffice':assert filters.branch(data,1,True)==P(n).read_bytes()
    row['sha256']=hashlib.sha256(enc.read_bytes()).hexdigest()
    row['bytes']=enc.stat().st_size
    (prefix/'verified.json').write_text(json.dumps(row))
    print(row,flush=True)
if __name__=='__main__':
    with cf.ThreadPoolExecutor(int(os.getenv('WORKERS','3'))) as pool:list(pool.map(bench,sys.argv[1:]))

