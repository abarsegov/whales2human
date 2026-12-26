"""Audit the whole finite rotation family without a new WhAM pass."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[k]='2'
import csv
import json
from hashlib import sha256
from pathlib import Path
from statistics import median
from time import monotonic
import numpy as np
from scipy.linalg import solve
from threadpoolctl import threadpool_limits

ROOT=Path(__file__).resolve().parent
ARMS=('H','D')
FAMILIES=('switched','smooth','randomized')
CELLS=('grid_old','grid_new','free_old','free_new')
VIEWS=('pos','neg','difference')
SHA={
    "s13-maps.npz": "e6ce16e0fb28158101671b45952b88fbf1a6813c9bf8c090bf6e7d49204fd4c4",
    "s17-table.csv": "a363e18ac11f1fc1066874ae9b8318add3a063920d26dba36897df0251af0906",
    "s17_cache/complete.json": "9698325d36b27d90ad807caf464cd998f369fddf227bfd2680e4b73e20fffed3",
    "s13-fit.json": "b96cc0fb8bdb61f2964276b22963be39bea74f40fd2d6b838205faf45c3c9455"
}
ARCHIVE=ROOT/'s18-coefficients.npz'
FILES=['s18-'+x for x in ('targets.csv','rotations.csv','summary.csv','parts.csv','report.json')]


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def check(ok,why):
    if not ok:
        raise ValueError(why)


def close(x,y):
    np.testing.assert_allclose(x,y,atol=1e-8,rtol=0,equal_nan=False)


def save(n,rows):
    with (ROOT/FILES[n]).open('x',encoding='utf8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def training():
    fit=json.loads((ROOT/'s13-fit.json').read_text())
    check(fit['maps_sha256']==SHA['s13-maps.npz'] and len(fit['folds'])==4,'training map')
    data={}
    rotations=[]
    for fold,f in enumerate(fit['folds']):
        expected={(j,i) for i in range(16) if i%4!=fold for j in range(3)}
        keys={(e['family'],e['index']) for e in f['clean_archives']}
        check(f['fold']==fold and keys==expected and len(f['clean_archives'])==36,'split')
        for e in f['clean_archives']:
            j,i=e['family'],e['index']
            if (j,i) in data:
                check(data[j,i]['sha']==e['sha256'],'source identity')
                continue
            path=ROOT/'s4_cache'/f'f{j}-i{i:02d}-clean.npz'
            check(digest(path)==e['sha256'],'source hash')
            with np.load(path,allow_pickle=False) as a:
                x={k:a[k] for k in ARMS}
                y=a['I'][:,:,:4].astype(float)
            check(all(v.shape==(25,40,d) and np.isfinite(v).all() for v,d in
                      ((x['H'],1280),(x['D'],32),(y,4))),'training inputs')
            y-=y.mean(axis=2,keepdims=True)
            x['target']=y[:,:,0]-y[:,:,3]
            x['sha']=e['sha256']
            data[j,i]=x
            z=x['target']-x['target'].mean()
            for k in range(25):
                corr=float(np.sum(z*np.roll(z,-k,axis=0))/np.sum(z*z))
                check(abs(corr)<=1+1e-12,'autocorrelation')
                rotations.append(dict(family=FAMILIES[j],draw=i,shift=k,r=corr))
    check(len(data)==48 and len(rotations)==1200,'training coverage')
    return data,rotations


def coefficients(data):
    weights={}
    residuals=[]
    with np.load(ROOT/'s13-maps.npz',allow_pickle=False) as frozen:
        for fold in range(4):
            keys=[(f,i) for i in range(16) if i%4!=fold for f in range(3)]
            lab=np.stack([data[j]['target'] for j in keys])
            lab-=lab.mean()
            y=np.column_stack([np.roll(lab,-k,axis=1).reshape(-1) for k in range(25)])
            family=np.repeat([j[0] for j in keys],1000)
            # Six columns give three right-hand side parts at shifts 0 and 12.
            parts=[(family==f)*y[:,k] for k in (0,12) for f in range(3)]
            target=np.column_stack([y,*parts])
            for a in ARMS:
                name=a+str(fold)
                x=np.concatenate([data[j][a] for j in keys],dtype=np.float64)
                x=x.reshape(-1,x.shape[-1])
                mu=x.mean(axis=0)
                close(mu,frozen[name+'_x'])
                x-=mu
                gram=x.T@x/len(x)
                gram.flat[::len(gram)+1]+=.1*np.trace(gram)/len(gram)
                rhs=x.T@target/len(x)
                w=solve(gram,rhs,assume_a='pos')
                check(np.isfinite(w).all(),'coefficients')
                err=np.linalg.norm(gram@w-rhs,axis=0)/np.linalg.norm(rhs,axis=0)
                check(err.max()<=1e-8,'normal equations')
                residuals.append(float(err.max()))
                orig=frozen[name+'_b']
                for k,j,off in ((0,25,0),(12,28,4)):
                    close(w[:,k],orig[:,off]-orig[:,off+3])
                    close(w[:,j:j+3].sum(axis=1),w[:,k])
                weights[name]=w
                del x
    with ARCHIVE.open('xb') as f:
        np.savez(f,**weights)
    return digest(ARCHIVE),max(residuals)


def evaluate(seal):
    check(digest(ARCHIVE)==seal,'coefficient seal')
    with np.load(ARCHIVE,allow_pickle=False) as f:
        w=dict(f)
    manifest=json.loads((ROOT/'s17_cache'/'complete.json').read_text())
    paths={}
    for e in manifest:
        i,c=e['draw'],e['case']
        p=ROOT/'s17_cache'/f'{i:02d}-{c}.npz'
        check(digest(p)==e['sha'],'S17 cache')
        paths[i,c]=p
    check(len(paths)==len(manifest)==240,'cache size')
    rows,parts=[],[]
    for i in range(24):
        for cell in CELLS:
            tracks=[]
            for v in VIEWS[:2]:
                with np.load(paths[i,cell+'_'+v],allow_pickle=False) as a:
                    # Per-window centering cancels the ridge intercept for every rotation.
                    tracks.append([a[k].astype(float)@w[k+str(i%4)] for k in ARMS]+[a['P'].astype(float)])
            tracks.append([p-n for p,n in zip(*tracks)])
            for v,triplet in zip(VIEWS,tracks):
                ref=triplet[-1][:,0]
                ref=ref-ref.mean()
                denom=float(ref@ref)
                check(denom>1e-24,'constant reference')
                for arm,x in zip(ARMS,triplet):
                    x=x-x.mean(axis=0)
                    norms=np.linalg.norm(x[:,:25],axis=0)
                    check(norms.min()>1e-12,'constant projection')
                    num=ref@x
                    r=num[:25]/(np.sqrt(denom)*norms)
                    check(np.all(np.abs(r)<=1+1e-9),'correlations')
                    for k in range(1,25):
                        gain=float(r[0]-r[k])
                        rows.append(dict(arm=arm,shift=k,draw=i,cell=cell,view=v,r=float(r[0]),
                                         control=float(r[k]),gain=gain,hit=int(r[0]>=.50 and gain>=.20),
                                         scale=float(norms[k]/norms[0])))
                    if v=='difference':
                        for k,j in ((0,25),(12,28)):
                            close(num[j:j+3].sum(),num[k])
                            parts.append(dict(arm=arm,shift=k,draw=i,cell=cell,
                                              **dict(zip(FAMILIES,map(float,num[j:j+3]))),
                                              full=float(num[k]),denom=denom))
    check(len(rows)==13824 and len(parts)==384,'evaluation size')
    return rows,parts


def summarize(rows,parts,rot):
    table=[]
    report={}
    for name in FAMILIES:
        sub=[q['r'] for q in rot if q['family']==name and q['shift']==12]
        report[name]=[min(sub),median(sub),max(sub),sum(t>0 for t in sub)]
    for a in ARMS:
        by={}
        for k in range(1,25):
            sub=[r for r in rows if r['arm']==a and r['shift']==k]
            hits={c:set(range(24)) for c in CELLS}
            for x in sub:
                if not x['hit']:
                    hits[x['cell']].discard(x['draw'])
            stable=len(set.intersection(*hits.values()))
            paired=[x for x in sub if x['view']=='difference']
            rec=dict(arm=a,shift=k,**{c:len(v) for c,v in hits.items()},stable=stable,
                     passed=int(stable>=18 and min(map(len,hits.values()))>=20),
                     median_control=median(r['control'] for r in paired),
                     median_scale=median(r['scale'] for r in paired))
            table.append(rec)
            by[k]=rec
        slopes={}
        for k in (0,12):
            items=[r for r in parts if r['arm']==a and r['shift']==k]
            slopes[k]={key:sum(r[key] for r in items)/sum(r['denom'] for r in items)
                       for key in (*FAMILIES,'full')}
        report[a]=dict(published=by[12],slopes=slopes,passes=sum(r['passed'] for r in by.values()),
                       failures=[k for k,r in by.items() if not r['passed']],
                       ranges={key:[min(r[key] for r in by.values()),max(r[key] for r in by.values())]
                               for key in ['stable','median_control','median_scale']})
    return table,report


def main():
    start=monotonic()
    check(not ARCHIVE.exists() and not any((ROOT/p).exists() for p in FILES),'existing run')
    check(all(digest(ROOT/n)==s for n,s in SHA.items()),'input fingerprint')
    data,rot=training()
    sig,error=coefficients(data)
    del data
    print('S18 sealed coefficient bank',sig,flush=True)
    rows,parts=evaluate(sig)
    table,report=summarize(rows,parts,rot)
    for n,values in enumerate((rot,rows,table,parts)):
        save(n,values)
    elapsed=monotonic()-start
    size=ARCHIVE.stat().st_size+sum((ROOT/p).stat().st_size for p in FILES[:4])
    check(elapsed<900 and size<127*2**20,'resource budget')
    report.update(seal=sig,seconds=elapsed,error=error,hashes={n:digest(ROOT/n) for n in FILES[:4]})
    with (ROOT/FILES[-1]).open('x',encoding='utf8') as f:
        json.dump(report,f,indent=2,allow_nan=False)
    print('S18 results ready',round(elapsed,1),'seconds')


if __name__=='__main__':
    with threadpool_limits(limits=2),np.errstate(invalid='raise',divide='raise',over='raise'):
        main()
