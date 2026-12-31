"""Search equivalent Ruby implementations close to the verified 581-byte result."""
from permute import *
from refine import rename

BASE=source(16779265).decode()
def choices():
    # Only swap independent expressions. Arguments and assignments can have different names across scopes.
    return [
    ('99999.times{|c|c=99999-c;','99999.downto(1){|c|','100000.times{|c|c=99999-c;'),
    ('7**5*b%(2**31-1)','7**5*b%2147483647','b*7**5%(2**31-1)','b*16807%2147483647'),
    ('a=b%(1+c)','a=b%(c+1)'),
    ('100000.times.map{|a|c>7?a/1000:a}','100000.times.map{|a|c<8?a:a/1000}'),
    ('c+=1;', 'c=c+1;'),
    ('c%5>0||','c%5<1&&'),
    ('1+c%5*6','1+6*(c%5)','c%5*6+1'),
    ('a/2-a%2*32+97','97+a/2-a%2*32','a/2+97-a%2*32'),
    ('a>62?g:a>51?a-4:', 'a<63?a>51?a-4:'),
    ('a[3]*999999999.0/99999','a[3]*(1e9-1)/99999','a[3]*999999999/99999.0','a[3]*999999999.0/99999'),
    ('a[4]*1e9/99','1e9*a[4]/99'),
    ('1e9/2','500000000','5e8'),
    ('a[8]*2e9/99','a[8]*1e9/99*2','a[8]*1e9*2/99','2e9*a[8]/99'),
    ('a[0]*36524+36523','36524*a[0]+36523','(a[0]+1)*36524-1','36523+a[0]*36524'),
    ('a[7]+100','100+a[7]'),
    ('a[6]*20+12','12+a[6]*20','20*a[6]+12'),
    ('a[1]+1','1+a[1]'),
    ('c=c+a-48','c+=a-48','c=a+c-48'),
    ('a[6]<99','99>a[6]'),
    ('a[6]>0','0<a[6]'),
    ('e[a],e[c]=e[c],e[a]','e[c],e[a]=e[a],e[c]'),
    ('a[5]*1e9/99','1e9*a[5]/99'),
    ('a[2]*1e9/99999','1e9*a[2]/99999'),
    ]
opts=choices()
def make(v):
    s=BASE
    for i,opt in enumerate(opts):
        if i==8 and v[i]:
            s=s.replace(opt[0],opt[1]).replace(')};e};e=',':g)};e};e=')
        else:s=s.replace(opt[0],opt[v[i]])
    # Reassign the three independent block parameter sets.
    u=s.index('g=->');w=s.index('e="2$');r=s.index('f.transpose')
    x=s[:u]
    x=x.replace('map{|a|c','map{|'+v[-4]+'|c').replace('7?a/1000:a','7?'+v[-4]+'/1000:'+v[-4]).replace('8?a:a/1000','8?'+v[-4]+':'+v[-4]+'/1000')
    g=rename(s[u:w],'aebcfg',v[-3])
    e=rename(s[w:r],'a',v[-2])
    s=x+g+e+s[r:]
    return rename(s,'abcdefg',v[-1]).encode()
def runsearch(n,seed,folder):
    d=P(folder);d.mkdir(exist_ok=True)
    rng=random.Random(seed);zero=[0]*len(opts)+['a','aebcfg','a','abcdefg']
    assert make(zero)==BASE.encode()
    seen=set();pool=[(581,zero)];best=581
    def gen():
        a=rng.choice(pool)[1].copy()
        for _ in range(rng.choice([1,1,2,2,3,4])):
            j=rng.randrange(len(opts)+16)
            if j<len(opts):a[j]=rng.randrange(len(opts[j]))
            elif j<len(opts)+3:a[-4]=rng.choice('abdefg')
            elif j<len(opts)+6:a[-2]=rng.choice('abdefg')
            else:
                k=rng.choice([-1,-3]);p,q=rng.sample('abcdefg',2)
                a[k]=a[k].translate(str.maketrans(p+q,q+p))
        return a
    with cf.ThreadPoolExecutor(3) as executor,open(d/'ledger.jsonl','a') as log:
        while len(seen)<n:
            batch={}
            for _ in range(2000):
                if len(batch)==12:break
                v=gen() if seen else zero
                s=make(v)
                if s not in seen:seen.add(s);batch[s]=v
            if not batch:break
            for s,b in sorted(zip(batch,executor.map(encode,batch)),key=lambda pair:len(pair[1])):
                v=batch[s]
                if len(b)<best or v==zero:
                    try:publish(s,b,d)
                    except ValueError:print('invalid',v,flush=True);continue
                    best=len(b)
                print(json.dumps([len(b),v]),file=log,flush=True)
                pool.append((len(b),v))
            rng.shuffle(pool);pool.sort(key=lambda x:x[0]);pool=pool[:10]
            print(len(seen),best,flush=True)
if __name__=='__main__':runsearch(int(sys.argv[1]),int(sys.argv[2]),sys.argv[3])
