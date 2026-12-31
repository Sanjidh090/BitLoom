from pathlib import Path as P
import os,sys,hashlib,struct,json,subprocess as sp,shutil,tempfile,time
REF=bytes.fromhex("60f027179302ca3ad87c58ac90b6be72ec23588aaa7a3b7fe8ecc0f11def3fa3")
HEADER=struct.Struct("<4sBBQ32sI")
SCRIPT=b"import os;os.system('cat>p;paq8px -d p r>&2;ruby r')"
PAQ=P(os.getenv("PAQ","./paq8px")).resolve()
def offline(cmd):
    a=['bwrap','--unshare-all','--die-with-parent','--ro-bind','/usr','/usr','--symlink','usr/bin','/bin','--symlink','usr/lib','/lib','--symlink','usr/lib64','/lib64','--dev','/dev','--proc','/proc','--tmpfs','/tmp','--dir','/work','--chdir','/work','--ro-bind',str(PAQ),'/tools/paq8px','--clearenv','--setenv','PATH','/tools:/usr/bin:/bin','--setenv','HOME','/tmp','--setenv','LC_ALL','C']
    if os.getenv('RUBY_ROOT'):
        a+=['--ro-bind',os.environ['RUBY_ROOT'],'/ruby','--setenv','PATH','/tools:/ruby/usr/bin:/usr/bin:/bin','--setenv','LD_LIBRARY_PATH','/ruby/usr/lib/x86_64-linux-gnu','--setenv','RUBYOPT','--disable-gems']
    return a+cmd
def validate(blob):
    magic,ver,flags,n,h,l=HEADER.unpack_from(blob)
    assert (magic,ver,flags,n,h)==(b'KOLM',1,0,10085684,REF)
    t=time.time()
    p=sp.run(offline(['python3','-c',blob[50:50+l].decode()]),input=blob[50+l:],capture_output=True,timeout=70)
    if len(p.stdout)!=n or hashlib.sha256(p.stdout).digest()!=REF:raise ValueError(p.stderr[-700:])
    return dict(archive_bytes=len(blob),header=50,decoder=l,payload=len(blob)-50-l,sha256=hashlib.sha256(blob).hexdigest(),output_sha256=h.hex(),original_bytes=n,decode_s=round(time.time()-t,3))
def encode(s):
    with tempfile.TemporaryDirectory() as d:
        x=P(d)/'x';x.write_bytes(s)
        sp.run([PAQ,'-1','x','a.paq8px218'],cwd=d,stdout=sp.DEVNULL,stderr=sp.DEVNULL,timeout=30,check=True)
        return HEADER.pack(b'KOLM',1,0,10085684,REF,len(SCRIPT))+SCRIPT+(P(d)/'a.paq8px218').read_bytes()
def publish(s,blob,d):
    row=validate(blob)
    d=P(d);d.mkdir(exist_ok=True)
    for name,data in [('osdb.kolm',blob),('winner.rb',s),('proof.json',json.dumps(row,indent=2).encode())]:
        p=d/(name+'.new');p.write_bytes(data);p.replace(d/name)
    print(row,flush=True)
if __name__=='__main__':
    p=P(sys.argv[1])
    if p.suffix=='.kolm': print(validate(p.read_bytes()))
    else:
        s=p.read_text().strip().encode()
        publish(s,encode(s),sys.argv[2])
