"""Change the shuffle-column order while retaining the same nine permutations."""
from target import source
from score import *
import re,random,concurrent.futures as cf
def render(mask,order):
    assert sorted(order[:4])==list('0123') and sorted(order[4:])==list('45678')
    s=source(mask).decode()
    a=s.index('[')+1;b=s.index(']')
    keys=s[a:b].split(',')
    s=s[:a]+','.join(keys[int(i)] for i in order)+s[b:]
    return re.sub(r'a\[(\d)\]',lambda m:'a[%d]'%order.index(m[1]),s).encode()
def run(n):
    rng=random.Random(63);seen=set();base=(16779265,'012345678')
    pool=[(9999,base)];best=9999
    d=P('permuted');d.mkdir(exist_ok=True)
    with cf.ThreadPoolExecutor(2) as workers,open(d/'ledger.jsonl','a') as log:
        while len(seen)<n:
            batch={}
            for _ in range(1000):
                if len(batch)==10:break
                k,o=rng.choice(pool)[1]
                if seen:
                    for i in range(rng.choice((1,1,2,3))):
                        if rng.random()<.25:k^=1<<rng.choice([0,1,2,3,4,5,6,8,9,10,11,12,14,17,19,20,21,22,24,25,26,27,28,31])
                        else:
                            x,y=rng.sample(rng.choice([o[:4],o[4:]]),2)
                            o=o.translate(str.maketrans(x+y,y+x))
                s=render(k,o)
                if s not in seen:seen.add(s);batch[s]=(k,o)
            if not batch:break
            for s,b in sorted(zip(batch,workers.map(encode,batch)),key=lambda a:len(a[1])):
                if len(b)<best:
                    try:publish(s,b,d)
                    except ValueError:continue
                    best=len(b)
                row=(len(b),batch[s]);pool.append(row)
                print(json.dumps(row),file=log,flush=True)
            rng.shuffle(pool);pool.sort(key=lambda x:x[0]);pool=pool[:7]
            print(len(seen),best,flush=True)
if __name__=='__main__':run(int(sys.argv[1]))
