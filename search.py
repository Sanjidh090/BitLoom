"""CPU-only, bounded screen and full-trial controller. Run from the extracted kit."""
import os,sys,json,time,hashlib,resource,inspect,subprocess as sp,shutil,tempfile,fcntl,concurrent.futures as cf,threading,traceback,math,zipfile
from pathlib import Path as P
import pack,filters,check
H=lambda x:hashlib.sha256(x).hexdigest()
pins=json.loads(P('streams.json').read_text())
seed=json.loads(P('methods.json').read_text())['seed']
def variants(n):
    rich='ci1,1,1,1,1,1,2,2,3,4a24a80,0,1'
    gap='c0,0,0,255i1c0,0,0,0,255i1c0,0,255,0,255i1c0,0,240,240,240,240i1'
    mix='mm16t0s18t8'
    text='x5,0w4c0,1032,255i1,1c0,1010,255i1c256'+rich+gap+'c0,0,223,223,223,223i1c0,0,224,224,224,224,224,224,224,224i1'+mix
    binary='x5,0w1i1c256'+rich+'c0,2,255i1,1c0,4,255i1,1,1,1c0,4,0,0,0,255i1,1c0,4,0,0,0,255,255,255,255i1c0,4,0,0,0,0,0,0,0,255i1'+gap+mix
    v={'base':('',0,seed[n])}
    if n=='compact':
        v.update(rotate=('alpha',1,seed[n]),reverse=('alpha',2,seed[n]),opcode=('alpha',3,seed[n]),stride=('',0,binary),wide=('',0,seed[n].replace('x5','x6').replace('a24','a24a80,0,1')))
    elif n=='tarpack':v.update(tables=('tables',1,'5'),words=('',0,text),both=('tables',1,text))
    elif n=='webster.words':v.update(caps=('caps',1,seed[n]),rich=('',0,text),wide=('',0,seed[n].replace('x5','x6').replace('w3','w4')))
    elif n=='ooffice':v.update(branch=('branch',1,binary),x86=('',0,binary.replace('x5,0','x5,4')),long=('',0,seed['compact'].replace('x5,','x5,4')))
    else:v.update(rich=('',0,text),bin=('',0,binary),standard=('',0,'5' if seed[n]!='5' else seed['compact']))
    return v
def inverse(selected):
    lines=[' import re,struct,array,collections']
    for n,key in sorted(selected.items()):
        name,m,_=variants(n)[key]
        if name:
            lines.extend(' '+l for l in inspect.getsource(getattr(filters,name)).splitlines())
            lines.append(f' P({n!r}).write_bytes({name}(P({n!r}).read_bytes(),{m},True))')
    return '\n'.join(lines) if len(lines)>1 else ''
def sample(n,b):
    if n=='tarpack':
        import struct
        size,=struct.unpack_from('<I',b);p=size+8;parts=[]
        for i,k,s in struct.iter_unpack('<IBI',b[8:p]):
            if i in (10512896,11353088,12162048,12761600):parts.append(b[p:p+s])
            p+=s
        assert len(parts)==4
        return b''.join(parts)
    if n=='ooffice':return b[:1200000]
    return b''.join(b[i:i+320000] for i in (0,len(b)//8*4,len(b)-320000))
def score(d):
    import zlib
    return min(len(d),len(zlib.compress(d,9))-6)
def payload(d):return score(pack.trim(d))
def save(p,row):
    tmp=p.with_suffix('.tmp')
    with tmp.open('w') as f:json.dump(row,f,indent=2);f.flush();os.fsync(f.fileno())
    tmp.replace(p)
lock=threading.Lock()
def log(r):
    with lock:
        with open('trials.jsonl','a') as f:f.write(json.dumps(r)+'\n')
        print(r['id'],r['status'],r.get('bytes'),r.get('reason',''),flush=True)
def invoke(cmd,d,limit):
    start=time.time()
    with (d/'run.log').open('ab') as f:
        p=sp.Popen(cmd,cwd=d,stdout=f,stderr=sp.STDOUT)
        try:
            while True:
                pid,code,use=os.wait4(p.pid,os.WNOHANG)
                if pid:
                    p.returncode=os.waitstatus_to_exitcode(code)
                    if p.returncode:raise RuntimeError('exit '+str(p.returncode))
                    return [round(time.time()-start,3),use.ru_maxrss]
                if time.time()>limit:raise TimeoutError('time reserve')
                time.sleep(.3)
        finally:
            if p.returncode is None:p.kill();p.wait()
def trial(arg):
    n,k,full=arg
    name,m,method=variants(n)[k]
    key=n+'-'+k+('-full' if full else '-sample')
    r=dict(id=key,stream=n,filter=name,mode=m,method=method,start=time.time(),source=source)
    try:
        b=(P('cache')/n).read_bytes()
        assert [len(b),H(b)]==pins[n]
        if not full:b=sample(n,b)
        r['input_sha256']=H(b)
        sig=H(str((source,n,k,full,method,H(b))).encode())[:14]
        done=P('runs')/(key+'-'+sig+'.json')
        if done.exists():
            old=json.loads(done.read_text())
            if check.sha(P(old['path']))==old['sha256']:return old
        if time.time()+ (700 if full else 90)>cutoff:raise TimeoutError('insufficient time')
        d=P(tempfile.mkdtemp(prefix=key+'-',dir='runs'))
        r['dir']=str(d);log(dict(r,status='started'))
        x=b
        if name:
            fn=getattr(filters,name);x=bytes(fn(b,m,False));assert fn(x,m,True)==b
        (d/n).write_bytes(x);os.utime(d/n,(1700000000,1700000000))
        z=str(P('cache/zpaq').resolve());member=n+'.zpaq'
        r['encode']=invoke([z,'a',member,n,'-m'+method,'-t1'],d,cutoff)
        (d/n).unlink()
        r['decode']=invoke([z,'x',member,'-t1'],d,cutoff)
        y=(d/n).read_bytes();assert x==y
        if name:assert fn(y,m,True)==b
        (d/n).unlink()
        a=d/member
        r.update(path=str(a),sha256=check.sha(a),bytes=payload(a.read_bytes()),overhead=score(inverse({n:k}).encode()) if name else 0,status='roundtrip',elapsed=round(time.time()-r['start'],3))
        save(done,r);log(r);return r
    except Exception as e:
        r.update(status='failed',reason=repr(e),elapsed=time.time()-r['start']);log(r)
        if 'dir' in r:(P(r['dir'])/'error.txt').write_text(traceback.format_exc())
def main():
    global cutoff,source
    fd=open('scheduler.lock','a');fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
    check.check_seed()
    session=json.loads(P('session.json').read_text())
    end=min(session['deadline_unix'],session['start_unix']+14400)
    base=json.loads(P('baseline/verification.json').read_text())
    assert base['archive_sha256']==check.SEED_SHA and base['verified_files']==12
    cutoff=end-max(2400,math.ceil(base['elapsed_s']*1.5)+600)
    source=H(b''.join(P(p).read_bytes() for p in ['search.py','filters.py','pack.py']))
    P('runs').mkdir(exist_ok=True)
    workers=min(3,len(os.sched_getaffinity(0)),int(os.environ.get('WORKERS','3')))
    names=sys.argv[1:] or ['compact','tarpack','webster.words','ooffice','dynamic','icons','mrest','pdf','c2','xml.p','dickens.words']
    with cf.ThreadPoolExecutor(workers) as pool:
        for n in names:
            if time.time()+90>=cutoff:break
            if not (P('cache')/n).exists():log(dict(id=n,status='missing'));continue
            results=list(filter(None,pool.map(trial,[(n,k,False) for k in variants(n)])))
            ctrl=next((r for r in results if r['id']==n+'-base-sample'),None)
            if not ctrl:continue
            rank=sorted((r for r in results if r!=ctrl),key=lambda r:r['bytes']+r['overhead'])
            queue=[]
            for r in rank:
                diff=ctrl['bytes']-r['bytes']-r['overhead']
                promote=diff>0 or (r==rank[0] and diff>-0.01*ctrl['bytes'])
                if promote and len(queue)<2:queue.append((n,r['id'][len(n)+1:-7],True))
                else:log(dict(id=r['id'],status='screened_out',reason=f'{diff} net sample bytes saved or lower rank'))
            list(pool.map(trial,queue))
            combine()
def combine():
    changes={};selected={};paths={}
    with zipfile.ZipFile('Silesia_B.zip') as z:
        for file in P('runs').glob('*-full-*.json'):
            r=json.loads(file.read_text())
            if r['source']!=source:continue
            n=r['stream'];p=P(r['path']);a=n+'.zpaq'
            if check.sha(p)!=r['sha256']:continue
            if r['bytes']+r['overhead']<payload(changes.get(a,z.read(a))):
                changes[a]=p.read_bytes();selected[n]=r['id'][len(n)+1:-5];paths[n]=str(p)
    key=H(str(sorted(paths.items())).encode())[:12]
    dest=P('candidate-'+key+'.zip')
    if not dest.exists():
        tmp=dest.with_suffix('.tmp-'+str(os.getpid()))
        pack.build(tmp,changes,inverse(selected));tmp.replace(dest)
    info=dict(id=key,archive=str(dest),sha256=check.sha(dest),bytes=dest.stat().st_size,selected=selected,paths=paths,status='provisional')
    log(info);save(P('provisional.json'),info)
if __name__=='__main__':main()
