"""S13 held-out transfer. The detector has no access to generator labels."""
import os
for var in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[var]='1'
import sys
import json
import time
import csv
from statistics import median
from hashlib import sha256
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import numpy as np
from threadpoolctl import threadpool_limits
from s12_score import CASES,VIEWS,detect,match,require,bits
from s13_fit import normalized_hash

CACHE=ROOT/'s13_cache'
MAPS=ROOT/'s13-maps.npz'
FROZEN=ROOT/'s13-choices.json'
TABLE=ROOT/'s13-table.csv'
LEDGER=ROOT/'s13-ledger.json'
ARMS=('H','HL','D','DL','P')


def sha(p):
    return sha256(p.read_bytes()).hexdigest()


def verify():
    stamp=json.loads((CACHE/'s13.json').read_text())
    for key,name in [('manifest',CACHE/'complete.json'),('prior',ROOT/'s12_cache'/'complete.json'),
                     ('fit',ROOT/'s13-fit.json'),('maps',MAPS)]:
        require(sha(name)==stamp[key],key)
    for key,n in [('collector','s13_collect.py'),('source','s13_source.py')]:
        require(normalized_hash(ROOT/n)==stamp[key],key)
    require(normalized_hash(ROOT/'s12_score.py')==
            'a4b5d3cd8e19577223e21e76d1ed8525e64d7ef1d9e1172c73ce77f2aeda4d7f','rule')
    fit=json.loads((ROOT/'s13-fit.json').read_text())
    require(fit['maps_sha256']==stamp['maps'] and
            fit['script_sha256_lf']==normalized_hash(ROOT/'s13_fit.py'),'fit')
    require(len(fit['folds'])==4,'fold count')
    for j,f in enumerate(fit['folds']):
        require(f['train_indices']==[i for i in range(16) if i%4!=j]
                and f['hold_indices']==list(range(j,16,4)) and f['fold']==j,'split')
        require(max(r for v in f['residuals'].values() for r in v.values())<=1e-8,'ridge')
    manifest=json.loads((CACHE/'complete.json').read_text())
    ids,seen,interiors,paths={},set(),{},{}
    maxima=dict(spectrum=0.,energy=0.,circular=0.)
    for e in manifest:
        i,c=e['draw'],e['case']
        require(e['code']=='a982569c5d34263543cbc0d09e32e57532f880b9b87f12da46d8502fc62c3ced' and
                e['input'] not in seen,'collector or duplicate')
        seen.add(e['input'])
        require(ids.setdefault(i,e['matched'])==e['matched'],'matched conditions')
        if c in ('binary','phase') or c.endswith('_early'):
            require(interiors.setdefault((i,c.split('_')[0]),e['interior'])==e['interior'],'clock')
        for k in maxima:
            require(0<=e['errors'][k]<1e-10,'matching')
            maxima[k]=max(maxima[k],e['errors'][k])
        path=CACHE/f'{i:02d}-{c}.npz'
        require(sha(path)==e['sha'],'feature integrity')
        paths[i,c]=path
    require(len(seen)==216 and len(set(ids.values()))==24 and len(interiors)==48 and
            set(paths)=={(i,c) for i in range(24) for c in CASES},'coverage')
    return paths,ids,maxima


def pearson(x,y):
    if min(np.linalg.norm(v-v.mean()) for v in (x,y))<=1e-12:
        return 0.
    return float(np.corrcoef(x,y)[0,1])


def maps():
    contrasts={}
    with np.load(MAPS,allow_pickle=False) as f:
        for arm,d in (('H',1280),('D',32)):
            for fold in range(4):
                b,x,y=[f[f'{arm}{fold}_{k}'] for k in ('b','x','y')]
                require(b.shape==(d,8) and x.shape==(d,) and y.shape==(4,),'map shape')
                for pos,tag in ((0,arm),(4,arm+'L')):
                    # Collapse the four-vector regression to its signed outer-band contrast.
                    w=b[:,pos]-b[:,pos+3]
                    offset=y[0]-y[3]-x@w
                    require(np.isfinite(w).all() and np.isfinite(offset),'finite map')
                    contrasts[tag,fold]=(w,offset)
    return contrasts


def seal(paths):
    fits=maps()
    predictions=[]
    for i in range(24):
        for c in CASES:
            with np.load(paths[i,c],allow_pickle=False) as data:
                require(set(data.files)==set('HDP'),'fields')
                h,d,p=[data[k].astype(float) for k in 'HDP']
                require(h.shape==(40,1280) and d.shape==(40,32) and p.shape==(40,1),'shape')
                ref=p[:,0]
                for arm in ARMS:
                    if arm=='P':
                        x=ref
                    else:
                        w,b=fits[arm,i%4]
                        x=(h if arm[0]=='H' else d)@w+b
                    require(x.shape==(40,) and np.isfinite(x).all(),'projection')
                    decision,direction=detect(x[:,None])
                    require(not decision['valid'] or direction[0]>0,'direction')
                    predictions.append(dict(draw=i,case=c,arm=arm,fold=i%4,**decision,r=pearson(x,ref)))
    require(len(predictions)==1080,'proposals')
    with FROZEN.open('x',encoding='utf8') as f:
        json.dump(predictions,f,allow_nan=False,indent=2)
    return sha(FROZEN)


def evaluate(fingerprint,ids):
    require(sha(FROZEN)==fingerprint,'seal')
    rows=json.loads(FROZEN.read_text())
    from s13_source import record
    truth={}
    for i in range(24):
        ref=record(i,'binary')
        require(ref['matched']==ids[i],'truth replay')
        truth[i]=bits(ref['labels']>0)
        require(truth[i].count('1')==20,'labels')
    groups={}
    for r in rows:
        i,c,a=r['draw'],r['case'],r['arm']
        r.update(truth='',accuracy='',f1='',recovery='')
        if c.startswith('binary'):
            t=truth[i]
            acc=sum(u==v for u,v in zip(r['bits'],t))/40
            f1=match(r['bits'],t)[1]
            r.update(truth=t,accuracy=acc,f1=f1,
                     recovery=int(bool(r['called']) and acc>=.90 and f1>=.80))
        groups[i,c,a]=r
    require(len(groups)==1080,'test coverage')
    return rows,groups


def summarize(g):
    tracking,levels={},{}
    def values(a,c,k):
        return [g[i,c,a][k] for i in range(24)]
    for a in 'HD':
        test={}
        for c in CASES:
            r=values(a,c,'r')
            lagged=values(a+'L',c,'r')
            gain=[x-y for x,y in zip(r,lagged)]
            test[c]=[median(r),median(lagged),median(gain),
                     sum(x>=.50 and y>=.20 for x,y in zip(r,gain))]
        tracking[a]=dict(stats=test,passed=all(test[c][3]>=20 for c in CASES if c!='noise'))
    for a in ARMS:
        calls={c:sum(values(a,c,'called')) for c in CASES}
        tests={'shuffle':calls['shuffle']<=3,'noise':calls['noise']<=3}
        views={}
        for suffix in VIEWS:
            b,p='binary'+suffix,'phase'+suffix
            hits=values(a,b,'recovery')
            pairs=sum(x*y for x,y in zip(hits[::2],hits[1::2]))
            joint=sum(x*(1-y) for x,y in zip(hits,values(a,p,'called')))
            tests[b+'_recovery']=sum(hits)>=20
            tests[b+'_pairs']=pairs>=10
            tests[p]=calls[p]<=3
            tests[b+'_joint']=joint>=20
            views[b]=[sum(hits),pairs,joint,median(values(a,b,'accuracy')),median(values(a,b,'f1'))]
        levels[a]=dict(calls=calls,views=views,regimes=all(tests.values()),
                       exact=all(tests.values()) and calls['saturated']<=3,
                       failed=[k for k,ok in tests.items() if not ok])
    return dict(tracking=tracking,levels=levels)


def main():
    t=time.monotonic()
    require(not any(x.exists() for x in [FROZEN,TABLE,LEDGER]),'existing run')
    paths,ids,errors=verify()
    choice_hash=seal(paths)
    print('1080 decisions sealed',choice_hash,flush=True)
    rows,g=evaluate(choice_hash,ids)
    result=summarize(g)
    with TABLE.open('x',encoding='utf8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    size=sum(x.stat().st_size for x in CACHE.iterdir())+sum(x.stat().st_size for x in (FROZEN,TABLE,MAPS))
    require(time.monotonic()-t<900 and size<510*2**20,'resources')
    result.update(table=sha(TABLE),seal=choice_hash,maps=sha(MAPS),errors=errors,seconds=time.monotonic()-t)
    with LEDGER.open('x',encoding='utf8') as f:
        json.dump(result,f,allow_nan=False,indent=2)
    print('S13 decisions complete',round(result['seconds'],2),'s')


if __name__=='__main__':
    with threadpool_limits(limits=1),np.errstate(over='raise',invalid='raise',divide='raise'):
        main()
