"""Deterministic neighborhood search. All final candidates pay the entire header and runner."""
from refine import *
def source(bits):
    s=expand([1,0,1,0,0,1,0,1,1,1,0,0,0,'egaf',3,'abcdefg']).decode()
    s=s.replace('map{|e|c>7?e/1000:e}', 'map{|a|c>7?a/1000:a}')
    # Put frequently recurring tokens in matched contexts in the generator.
    for i,(old,new) in enumerate([
        ('transpose.each','transpose.map'),
        ('1e9/2','500000000'),
        ('c%5>0||','c%5<1&&'),
        ('7**5*b','b*7**5'),
        ('a[0]*36524+36523','(a[0]+1)*36524-1'),
        ('a=b%(1+c)','a=b%(c+1)'),
        ('c>7?a/1000:a','c<8?a:a/1000'),
        ('2**31-1','2**31-1'),
        ('999999999.0','(1e9-1)'),
        ('c+=1;','c=c+1;'),
        ('a/2-a%2*32+97','97+a/2-a%2*32'),
        ('e[c],e[a]=e[a],e[c]','e[a],e[c]=e[c],e[a]'),
        ('a>62?g:a>51?a-4:a/2-a%2*32+97','a<52?a/2-a%2*32+97:a<63?a-4:g'),
        ('<<99-(a[1]>0?1:0)-(a[3]>0?2:0)','<<96+(a[1]<1?1:0)+(a[3]<1?2:0)'),
        ('99999.times{|c|c=99999-c;', '99999.downto(1){|c|'),
        ('c=3;f=','c=3;f='),
        ('7**5','16807'),
        ('a[7]+100','100+a[7]'),
        ('a[6]*20+12','12+a[6]*20'),
        ('a[6]<99','99>a[6]'),
        ('a[1]+1','1+a[1]'),
        ('1+c%5*6','c%5*6+1'),
        ('1e9/2','5e8'),
        ('2**31-1','2147483647'),
        ('c+=a-48','c=c+a-48'),
        ('-(a[3]>0?2:0)','-2*(a[3]>0?1:0)'),
        ('a[3]*999999999.0','999999999.0*a[3]'),
        ('a[8]*2e9/99','a[8]*1e9*2/99'),
        ('a[8]*2e9/99','a[8]*1e9/99*2'),
        ('a[5]*1e9/99','a[5]*1e9/99'),
        ('a=b%(1+c)','a=b%(1+c)'),
        ('a[0]*36524+36523','36523+a[0]*36524')
    ]):
        if i not in (7,15,29,30) and bits>>i&1:s=s.replace(old,new)
    if bits&128:s=s.replace('f=','d=',1).replace('f.transpose','d.transpose')
    if bits>>15&1:s=s.replace('e="2$', 'd="2$').replace('e[a[6]]','d[a[6]]')
    if bits>>29&1:s=s.replace('a[6]*20+12','(a[6]*10+6)*2')
    if bits>>30&1:s=s.replace('g=->','d=->').replace('?g[','?d[')
    return s.encode()
def targeted(n,out):
    rng=random.Random(123)
    d=P(out);d.mkdir(exist_ok=True)
    queue=[0]+[1<<i for i in range(32)]
    seen=set();best=9999;pool=[]
    with cf.ThreadPoolExecutor(3) as workers,open(d/'ledger.jsonl','a') as log:
        while len(seen)<n:
            batch={}
            for _ in range(2000):
                if len(batch)==12:break
                if queue:v=queue.pop(0)
                else:
                    v=rng.choice(pool)[1]
                    for j in rng.sample(range(32),rng.choice([1,1,1,2,2,3,5])):v^=1<<j
                if sum(v>>j&1 for j in [7,15,30])>1:continue
                s=source(v)
                if s not in seen:seen.add(s);batch[s]=v
            if not batch:break
            for s,blob in sorted(zip(batch,workers.map(encode,batch)),key=lambda pair:len(pair[1])):
                v=batch[s]
                if len(blob)<best:
                    try:publish(s,blob,d)
                    except ValueError as err:print('bad',v,err,flush=True);continue
                    best=len(blob)
                print(json.dumps([len(blob),v]),file=log,flush=True)
                pool.append((len(blob),v))
            rng.shuffle(pool);pool.sort(key=lambda x:x[0]);pool=pool[:8]
            print(len(seen),best,flush=True)
if __name__=='__main__':targeted(int(sys.argv[1]),sys.argv[2])
