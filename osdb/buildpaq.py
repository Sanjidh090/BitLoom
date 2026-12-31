from pathlib import Path as P
import subprocess as sp,concurrent.futures as cf,os
def build(jobs=3):
 files=sorted(P('src').rglob('*.cpp'))
 def compile(f):
  o=f.with_suffix('.o')
  if not o.exists():
   sp.run(['g++','-std=c++17','-O3','-march=nocona','-fno-rtti','-fno-fast-math','-ffp-contract=off','-DNDEBUG','-c',f,'-o',o],check=True)
  return o
 with cf.ThreadPoolExecutor(jobs) as pool:objs=list(pool.map(compile,files))
 sp.run(['g++',*objs,'-lz','-o','paq8px'],check=True)
if __name__=='__main__':build(int(os.getenv('BUILD_JOBS',3)))
