from pathlib import Path as P
import json,sys,re,zipfile,hashlib
import check,assemble,search
def stamp(p):
    matches=set(re.findall(rb'jDC(\d{14})[cdhi]\d{10}',p.read_bytes()))
    assert len(matches)==1
    return matches.pop().decode()
def select():
    with zipfile.ZipFile('Silesia_B.zip') as z:
        base={n[:-5]:search.payload(z.read(n)) for n in z.namelist() if n.endswith('.zpaq')}
    base['mrest']=search.payload(P('resttext/mrest.zpaq').read_bytes())
    chosen={};costs=base.copy()
    for n in ('compact','tarpack','ooffice','office.rel','xml.p','icons','c2','dynamic','pdf','dickens.words','webster.words'):
        d=P('mix-'+n);f=d/'verified.json'
        if not f.exists():continue
        info=json.loads(f.read_text())
        assert check.sha(d/'data')==info['sha256']
        key='ooffice' if n=='office.rel' else n
        if info['bytes']<costs[key]:
            costs[key]=info['bytes'];chosen[key]=n
    changes={}
    for n in ('webster.words','icons','dickens.words','pdf','dynamic'):
        for f in sorted(P('runs').glob(n+'-*-full-*.json')):
            row=json.loads(f.read_text())
            key=row['id'][len(n)+1:-5]
            if row['filter'] or row['bytes']>=costs[n]:continue
            d=P('runs')/P(row['path']).parent.name/(n+'.zpaq')
            assert check.sha(d)==row['sha256']
            costs[n]=row['bytes'];chosen.pop(n,None)
            changes[n]={'path':str(d),'key':key,'stamp':stamp(d),'sha256':row['sha256']}
    return list(chosen.values()),changes
def main(dest):
    names,changes=select()
    print('Selected',names,changes,flush=True)
    assemble.make(dest,names,{n:d.pop('path') for n,d in changes.items()})
    a=P('resttext/mrest.zpaq')
    result=dict(name=dest.name,sha256=check.sha(dest),archive_bytes=dest.stat().st_size,rest=check.sha(a),rest_stamp=stamp(a),mixes={n:check.sha(P('mix-'+n)/'data') for n in names},zpaq=changes)
    dest.with_suffix('.recipe.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':main(P(sys.argv[1]))
