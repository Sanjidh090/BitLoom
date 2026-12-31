from optimize import *
# Scope-aware alpha-renaming keeps built-in Ruby methods intact.
def rename(s,x,y):
    table=dict(zip(x,y))
    return re.sub(r'(?<![.\w])[a-g]\b',lambda m:table.get(m[0],m[0]),s)
def expand(v):
    s=template
    for opt,j in reversed(list(zip(edits,v))):s=s.replace(opt[0],opt[j])
    start=s.index('g=->');end=s.index('e="2$')
    g=s[start:end]
    g=g.replace('b,c,d=32,a=""{c.times','b,f,d=32,a=""{f.times')
    g=rename(g,'adef',v[-3])
    x=v[-2]
    t=s[:start]
    if x&1:t=rename(t,'ad','ed')
    if x&2:t=rename(t,'d','a' if x&1 else 'e')
    s=t+g+s[end:]
    if x&4:s=s.replace('b>2?', 'b<3?').replace(r'"\1\0".b<<c.size<<c:"\3\0".b<<c.size<<b<<c<<"\0"*b',r'"\3\0".b<<c.size<<b<<c<<"\0"*b:"\1\0".b<<c.size<<c')
    if x&8:s=s.replace('a[0]*36524+36523','(a[0]+1)*36524-1')
    if x&16:s=s.replace('7**5','16807')
    if x&32:s=s.replace('c+=1;','c=c+1;')
    if x&64:s=s.replace('1e9','1000000000.0').replace('2e9','2000000000.0')
    if x&128:s=s.replace('2**31-1','2147483647')
    return rename(s,'abcdefg',v[-1]).encode()
def search(seed,n,d):
    rng=random.Random(seed)
    p=P(d);p.mkdir(exist_ok=True)
    start=[1,0,1,0,0,1,0,1,1,1,0,0,0,'egaf',0,'abcdefg']
    seeds=[start]
    q=P('lightning/ledger.jsonl')
    if q.exists():
        for cost,row in sorted(json.loads(x) for x in q.read_text().splitlines() if x.endswith(']'))[:6]:
            seeds.append(row[:-3]+['egaf',0,row[-1]])
    best=9999; seen=set();pool=[]
    def test(pair):
        v,s=pair
        return v,s,encode(s)
    with cf.ThreadPoolExecutor(3) as executor,open(p/'ledger.jsonl','a') as log:
        while len(seen)<n:
            batch=[]
            for _ in range(500):
                if len(batch)>=12:break
                if seeds:v=seeds.pop()
                else:
                    v=(rng.choice(pool)[1] if pool else start).copy()
                    for _ in range(rng.choice([1,1,1,2,3,4])):
                        i=rng.randrange(28)
                        if i<13:v[i]=rng.randrange(len(edits[i]))
                        elif i<17:v[-2]^=1<<rng.randrange(8)
                        elif i<22:
                            a,b=rng.sample('adefg',2)
                            v[-3]=v[-3].translate(str.maketrans(a+b,b+a))
                        else:
                            a,b=rng.sample(v[-1],2)
                            v[-1]=v[-1].translate(str.maketrans(a+b,b+a))
                s=expand(v)
                if s not in seen:seen.add(s);batch.append((v,s))
            if not batch:break
            for v,s,blob in sorted(executor.map(test,batch),key=lambda x:len(x[2])):
                if len(blob)<best:
                    try:publish(s,blob,p)
                    except ValueError:continue
                    best=len(blob)
                print(json.dumps([len(blob),v]),file=log,flush=True)
                pool.append((len(blob),v))
            rng.shuffle(pool);pool.sort(key=lambda x:x[0]);pool=pool[:10]
            print(len(seen),best,flush=True)
if __name__=='__main__':search(int(sys.argv[1]),int(sys.argv[2]),sys.argv[3])
