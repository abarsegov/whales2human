"""S12 fixed first-component readout. Freeze predictions before replaying labels."""
import os
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[key]='1'
import time
import json
import sys
import csv
from pathlib import Path
from hashlib import sha256
from statistics import median
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import numpy as np
from threadpoolctl import threadpool_limits

CACHE=ROOT/'s12_cache'
PICKS=ROOT/'s12-choices.json'
TABLE=ROOT/'s12-table.csv'
RESULT=ROOT/'s12-ledger.json'
CASES=('binary','phase','saturated','shuffle','noise','binary_B','phase_B','binary_early','phase_early')
VIEWS=('','_B','_early')
ARMS='HDP'
SOURCE='8c7a0f2d9370e2d4a09456ec238687a4f772b0490f9fc07b459b50c0438a719b'
COLLECTOR='a982569c5d34263543cbc0d09e32e57532f880b9b87f12da46d8502fc62c3ced'


def require(ok,why):
    if not ok:
        raise ValueError(why)


def digest(x):
    return sha256(x).hexdigest()


def verify():
    for filename,h in [('s12_source.py',SOURCE),('s12_collect.py',COLLECTOR)]:
        require(digest((ROOT/filename).read_text('utf8').encode())==h,'source')
    manifest=json.loads((CACHE/'complete.json').read_text())
    ids,raw,paths,interiors={},set(),{},{}
    maxima={k:0. for k in ('spectrum','energy','circular')}
    for e in manifest:
        i,c=e['draw'],e['case']
        require(e['code']==COLLECTOR and e['input'] not in raw,'provenance')
        raw.add(e['input'])
        require(ids.setdefault(i,e['matched'])==e['matched'],'draw mismatch')
        p=CACHE/f'{i:02d}-{c}.npz'
        require(digest(p.read_bytes())==e['sha'],'features')
        paths[i,c]=p
        if c.endswith('_early') or c in ('binary','phase'):
            require(interiors.setdefault((i,c.split('_')[0]),e['interior'])==e['interior'],'crop')
        for k in maxima:
            require(0<=e['errors'][k]<1e-10,'matching')
            maxima[k]=max(maxima[k],e['errors'][k])
    require(len(set(ids.values()))==24 and len(raw)==216 and len(interiors)==48
            and set(paths)=={(i,c) for i in range(24) for c in CASES},'coverage')
    return paths,ids,maxima


def bits(sign):
    return ''.join('1' if x else '0' for x in sign)


def edges(b):
    return [k for k in range(1,len(b)) if b[k]!=b[k-1]]


def detect(x):
    x=x.astype(np.float64)
    x-=x.mean(axis=0)
    vals,vectors=np.linalg.eigh(x@x.T)
    valid=bool(vals[-1]>1e-12 and vals[-1]-max(0.,vals[-2])>1e-10*vals[-1])
    if valid:
        axis=x.T@vectors[:,-1]
        axis/=np.linalg.norm(axis)
        if axis[np.argmax(abs(axis))]<0:
            axis*=-1
        scores=x@axis
        kurt=float(np.mean(scores**4)/np.mean(scores**2)**2)
        pred=bits(scores>=0)
    else:
        pred,kurt,axis='1'*40,0.,np.zeros(x.shape[1])
    cuts=len(edges(pred))
    return dict(valid=int(valid),bits=pred,kurtosis=kurt,cuts=cuts,
                called=int(valid and kurt<=1.5 and 3<=cuts<=12)),axis


def seal(paths):
    out=[]
    previous={}
    for i in range(24):
        for c in CASES:
            with np.load(paths[i,c],allow_pickle=False) as features:
                require(set(features.files)==set(ARMS),'keys')
                for arm,d in zip(ARMS,(1280,32,1)):
                    x=features[arm]
                    require(x.shape==(40,d) and np.isfinite(x).all(),'shape')
                    decision,axis=detect(x)
                    row=dict(draw=i,case=c,arm=arm,**decision,alignment='')
                    out.append(row)
                    if i%2==0:
                        previous[c,arm]=(axis,row)
                    else:
                        earlier,origin=previous.pop((c,arm))
                        dot=float(earlier@axis)
                        row['alignment']=origin['alignment']=int(dot>1e-12)-int(dot< -1e-12)
    require(len(out)==648 and not previous,'decisions')
    with PICKS.open('x',encoding='utf8') as f:
        json.dump(out,f,allow_nan=False,indent=2)
    return digest(PICKS.read_bytes())


def match(pred,truth):
    matches=sum(a==b for a,b in zip(pred,truth))
    acc=max(matches,40-matches)/40
    a,b=edges(pred),edges(truth)
    i=j=n=0
    while i<len(a) and j<len(b):
        if a[i]<b[j]-1:
            i+=1
        elif b[j]<a[i]-1:
            j+=1
        else:
            n+=1
            i+=1
            j+=1
    return acc,2*n/(len(a)+len(b)),1 if matches>=20 else -1


def score(seal_sha,ids):
    require(digest(PICKS.read_bytes())==seal_sha,'seal changed')
    rows=json.loads(PICKS.read_text())
    from s12_source import record
    truths={}
    for i in range(24):
        ref=record(i,'binary')
        require(ref['matched']==ids[i],'draw identity')
        truth=bits(ref['labels']>0)
        require(truth.count('1')==20 and len(edges(truth)) in (7,8),'truth')
        truths[i]=truth
    groups={}
    for r in rows:
        i,c,a=r['draw'],r['case'],r['arm']
        groups[i,c,a]=r
        r.update(truth='',accuracy='',f1='',oriented='',recovery='',transfer='')
        if c.startswith('binary'):
            t=truths[i]
            acc,f,ori=match(r['bits'],t)
            r.update(truth=t,accuracy=acc,f1=f,oriented=ori,
                     recovery=int(r['called'] and acc>=.90 and f>=.80))
            if i%2:
                other=groups[i-1,c,a]
                r['transfer']=other['transfer']=int(other['recovery'] and r['recovery']
                    and other['oriented']*ori*r['alignment']>0)
    return rows,groups


def summarize(g):
    summary={}
    for a in ARMS:
        calls={}
        med={}
        for c in CASES:
            rows=[g[i,c,a] for i in range(24)]
            calls[c]=sum(r['called'] for r in rows)
            med[c]=median(r['kurtosis'] for r in rows)
        basic={'shuffle':calls['shuffle']<=3,'noise':calls['noise']<=3}
        views={}
        for view in VIEWS:
            b,p='binary'+view,'phase'+view
            pos=[g[i,b,a] for i in range(24)]
            recovered=sum(r['recovery'] for r in pos)
            transfer=sum(r['transfer'] for r in pos[::2])
            joint=sum(int(r['recovery'] and not g[i,p,a]['called']) for i,r in enumerate(pos))
            basic[b+'_recovery']=recovered>=20
            basic[b+'_transfer']=transfer>=10
            basic[p]=calls[p]<=3
            basic[b+'_joint']=joint>=20
            views[b]=dict(recovery=recovered,transfer=transfer,joint=joint,
                          accuracy=median(r['accuracy'] for r in pos),f1=median(r['f1'] for r in pos))
        summary[a]=dict(calls=calls,median_k=med,views=views,
                        failed=[k for k,val in basic.items() if not val],
                        regimes=all(basic.values()),exact=all(basic.values()) and calls['saturated']<=3)
    return summary


def tests():
    truth='1111100000'*4
    p,z=detect(np.array([1. if x=='1' else -1. for x in truth])[:,None])
    require(p['bits']==truth and p['called']==1 and p['kurtosis']==1. and z[0]==1.,'binary')
    require(not detect(np.ones((40,3)))[0]['valid'],'constant')
    require(not detect(np.tile([1.,-1.],20)[:,None])[0]['called'],'alternating')
    require(match(truth,truth)==(1.,1.,1) and match('0000011111'*4,truth)==(1.,1.,-1),'polarity')
    require(match('0'*40,truth)==(.5,0.,1),'constant guess')
    print('Synthetic unit checks passed')


def main():
    start=time.monotonic()
    require(not any(p.exists() for p in (PICKS,TABLE,RESULT)),'existing score')
    paths,ids,errors=verify()
    frozen=seal(paths)
    print('648 proposals sealed',frozen,flush=True)
    rows,g=score(frozen,ids)
    summary=summarize(g)
    with TABLE.open('x',encoding='utf8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    size=sum(p.stat().st_size for p in CACHE.iterdir())+PICKS.stat().st_size+TABLE.stat().st_size
    require(size<511*2**20 and time.monotonic()-start<900,'budget')
    final=dict(summary=summary,errors=errors,seal=frozen,table=digest(TABLE.read_bytes()),
               seconds=time.monotonic()-start)
    with RESULT.open('x',encoding='utf8') as f:
        json.dump(final,f,allow_nan=False,indent=2)
    print('S12 scores written',round(final['seconds'],2),'s')


if __name__=='__main__':
    with threadpool_limits(limits=1),np.errstate(invalid='raise',divide='raise',over='raise'):
        tests()
        if len(sys.argv)==1:
            main()
        elif sys.argv[1:]!=['--self-test']:
            raise SystemExit('unexpected arguments')
