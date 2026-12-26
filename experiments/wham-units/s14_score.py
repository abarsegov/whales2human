"""S14 fixed edge scores. No labels or cuts are inputs to the selector."""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[k]='1'
import sys
from pathlib import Path
import json
import csv
import time
from statistics import median
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import numpy as np
from s13_score import maps,sha,normalized_hash,require
from threadpoolctl import threadpool_limits

CACHE=ROOT/'s14_cache'
LIMITS=ROOT/'s14-limits.json'
PICKS=ROOT/'s14-picks.json'
TABLE=ROOT/'s14-table.csv'
OUT=ROOT/'s14-ledger.json'
SOURCE='bdb60f0785e34803294ef17a01c8b4cfda4de59803e014dec1fa04031975fb65'
COLLECTOR='d4a51ef1ca53e9fd8a228d01ade141d656b3051364ba244e149cf788847510a1'
MODEL='e6ce16e0fb28158101671b45952b88fbf1a6813c9bf8c090bf6e7d49204fd4c4'
CAL=('broad','flat','noise')
VIEWS=('','_B','_early')
TEST=('sharp','broad','flat','noise','sharp_B','broad_B','sharp_early','broad_early')
ARMS=('U','V','H','HL','D','DL','P')
EDGES=np.arange(4,37)


def verify():
    require(normalized_hash(ROOT/'s14_source.py')==SOURCE and
            normalized_hash(ROOT/'s14_collect.py')==COLLECTOR,'code')
    require(sha(ROOT/'s13-maps.npz')==MODEL,'S13 coefficients')
    manifest=json.loads((CACHE/'complete.json').read_text())
    ids,paths,previous,seen={},{},{},set()
    for e in manifest:
        i,c=e['draw'],e['case']
        require(e['code']==COLLECTOR and e['input'] not in seen,'provenance')
        seen.add(e['input'])
        stamp=(e['matched'],e['twins'],e['clearance'],e['energy'])
        require(ids.setdefault(i,stamp)==stamp,'draw')
        require(e['clearance']>0 and 0<=e['energy']<1e-10,'source invariants')
        if c in ('sharp','broad') or c.endswith('_early'):
            require(previous.setdefault((i,c.split('_')[0]),e['interior'])==e['interior'],'crop')
        path=CACHE/f'{i:02d}-{c}.npz'
        require(sha(path)==e['sha'],'cache')
        paths[i,c]=path
    require(set(paths)=={(i,c) for i in range(43) for c in (CAL if i<19 else TEST)}
            and len(seen)==249 and len({x[0] for x in ids.values()})==43,'coverage')
    return paths,ids


def edge_scores(x):
    blocks=x[EDGES[:,None]+np.arange(-4,4)]
    total=np.square(blocks-blocks.mean(axis=1,keepdims=True)).sum(axis=(1,2))
    difference=blocks[:,:4].mean(1)-blocks[:,4:].mean(1)
    between=2*np.square(difference).sum(1)
    scores=np.divide(between,total,where=total>1e-12,out=np.zeros_like(total))
    require(np.isfinite(scores).all() and np.all((scores>=0)&(scores<=1+1e-12)),'score')
    return scores.tolist()


def choose(scores,limit):
    keep=[]
    for k in np.argsort(-np.asarray(scores),kind='stable'):
        j=int(k)+4
        if scores[k]>limit and all(abs(j-other)>=4 for other in keep):
            keep.append(j)
    return sorted(keep)


def features(path,i,fits):
    with np.load(path,allow_pickle=False) as z:
        require(set(z.files)==set('HDP'),'unexpected fields')
        u,v,p=(z[a].astype(np.float64) for a in 'HDP')
    require(all(x.shape==(40,d) and np.isfinite(x).all() for x,d in
                [(u,1280),(v,32),(p,1)]),'features')
    out={'U':u,'V':v,'P':p}
    for a in ('H','HL','D','DL'):
        w,b=fits[a,i%4]
        out[a]=((u if a[0]=='H' else v)@w+b)[:,None]
    return out


def freeze(paths):
    fits=maps()
    rows=[]
    lim={arm:0. for arm in ARMS}
    for i in range(43):
        if i==19:
            with LIMITS.open('x',encoding='utf8') as out:
                json.dump(lim,out,allow_nan=False,indent=2)
            digest=sha(LIMITS)
            lim=json.loads(LIMITS.read_text())
        for c in (CAL if i<19 else TEST):
            inputs=features(paths[i,c],i,fits)
            for a in ARMS:
                values=edge_scores(inputs[a])
                if i<19:
                    lim[a]=max(lim[a],max(values))
                rows.append(dict(draw=i,case=c,arm=a,scores=values))
    require(sha(LIMITS)==digest and len(rows)==1743,'limits or coverage')
    for r in rows:
        r['threshold']=lim[r['arm']]
        r['picks']=choose(r['scores'],r['threshold'])
    with PICKS.open('x',encoding='utf8') as out:
        json.dump(rows,out,allow_nan=False)
    return sha(PICKS),digest


def metrics(scores,chosen,truth):
    s=np.asarray(scores)
    refs=np.asarray(truth)
    base=s[(abs(EDGES[:,None]-refs).min(axis=1)>=3)]
    require(base.size>0,'no reference background')
    dif=s[refs-4,None]-base
    auc=float(((dif>0)+0.5*(dif==0)).mean())
    # Both sets are spaced at least four bins apart, so matches are unique.
    hits=sum(min(abs(j-t) for t in truth)<=1 for j in chosen)
    return auc,2*hits/(len(chosen)+len(truth))


def replay(ids,signature):
    require(sha(PICKS)==signature,'sealed decisions')
    rows=json.loads(PICKS.read_text())
    from s14_source import records
    truth={}
    for i in range(19,43):
        rec=records(i)
        match,twins,gap,err=ids[i]
        require(match==rec['sharp']['matched'] and gap==rec['clearance'] and
                err==rec['energy_error'],'latent replay')
        from hashlib import sha256
        for k,d in zip('ab',twins):
            require(sha256(rec['sharp'][k].tobytes()).hexdigest()==d==
                    sha256(rec['twin'][k].tobytes()).hexdigest(),'input identity')
        t=rec['edges']
        require(2<=len(t)<=4 and np.all(np.diff(t)>=9) and t.min()>=5 and t.max()<=35,'edges')
        truth[i]=t.tolist()
    for r in rows:
        r.update(truth=[],auc='',f1='')
        if r['draw']>=19 and r['case'].split('_')[0] in ('sharp','broad'):
            r['truth']=truth[r['draw']]
            r['auc'],r['f1']=metrics(r['scores'],r['picks'],r['truth'])
    with TABLE.open('x',encoding='utf8',newline='') as out:
        writer=csv.DictWriter(out,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        for r in rows:
            writer.writerow({k:' '.join(map(str,v)) if isinstance(v,list) else v for k,v in r.items()})
    return rows


def summarize(rows):
    test={(r['arm'],r['case'],r['draw']):r for r in rows if r['draw']>=19}
    require(len(test)==1344,'test coverage')
    result={}
    for arm in ARMS:
        groups={c:[test[arm,c,i] for i in range(19,43)] for c in TEST}
        calls={c:sum(bool(r['picks']) for r in g) for c,g in groups.items()}
        tests={c:calls[c]<=3 for c in ('flat','noise')}
        views={}
        for suffix in VIEWS:
            s,b='sharp'+suffix,'broad'+suffix
            x,y=groups[s],groups[b]
            ok=sum(r['f1']>=.8 for r in x)
            joint=sum(r['f1']>=.8 and not p['picks'] for r,p in zip(x,y))
            tests[s]=ok>=20
            tests[b]=calls[b]<=3
            tests[s+'_joint']=joint>=20
            views[s]=dict(auc=median(r['auc'] for r in x),high=sum(r['auc']>=.8 for r in x),
                          slow_auc=median(r['auc'] for r in y),slow_high=sum(r['auc']>=.8 for r in y),
                          f1=median(r['f1'] for r in x),ok=ok,joint=joint)
        stable=sum(all(groups[s][j]['f1']>=.8 for s in views) for j in range(24))
        tests['stable']=stable>=20
        result[arm]=dict(views=views,calls=calls,stable=stable,
                         ranking=all(v['high']>=20 for v in views.values()),detection=all(tests.values()),
                         failed=[k for k,v in tests.items() if not v])
    return result


def toy():
    x=np.r_[np.zeros(20),np.ones(20)][:,None]
    z=edge_scores(x)
    require(choose(z,.9)==[20] and choose(z,1.)==[] and max(edge_scores(0*x))==0,'step')
    require(choose([1.]*33,.9)==list(range(4,37,4)),'ties')
    require(metrics(z,[21],[20])==(1.,1.),'scoring')
    print('Step, ties, constant input and tolerance passed')


def main():
    start=time.monotonic()
    require(not any(p.exists() for p in (OUT,LIMITS,PICKS,TABLE)),'existing results')
    paths,ids=verify()
    seal,lim=freeze(paths)
    print('1743 decisions sealed',seal,flush=True)
    rows=replay(ids,seal)
    test=[ids[i] for i in range(19,43)]
    result=dict(summary=summarize(rows),thresholds=json.loads(LIMITS.read_text()),seal=seal,
                limits=lim,table=sha(TABLE),min_clearance=min(t[2] for t in test),
                max_error=max(t[3] for t in ids.values()),seconds=time.monotonic()-start)
    size=sum(p.stat().st_size for p in list(CACHE.iterdir())+[PICKS,TABLE,LIMITS])
    require(size<510*2**20 and result['seconds']<900,'resource budget')
    with OUT.open('x',encoding='utf8') as out:
        json.dump(result,out,allow_nan=False,indent=2)
    print('S14 complete',round(result['seconds'],2),'s')


if __name__=='__main__':
    with threadpool_limits(limits=1),np.errstate(over='raise',invalid='raise',divide='raise'):
        toy()
        if len(sys.argv)==1:
            main()
        elif sys.argv[1:]!=['--self-test']:
            raise SystemExit('unexpected arguments')
