import sys,os,time,json,hashlib,concurrent.futures as cf
from pathlib import Path as P
import search as s
s.source=s.H(b''.join(P(p).read_bytes() for p in ['search.py','filters.py','pack.py']))
s.cutoff=time.time()+2400
P('runs').mkdir(exist_ok=True)
with cf.ThreadPoolExecutor(int(os.getenv('WORKERS',3))) as pool:
 args=[(*k.split(':'),True) for k in sys.argv[1:]]
 list(pool.map(s.trial,args))
s.combine()
