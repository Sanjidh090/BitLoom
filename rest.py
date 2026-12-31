from pathlib import Path as P
import sys,os,time,json,subprocess as sp,concurrent.futures as cf,hashlib
import search as s
def trial(k):
 d=P('rest'+k);d.mkdir()
 x=P('cache/expanded').read_bytes();a=d/'mrest';a.write_bytes(x);os.utime(a,(1700000000,1700000000))
 m={'normal':'5','text':s.seed['webster.words']}[k]
 z=str(P('cache/zpaq').resolve())
 row={'method':m,'name':k}
 row['encode']=s.invoke([z,'a','mrest.zpaq','mrest','-m'+m,'-t1'],d,time.time()+600)
 a.unlink()
 row['decode']=s.invoke([z,'x','mrest.zpaq','-t1'],d,time.time()+600)
 assert a.read_bytes()==x
 row['bytes']=s.payload((d/'mrest.zpaq').read_bytes())
 print(row,flush=True);(d/'verified.json').write_text(json.dumps(row))
with cf.ThreadPoolExecutor(2) as pool:list(pool.map(trial,['normal','text']))
