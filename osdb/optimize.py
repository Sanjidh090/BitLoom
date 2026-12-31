"""Search equivalent OSDB generators. The generator design follows the existing kit and Appendix H."""
from score import *
import random,re,concurrent.futures as cf
template=';'.join(P('test.rb').read_text().strip().splitlines())
edits=[
('b*7**5%(2**31-1)','7**5*b%(2**31-1)','16807*b%2147483647','b*16807%2147483647','7**5*b%2147483647'),
('99999.times{|c|c=99999-c','99999.downto(1){|c|c=c'),
('c+1','1+c'),
('a=100000.times.map{|a|c>7?a/1000:a}', 'a=100000.times.map{|a|c<8?a:a/1000}'),
('d=b%(c+1);a[c],a[d]=a[d],a[c]','d=b%(c+1);a[d],a[c]=a[c],a[d]'),
('5e8','1e9/2','500000000'),
('999999999.0','999999999.0','999999999.0','(1e9-1)'),
('96+(a[1]<1?1:0)+(a[3]<1?2:0)','99-(a[1]>0?1:0)-(a[3]>0?2:0)'),
(';a[1]>0&&c<<[a[1]+1].pack("i");a[3]>0&&c<<[(a[3]*999999999.0/99999).round+1].pack("i");c','<<(a[1]>0?[a[1]+1].pack("i"):"")<<(a[3]>0?[(a[3]*999999999.0/99999).round+1].pack("i"):"")'),
('transpose.map','transpose.each'),
('e=b>>1+c%5*6&63;a<<(e>62?d:e>51?e-4:e/2-e%2*32+97)','e=b>>1+c%5*6&63;a<<(e<52?e/2-e%2*32+97:e<63?e-4:d)'),
('c%5>0||','c%5<1&&'),
('a[0]*36524+36523','a[0]*36524+36523','36523+a[0]*36524'),
]
def render(v):
    s=template
    for opt,j in reversed(list(zip(edits,v))):s=s.replace(opt[0],opt[j])
    start=s.index('g=->');end=s.index('e="2$')
    g=s[start:end]
    if v[-3]:g=re.sub(r'\b[ae]\b',lambda m:'e' if m[0]=='a' else 'a',g)
    if v[-2]:g=g.translate(str.maketrans('df','fd'))
    s=s[:start]+g+s[end:]
    names=dict(zip('abcdefg',v[-1]))
    return re.sub(r'(?<![.\w])[a-g]\b',lambda m:names[m[0]],s).encode()
def run(seed,count,out):
    rng=random.Random(seed)
    seen=set();best=9999
    initial=[0]*len(edits)+[0,0,'abcdefg']
    pool=[(9999,initial)]
    def test(pair):
        v,s=pair
        return v,s,encode(s)
    P(out).mkdir(exist_ok=True)
    with cf.ThreadPoolExecutor(3) as workers,open(P(out)/'ledger.jsonl','a') as log:
        while len(seen)<count:
            candidates=[]
            for _ in range(1000):
                if len(candidates)==12:break
                v=rng.choice(pool)[1].copy()
                if seen:
                    for _ in range(rng.choice([1,1,2,3,5,10])):
                        j=rng.randrange(len(v)+2)
                        if j<len(edits):v[j]=rng.randrange(len(edits[j]))
                        elif j<len(v)-1:v[j]^=1
                        else:
                            a,b=rng.sample(v[-1],2);v[-1]=v[-1].translate(str.maketrans(a+b,b+a))
                s=render(v)
                if s not in seen:seen.add(s);candidates.append((v,s))
            if not candidates:break
            result=list(workers.map(test,candidates))
            for v,s,blob in sorted(result,key=lambda x:len(x[2])):
                row=[len(blob),v]
                if len(blob)<best:
                    try:publish(s,blob,out)
                    except ValueError as err:print('rejected',err,flush=True);continue
                    best=len(blob)
                pool.append((len(blob),v))
                print(json.dumps(row),file=log,flush=True)
            pool=sorted(pool)[:12]
            print(len(seen),best,flush=True)
if __name__=='__main__':run(int(sys.argv[1]),int(sys.argv[2]),sys.argv[3])
