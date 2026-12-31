"""Screen causal image predictors against both original parameter sets."""
from pathlib import Path as P
import subprocess as sp,json,time,shutil,concurrent.futures as cf,sys
src=P('image.cpp').read_text()
def variant(v):
    s=src.replace('int main(int argc,char**argv){','int main(int argc,char**argv){\n int mode='+v+';')
    return s.replace('int minus=', '''if(mode){
 int loss=0;
 if(mode&1){
  int err=0;
  static vector<int> res(len+20000);
  int *r=res.data()+20000+i;
  int corr=2*(r[-1]+r[-w])+r[-w-1]+r[1-w];
  err=corr/24;
  pred=clamp(pred+err,0LL,4095LL*65536);
  q=(pred+32768)>>16;
 }
 if(mode&2){
  int s=abs(L-T)+abs(A-B);
  int weight=(mr?16:80);
  if(s<weight&&x>0&&i>w){
   int smooth=(L+T+A+B)*16384;
   pred=(pred*31+smooth)/32;q=(pred+32768)>>16;
  }
 }
 if((mode&4)&&mr&&i>=262144){
  int d0=abs(p[-262144-1]-L)+abs(p[-262144-w]-T);
  if(d0<5)pred=(pred*15+65536LL*p[-262144])/16;
  q=(pred+32768)>>16;
 }
 if(mode&8){
  int noise=local*2+abs(L-A)+abs(T-B)+abs(L-T)+abs(T-A);
  int k=31-__builtin_clz(noise+1);
  if(mr)ctx=min(59,4*k+((((noise+1)<<2)>>k)&3))+60*(q<3?q:3+(level>14)+2*(level>80));
  else {int adj=local+avg2(q)*12+(abs(T-B)+abs(L-A)+abs(T-A))/2;
    int l2=31-__builtin_clz(adj);ctx=min(100,8*l2+(((adj<<3)>>l2)&7));}
 }
 if(mode&16){
   if(mr)ctx=(ctx/60)*60+((ctx%60)/2)*2+(q==0?0:(abs(pred-65536*q)>16384));
   else ctx=2*(ctx/2)+(abs(pred-65536*q)>16384);
 }
 if(mode&32){
  if(!mr)ctx=ctx/2+52*(q<2000);
  else ctx=ctx/60*60+ctx%60/2;
 }
}
int minus=''').replace('avg2(q)','max(5,min(30,min(q,4096-q)/55))').replace('static vector<int> res(len+20000);','').replace('int bins[]','vector<int> res(len+20000); int bins[]').replace('if(!enc)o.put(*p)','res[i+20000]=*p*65536-pred; if(!enc)o.put(*p)')
def test(arg):
    n,m=arg
    d=P('run'+n+str(m));d.mkdir(exist_ok=True)
    shutil.copy(n+'.par',d)
    for op in ['e','d']:sp.run(['../img',op,n,str(m)],cwd=d,check=True)
    assert (d/n).read_bytes()==(P('../d')/n).read_bytes()
    (d/n).unlink()
    size=(d/(n+'.ac')).stat().st_size
    print(n,m,size,flush=True)
    return (size,m)
if __name__=='__main__':
    P('grid.cpp').write_text(variant('atoi(argv[3])'))
    sp.run(['g++','-O3','-std=c++17','-ffp-contract=off','grid.cpp','-o','img'],check=True)
    if not P('d').exists():P('d').symlink_to('../d',target_is_directory=True)
    best={}
    with cf.ThreadPoolExecutor(3) as pool:
        for n in ['mr','x-ray']:
            winner=min(pool.map(test,[(n,0),(n,1),(n,2),(n,4),(n,8),(n,16),(n,32)]))
            for flag in [1,2,4,8,16,32]:
                if not (winner[1]&flag):winner=min(winner,test((n,winner[1]|flag)))
            best[n]=winner
    print(best)
    P('winner.cpp').write_text(variant('argv[2][0]==\'m\'?%d:%d'%(best['mr'][1],best['x-ray'][1])))
    P('winner.json').write_text(json.dumps(best))

