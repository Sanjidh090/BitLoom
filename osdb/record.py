"""Optimize the format of Ruby's record prefix, nullable fields and padding together."""
from tune import *
from itertools import product
def generate(v):
    head,tail,pad,style,fmt,flip,when=v
    s=BASE
    C,S=('c','s') if fmt==0 else ('C','S')
    a='99-(a[1]>0?1:0)-(a[3]>0?2:0)'
    b='a[6]<99?2:0'
    if style==1:a='96+(a[1]<1?1:0)+(a[3]<1?2:0)'
    if style==2:a='99-(a[3]>0?2:0)-(a[1]>0?1:0)'
    h=s.index('c="".b');j=s.index('<<(a[1]>0?[',h)
    begin=[f'"".b<<{a}<<({b})',f'[{a},{b}].pack("{C}{C}")',f'[{a},{b}].pack("{C}*")',f'[{a}].pack("{C}")<<({b})',f'[{a}+({b})*256].pack("{S}")']
    s=s[:h]+'c='+begin[head]+s[j:]
    if when==1:s=s.replace('c=c+a-48','c+=a-48')
    if when==2:s=s.replace('c+=1;','c=c+1;')
    if when==3:s=s.replace('c>7?a/1000:a','c<8?a:a/1000')
    if when==4:s=s.replace('a=b%(1+c)','a=b%(c+1)')
    if when==5:s=s.replace('a[0]*36524+36523','(a[0]+1)*36524-1')
    def prefix(n):
        extra='' if n==1 else '<<b'
        more='' if n==1 else ',b'
        r=C*(3 if n==1 else 4)
        return [f'"\\{n}\\0".b<<c.size'+extra,f'[{n}].pack("{S}")<<c.size'+extra,
                f'[{n},0,c.size{more}].pack("{r}")',f'[{n},0,c.size{more}].pack("{C}*")',
                f'[{n},c.size{more}].pack("{S}{r[2:]}")',f'"".b<<{n}<<0<<c.size'+extra,
                f'[{n},0].pack("{C}{C}")<<c.size'+extra][tail]+'<<c'
    p=[r'"\0"*b',f'[0].pack("{C}")*b',f'[0].pack("i")[0,b]',f'([0]*b).pack("{C}*")',f'[0,0].pack("{C}{C}")[0,b]'][pad]
    short=prefix(1);long=prefix(3)+'<<'+p
    final=['b>2?'+short+':'+long,'b<3?'+long+':'+short,'b==3?'+short+':'+long][flip]
    return (s[:s.index('$><<')]+'$><<('+final+')}').encode()
def search(n,d):
    rng=random.Random(739);d=P(d);d.mkdir(exist_ok=True)
    dims=[5,7,5,3,2,3,6]
    zero=[0]*7
    assert generate(zero)==BASE.encode()
    seeds=[[h,t,p,0,0,0,0] for p,h,t in product(range(5),range(5),range(7))]
    best=581;pool=[];seen=set()
    with cf.ThreadPoolExecutor(3) as executor,open(d/'ledger.jsonl','a') as log:
        while len(seen)<n:
            batch={}
            for _ in range(900):
                if len(batch)>=12:break
                if seeds:v=seeds.pop(0)
                else:
                    v=rng.choice(pool)[1].copy()
                    for j in rng.sample(range(7),rng.choice([1,2,2,3])):
                        v[j]=rng.randrange(dims[j])
                s=generate(v)
                if s in seen:continue
                batch[s]=v;seen.add(s)
            if not batch:break
            for s,b in sorted(zip(batch,executor.map(encode,batch)),key=lambda a:len(a[1])):
                v=batch[s];row=(len(b),v)
                if len(b)<best:
                    try:publish(s,b,d)
                    except ValueError as e:print('failed',v,str(e)[:80]);continue
                    best=len(b)
                pool.append(row);print(json.dumps(row),file=log,flush=True)
            rng.shuffle(pool);pool.sort(key=lambda a:a[0]);pool=pool[:12]
            print(len(seen),best,flush=True)
if __name__=='__main__':search(int(sys.argv[1]),sys.argv[2])
