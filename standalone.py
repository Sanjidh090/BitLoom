"""Make twelve separately decodable archives. No shared code is free."""
import ast,re,sys,struct,json,zipfile,csv,hashlib,io,subprocess as sp,time,os,concurrent.futures as cf,tempfile
from pathlib import Path as P
from check import pins,sha
HEADER=struct.Struct('<4sBBQ32sI')
FILES={'mozilla':'alpha.py dynamic.py moz.py moz2.py sections.py jar.py tarx.py deflate.c trees.c glue.c zip.h LICENSE NOTICE','samba':'tarx.py','mr':'image.cpp','x-ray':'image.cpp','nci':'compactchem.py chem.py','sao':'astro.cpp star.py star2.py','osdb':'','reymont':'pdfx.py','xml':'small.py','webster':'words.py','dickens':'words.py','ooffice':''}
def build(shared,dest):
    ref=pins();dest.mkdir(exist_ok=True)
    summary=[]
    with zipfile.ZipFile(shared) as z:
        s=z.read('restore.py').decode()
        layout=json.loads(z.read('layout.json'))
        for r in csv.DictReader(P('per_file.csv').open()):
            n=r['file'];size=int(r['original_bytes'])
            names=FILES[n].split()
            for member in r['B_members'].split():
                cm=member.removesuffix('.zpaq')+'.cm'
                names.append(cm if cm in z.namelist() else member)
            zp=any(i.endswith('.zpaq') for i in names)
            cm=any(i.endswith('.cm') for i in names)
            if zp:names+=['libzpaq.h','libzpaq.cpp','zpaq.cpp','COPYING']
            if cm:names+=['mixer.cpp']
            code=s[:s.index(" launch('g++','-Dunix'")]
            if zp:code+=s[s.index(" launch('g++','-Dunix'"):s.index(" cpp('mixer')")]
            if cm:code+=s[s.index(" cpp('mixer')"):s.index(' with cf.')]
            if cm or zp:
                code+=s[s.index(' with cf.'):s.index(' import struct,subprocess')].replace('pool.map(decode,','pool.map('+('decode' if cm else 'extract')+',')
            extra=s[s.index(' import struct,subprocess'):s.index(' for ext in')]
            code+=extra.splitlines()[0]+'\n'
            if n=='mozilla':code+=extra[extra.index(" launch('gcc'"):extra.index(' def tables(')]
            if n=='samba':code+=extra[extra.index(' def tables('):extra.index(' def branch(')]
            if n=='ooffice':code+=extra[extra.index(' def branch('):]
            code+=s[s.index(' for ext in'):s.index(' for line in')]
            if n not in ['mr','x-ray']:code=code.replace(" cpp('image')",'')
            if cm:
                modes=ast.literal_eval(re.search('^ modes=(.*)$',code,re.M)[1])
                code=re.sub('^ modes=.*$'," modes="+repr({k:v for k,v in modes.items() if k+'.cm' in names}),code,flags=re.M)
            code+='restore(root/"decoded",1)\n'
            compile(code,'restore.py','exec')
            buf=io.BytesIO()
            with zipfile.ZipFile(buf,'w') as a:
                for k in names+['restore.py','layout.json']:
                    b=code.encode() if k=='restore.py' else json.dumps({n:layout[n]}).encode() if k=='layout.json' else z.read(k)
                    method=z.getinfo(k).compress_type if k in z.namelist() else zipfile.ZIP_DEFLATED
                    a.writestr(zipfile.ZipInfo(k),b,compress_type=method,compresslevel=9)
            decoder=f"""import io,sys,zipfile,subprocess,pathlib
zipfile.ZipFile(io.BytesIO(sys.stdin.buffer.read())).extractall()
subprocess.run([sys.executable,'restore.py'],check=True,stdout=sys.stderr)
sys.stdout.buffer.write(pathlib.Path('decoded/{n}').read_bytes())
""".encode()
            payload=HEADER.pack(b'KOLM',1,0,size,bytes.fromhex(ref[n]),len(decoder))+decoder+buf.getvalue()
            path=dest/(n+'.kolm')
            if path.exists():assert path.read_bytes()==payload
            else:path.write_bytes(payload)
            summary.append(dict(file=n,original_bytes=size,archive_bytes=len(payload),reference_bytes=int(r['paper_agent']),sha256=sha(path)))
    (dest/'sizes.json').write_text(json.dumps(summary,indent=2))
    print('Total standalone bytes',sum(r['archive_bytes'] for r in summary),flush=True)
def validate(p):
    t=time.time();b=p.read_bytes();magic,ver,flags,size,h,l=HEADER.unpack_from(b)
    assert (magic,ver,flags)==(b'KOLM',1,0) and h.hex()==pins()[p.stem]
    code=b[50:50+l].decode()
    cmd=['bwrap','--unshare-all','--die-with-parent','--ro-bind','/usr','/usr','--symlink','usr/bin','/bin','--symlink','usr/lib','/lib','--symlink','usr/lib64','/lib64','--dev','/dev','--proc','/proc','--tmpfs','/tmp','--dir','/work','--chdir','/work','--clearenv','--setenv','PATH','/usr/bin:/bin','--setenv','HOME','/tmp','--setenv','PYTHONDONTWRITEBYTECODE','1']
    if os.getenv('BITLOOM_TOOLCHAIN'):cmd+=['--ro-bind',os.environ['BITLOOM_TOOLCHAIN'],'/tools','--setenv','PATH','/tools/bin:/usr/bin:/bin']
    with p.with_suffix('.log').open('wb') as log:
        raw=sp.run(cmd+['python3','-c',code],input=b[50+l:],stdout=sp.PIPE,stderr=log,check=True,timeout=2400).stdout
    assert len(raw)==size and hashlib.sha256(raw).digest()==h
    row=dict(file=p.stem,archive_sha256=sha(p),bytes=len(b),output_sha256=h.hex(),elapsed_s=round(time.time()-t,2))
    p.with_suffix('.verified.json').write_text(json.dumps(row));print(row,flush=True)
if __name__=='__main__':
    dest=P(sys.argv[2]);build(P(sys.argv[1]),dest)
    if len(sys.argv)>3:
        work=[]
        for p in sorted(dest.glob('*.kolm'),key=lambda p:-p.stat().st_size):
            if len(sys.argv)>4 and p.stem not in sys.argv[4:]:continue
            v=p.with_suffix('.verified.json')
            if not v.exists() or json.loads(v.read_text())['archive_sha256']!=sha(p):work.append(p)
        with cf.ThreadPoolExecutor(int(sys.argv[3])) as pool:list(pool.map(validate,work))
        print('Verified requested set',len(work))

