"""S15 exhaustive search for a repeated contrast sequence with two unknown starts."""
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

CACHE=ROOT/'s15_cache'
LIMITS=ROOT/'s15-limits.json'
PICKS=ROOT/'s15-picks.json'
TABLE=ROOT/'s15-table.csv'
OUT=ROOT/'s15-ledger.json'
SOURCE='809fd87e42d82e04c33d500979342b111812e49b4c72884aa59f06fd56ad4066'
COLLECTOR='c3b16932bc4d2c8c0619bbe569a7f2caac725e8cf571e20a80bbdc6e896f86eb'
MODEL='e6ce16e0fb28158101671b45952b88fbf1a6813c9bf8c090bf6e7d49204fd4c4'
from s15_check import ARMS,FORWARD,PAIRS,CASES
import math
CAL=('query','null')
TEST=CAL+FORWARD+tuple(PAIRS.values())+('qnoise','tnoise')


def verify():
    require(normalized_hash(ROOT/'s15_source.py')==SOURCE and
            normalized_hash(ROOT/'s15_collect.py')==COLLECTOR,'code')
    require(sha(ROOT/'s13-maps.npz')==MODEL,'S13 maps')
    ids,paths,seen,interiors={}, {},set(),{}
    for e in json.loads((CACHE/'complete.json').read_text()):
        i,c=e['draw'],e['case']
        require(e['code']==COLLECTOR and e['input'] not in seen,'provenance')
        seen.add(e['input'])
        stamp=(e['matched'],e['energy'],e['spectrum'])
        require(ids.setdefault(i,stamp)==stamp,'draw')
        require(all(0<=k<1e-10 for k in stamp[1:]),'source')
        if c in FORWARD[:1] or c=='reverse' or c.endswith('_early'):
            require(interiors.setdefault((i,c.split('_')[0]),e['interior'])==e['interior'],'crop')
        p=CACHE/f'{i:02d}-{c}.npz'
        require(sha(p)==e['sha'],'cache')
        paths[i,c]=p
    require(set(paths)=={(i,c) for i in range(43) for c in (CAL if i<19 else TEST)}
            and len(seen)==278 and len({x[0] for x in ids.values()})==43 and
            len(interiors)==48,'coverage')
    return paths,ids


def prefix(x):
    return np.pad(x.cumsum(0).cumsum(1),((1,0),(1,0)))


def squares(p,n):
    return p[n:,n:]-p[:-n,n:]-p[n:,:-n]+p[:-n,:-n]


def span_energy(x):
    auto=x@x.T
    return np.r_[0.,np.diag(auto).cumsum()],prefix(auto)


def norms(pre,n):
    trace,total=pre
    sq=trace[n:]-trace[:-n]-squares(total,n).diagonal()/n
    require(np.min(sq)>-1e-8,'negative energy')
    return np.sqrt(np.maximum(0.,sq))


def direct(x,y):
    a=x-x.mean(0)
    b=y-y.mean(0)
    u,v=np.linalg.norm(a),np.linalg.norm(b)
    r=0. if min(u,v)<=1e-12 else float(np.sum(a*b)/(u*v))
    return float(np.clip(r,-1.,1.))


def stat(n,r):
    return math.sqrt(n-3)*math.atanh(min(.999999,max(-.999999,r)))


def search(x,y,lo=12,hi=28):
    # Sum aligned bin inner products, subtract the product of local means.
    # Global centering is numerically helpful and cancels under span centering.
    a,b=x-x.mean(0),y-y.mean(0)
    xpre,ypre=span_energy(a),span_energy(b)
    gram=a@b.T
    pre=prefix(gram)
    traces=np.zeros_like(gram)
    best=-math.inf
    for n in range(1,hi+1):
        m=len(a)+1-n
        traces[:m,:m]+=gram[n-1:,n-1:]
        if n<lo:
            continue
        num=traces[:m,:m]-squares(pre,n)/n
        u,v=norms(xpre,n),norms(ypre,n)
        valid=(u[:,None]>1e-12)&(v[None,:]>1e-12)
        r=np.divide(num,u[:,None]*v[None,:],out=np.zeros_like(num),where=valid)
        require(np.isfinite(r).all() and abs(r).max()<=1.+1e-8,'correlation')
        clipped=np.clip(r,-.999999,.999999)
        q,t=map(int,np.unravel_index(clipped.argmax(),r.shape))
        score=stat(n,float(clipped[q,t]))
        if score>best:
            best=score
            win=(q,t,n,float(r[q,t]))
    q,t,n,r=win
    raw=direct(x[q:q+n],y[t:t+n])
    require(abs(raw-r)<1e-9,'direct winning correlation')
    return dict(q=q,t=t,length=n,r=raw,score=stat(n,raw))


def toy():
    rng=np.random.default_rng(15001)
    for width in (1,3,32):
        x,y=rng.normal(size=(2,14,width))
        result=search(x,y,5,11)
        candidates=[(stat(n,direct(x[q:q+n],y[t:t+n])),(q,t,n)) for n in range(5,12)
                    for q in range(15-n) for t in range(15-n)]
        score,indices=max(candidates,key=lambda item:item[0])
        require(tuple(result[k] for k in ('q','t','length'))==indices and
                abs(score-result['score'])<1e-9,'direct search')
    flat=np.ones((40,1))
    require(search(flat,flat)==dict(q=0,t=0,length=12,r=0.,score=0.),'ties')
    print('Direct enumeration and tied constant controls passed')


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
    cut={a:-math.inf for a in ARMS}
    for i in range(43):
        if i==19:
            with LIMITS.open('x',encoding='utf8') as f:
                json.dump(cut,f,indent=2,allow_nan=False)
            limit_sha=sha(LIMITS)
            cut=json.loads(LIMITS.read_text())
        group={k:features(paths[i,k],i,fits) for k in (CAL if i<19 else TEST)}
        for c in (('null',) if i<19 else CASES):
            x,y=('qnoise','tnoise') if c=='noise' else ('query',c)
            for a in ARMS:
                p=search(group[x][a],group[y][a])
                rows.append(dict(draw=i,arm=a,case=c,**p))
                if i<19:
                    cut[a]=max(cut[a],p['score'])
    require(len(rows)==1477 and sha(LIMITS)==limit_sha,'coverage or threshold')
    for r in rows:
        r['threshold']=cut[r['arm']]
        r['called']=int(r['score']>r['threshold'])
    with PICKS.open('x',encoding='utf8') as f:
        json.dump(rows,f,allow_nan=False)
    return sha(PICKS),limit_sha


def overlap(a,b,n,m):
    return max(0,min(a+n,b+m)-max(a,b))/(max(a+n,b+m)-min(a,b))


def replay(ids,h):
    require(sha(PICKS)==h,'seal')
    rows=json.loads(PICKS.read_text())
    from s15_source import records
    truth={}
    for i in range(19,43):
        sample=records(i)
        require(sample['query']['matched']==ids[i][0],'truth replay')
        truth[i]=sample['truth']
    for x in rows:
        x.update(truth_q='',truth_t='',truth_length='',iou='',localized='')
        if x['case'] in FORWARD:
            a,b,m=truth[x['draw']]
            q,t,n=x['q'],x['t'],x['length']
            pair=min(overlap(q,a,n,m),overlap(t,b,n,m))
            err=max(abs(q-a),abs(t-b),abs(q+n-a-m),abs(t+n-b-m))
            x.update(truth_q=a,truth_t=b,truth_length=m,iou=x['called']*pair,
                     localized=x['called']*int(err<=2))
    with TABLE.open('x',encoding='utf8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    return rows


def summarize(rows):
    out={}
    for a in ARMS:
        g={c:[r for r in rows if r['arm']==a and r['case']==c and r['draw']>=19] for c in CASES}
        require(all([r['draw'] for r in group]==list(range(19,43)) for group in g.values()),'pairs')
        calls={c:sum(r['called'] for r in group) for c,group in g.items()}
        tests={c+'_calls':n>=20 if c in FORWARD else n<=3 for c,n in calls.items()}
        rank,loc,joint,iou={},{},{},{}
        for c in FORWARD:
            f,b=g[c],g[PAIRS[c]]
            rank[c]=sum(x['score']>y['score'] for x,y in zip(f,b))
            loc[c]=sum(x['localized'] for x in f)
            joint[c]=sum(x['localized']*(1-y['called']) for x,y in zip(f,b))
            iou[c]=median(x['iou'] for x in f)
            tests[c+'_location']=loc[c]>=18
            tests[c+'_paired']=joint[c]>=18
            tests[c+'_overlap']=iou[c]>=.70
        stable=sum(all(g[c][i]['localized'] for c in FORWARD) for i in range(24))
        tests['stable']=stable>=18
        out[a]=dict(ranked=rank,calls=calls,localized=loc,joint=joint,median_iou=iou,
                    stable=stable,rank_pass=min(rank.values())>=20,detect_pass=all(tests.values()),
                    failed=[k for k,v in tests.items() if not v])
    return out


def main():
    start=time.monotonic()
    require(not any(p.exists() for p in (OUT,LIMITS,PICKS,TABLE)),'existing results')
    paths,ids=verify()
    seal,lim=freeze(paths)
    print('1477 proposals sealed',seal,flush=True)
    rows=replay(ids,seal)
    result=dict(summary=summarize(rows),thresholds=json.loads(LIMITS.read_text()),
                seal=seal,limits=lim,table=sha(TABLE),energy=max(r[1] for r in ids.values()),
                spectrum=max(r[2] for r in ids.values()),seconds=time.monotonic()-start)
    size=sum(p.stat().st_size for p in list(CACHE.iterdir())+[PICKS,TABLE,LIMITS])
    require(size<510*2**20 and result['seconds']<900,'resources')
    with OUT.open('x',encoding='utf8') as f:
        json.dump(result,f,allow_nan=False,indent=2)
    print('S15 complete',round(result['seconds'],2),'s')


if __name__=='__main__':
    with threadpool_limits(limits=1),np.errstate(over='raise',invalid='raise',divide='raise'):
        toy()
        if len(sys.argv)==1:
            main()
        elif sys.argv[1:]!=['--self-test']:
            raise SystemExit('unexpected arguments')
