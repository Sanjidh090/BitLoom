"""On an x86-64 Linux host, restore in an isolated namespace and publish only hash-verified wins."""
import os,sys,tempfile,subprocess as sp,json,shutil,time,hashlib,fcntl,signal,resource
from pathlib import Path as P
from check import check_seed,check_files,sha,extract,pins
def atomic(p,obj):
    tmp=p.with_suffix('.tmp')
    with tmp.open('w') as f:json.dump(obj,f,indent=2);f.flush();os.fsync(f.fileno())
    tmp.replace(p)
def peak(pid):
    total=0;stack=[pid]
    while stack:
        p=P('/proc')/str(stack.pop())
        try:
            total+=int((p/'statm').read_text().split()[1])*os.sysconf('SC_PAGE_SIZE')//1024
            for t in (p/'task').iterdir():stack.extend((t/'children').read_text().split())
        except (FileNotFoundError,ProcessLookupError):pass
    return total
def verify(a,jobs=3):
    check_seed()
    lock=open('verify.lock','a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    winners=P('winners');winners.mkdir(exist_ok=True)
    digest=sha(a);best=P('best.json')
    if best.exists():
        prev=json.loads(best.read_text())
        assert sha(winners/(prev['sha256']+'.zip'))==prev['sha256']
    t=time.time();limit=t+3600
    if P('session.json').exists():
        s=json.loads(P('session.json').read_text());limit=min(limit,s['deadline_unix']-600,s['start_unix']+13800)
    if limit<t+60:raise TimeoutError('shutdown reserve')
    d=P(tempfile.mkdtemp(prefix='bitloom-'));work=d/'empty'
    extract(a,work)
    print('Clean directory',work,flush=True)
    cmd=['bwrap','--unshare-all','--die-with-parent','--ro-bind','/usr','/usr','--symlink','usr/bin','/bin','--symlink','usr/lib','/lib','--symlink','usr/lib64','/lib64','--dev','/dev','--proc','/proc','--tmpfs','/tmp','--bind',str(work),'/work','--chdir','/work','--clearenv','--setenv','PATH','/usr/bin:/bin','--setenv','HOME','/tmp','--setenv','PYTHONDONTWRITEBYTECODE','1']
    if os.getenv('BITLOOM_TOOLCHAIN'):
        tools=P(os.environ['BITLOOM_TOOLCHAIN']).resolve()
        cmd.extend(['--ro-bind',str(tools),'/tools','--setenv','PATH','/tools/bin:/usr/bin:/bin'])
    cmd+=['python3','restore.py','--jobs',str(jobs)]
    peak_kib=0
    with sp.Popen(cmd,start_new_session=True,cwd=work) as p:
        while p.poll() is None:
            if time.time()>limit:
                os.killpg(p.pid,signal.SIGKILL)
                raise TimeoutError('verification')
            peak_kib=max(peak_kib,peak(p.pid));time.sleep(1)
        if p.returncode:raise RuntimeError('restore exit '+str(p.returncode))
    took=time.time()-t
    check_files(work/'decoded');assert sha(a)==digest
    size=a.stat().st_size
    row=dict(sha256=digest,archive_bytes=size,bpb=8*size/211938580,delta_vs_B=size-28654103,strict_gap=max(0,size-21891408),elapsed_s=round(took,2),peak_tree_rss_kib=peak_kib,peak_note='1s samples, sums RSS including shared pages',jobs=jobs,verified_files=pins(),sandbox='bubblewrap --unshare-all, no corpus mount',track='shared ZIP',started_utc=time.strftime('%FT%TZ',time.gmtime(t)))
    atomic(a.with_suffix('.verified.json'),row)
    if not best.exists() or size<prev['archive_bytes']:
        dest=winners/(digest+'.zip')
        if not dest.exists():
            tmp=dest.with_suffix('.part')
            shutil.copyfile(a,tmp);assert sha(tmp)==digest;tmp.replace(dest)
        assert sha(dest)==digest
        atomic(best,row)
    print(json.dumps(row,indent=2))
if __name__=='__main__':verify(P(sys.argv[1]),int(sys.argv[2]) if len(sys.argv)>2 else 3)
