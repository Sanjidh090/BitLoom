"""Vary the alphabet of delta-coded field lengths, including the unused first entry."""
from tune import *
def text(v):
    offset,initial,form,start,letter,quote,flip=v
    s=BASE
    i=s.index('2$100');j=s.index('".bytes',i)
    delta=[ord(c)-48 for c in s[i:j]]
    # Entry zero is literal text. Only the sum of the first two steps affects later entries.
    delta[:2]=[initial,2-(start+9)-initial]
    b=''.join(chr(offset+x) for x in delta)
    if any(ord(c)<32 or ord(c)>126 for c in b):return
    q=['"',"'"][quote]
    if q in b or chr(92) in b or '#' in b:return
    s=s[:i-1]+q+b+q+s[j+1:]
    s=s.replace('c=3;',f'c={start};').replace('c>7?',f'c>{start+4}?')
    expr=['c=c+a-','c+=a-','c=a+c-','c=c-@+a','c-=@-a'][form]
    expr=expr.replace('@',str(offset)) if '@' in expr else expr+str(offset)
    s=s.replace('|a|c=c+a-48','|'+letter+'|'+expr.replace('a',letter))
    if flip&1:s=s.replace('c+=1;','c=c+1;')
    if flip&2:s=s.replace('c%5>0||','c%5<1&&')
    if flip&4:s=s.replace('e[a],e[c]=e[c],e[a]','e[c],e[a]=e[a],e[c]')
    return s.encode()
def screen(n,seed,folder):
    rng=random.Random(seed)
    d=P(folder);d.mkdir(exist_ok=True)
    zero=[48,2,0,3,'a',0,0];assert text(zero)==BASE.encode()
    pending=[zero]+[[i,2,0,3,'a',0,0] for i in range(44,111)]+[[48,i,0,3,'a',0,0] for i in range(-16,7)]
    pool=[(581,zero)];best=581;seen=set()
    values=[range(44,111),range(-16,7),range(5),range(6),'abdefg',range(2),range(8)]
    with cf.ThreadPoolExecutor(3) as executor,open(d/'ledger.jsonl','a') as log:
        while len(seen)<n:
            batch={}
            for _ in range(1000):
                if len(batch)==12:break
                if pending:v=pending.pop(0)
                else:
                    v=rng.choice(pool)[1].copy()
                    for _ in range(rng.choice([1,1,2,3])):
                        j=rng.randrange(7);v[j]=rng.choice(values[j])
                s=text(v)
                if s and s not in seen:seen.add(s);batch[s]=v
            if not batch:break
            for s,b in sorted(zip(batch,executor.map(encode,batch)),key=lambda pair:len(pair[1])):
                v=batch[s]
                if len(b)<best or v==zero:
                    try:publish(s,b,d)
                    except ValueError:continue
                    best=len(b)
                print(json.dumps([len(b),v]),file=log,flush=True);pool.append((len(b),v))
            rng.shuffle(pool);pool.sort(key=lambda x:x[0]);pool=pool[:9]
            print(len(seen),best,flush=True)
if __name__=='__main__':screen(int(sys.argv[1]),int(sys.argv[2]),sys.argv[3])
