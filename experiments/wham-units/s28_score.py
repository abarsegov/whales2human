"""Score only sealed S28 trajectories. All times are integer numerators."""
import csv
import json
import sys
from pathlib import Path
import time
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import s28_source as src
from s28_select import DATA,LOCK,ARMS,CASES,VIEWS,DEN,sha

TABLE=ROOT/'s28-table.csv'
SUMMARY=ROOT/'s28-summary.csv'
LEDGER=ROOT/'s28-ledger.json'


def events(draw,c):
    if c=='Noise':
        return np.empty(0,dtype=np.int64),np.empty(0,dtype=np.int64)
    t,z=src.latent(draw)
    inside=(t>=96000)&(t<160000)
    return t[inside]*DEN,np.sign(z[c][inside]).astype(int)


def measure(t,z,k,y):
    centers,truth=y
    where=np.flatnonzero(k)
    signs=np.where(z[where,1]>=0,1,-1)
    gap=np.abs(centers[:,None]-t[None,:])
    matches=gap[:,where]<=2*768*16000
    assert np.max(matches.sum(1),initial=0)<=1 and np.max(matches.sum(0),initial=0)<=1
    good=matches&(truth[:,None]==signs[None,:])
    switches=signs[1:]!=signs[:-1]
    actual=int(np.count_nonzero(np.diff(truth)))
    proposed=int(switches.sum())
    hits=int((good[:-1,:-1]&good[1:,1:]&switches[None,:]).sum())
    supplied=np.where(z[gap.argmin(axis=1),1]>=0,1,-1)
    oracle=int(np.count_nonzero(supplied==truth))
    n,m=len(truth),len(where)
    common,right=int(matches.sum()),int(good.sum())
    def f1(x,den):
        return 2*x/den if den else 1.
    return dict(actual=n,peaks=m,matched=common,correct=right,changes=actual,proposed=proposed,
                hits=hits,oracle=oracle,timing=f1(common,n+m),marked=f1(right,n+m),
                switch=f1(hits,actual+proposed))


def summarize(rows):
    out=[]
    idx={(r['arm'],r['case'],r['view'],r['draw']):r for r in rows}
    assert len(idx)==1152
    for arm in ARMS:
        def group(case,field):
            return np.array([[idx[arm,case,v,i][field] for v in VIEWS] for i in range(24,48)])
        flat=int(((group('Flat','marked')>=.90)&(group('Flat','proposed')==0)).all(1).sum())
        noise=(group('Noise','peaks')>0).sum(0)
        result=[]
        intersection=np.ones(24,dtype=bool)
        for c in CASES[:2]:
            flags={f:(group(c,f)>=cut).all(1) for f,cut in [('timing',.90),('marked',.90),('switch',.80)]}
            joint=flags['timing'] & flags['marked'] & flags['switch']
            intersection &= joint
            assert group(c,'actual').min()>0
            diagnostic=(10*group(c,'oracle')>=9*group(c,'actual')).all(1)
            result.append(dict(arm=arm,case=c,**{f:int(g.sum()) for f,g in flags.items()},
                               oracle=int(diagnostic.sum()),joint=int(joint.sum()),flat_ok=flat,
                               **{'noise_'+v:int(count) for v,count in zip(VIEWS,noise)}))
        for row in result:
            row.update(paired=int(intersection.sum()),
                       passed=int(intersection.sum()>=20 and flat>=20 and max(noise)<=3))
            out.append(row)
    return out


def save(path,rows):
    with path.open('x',newline='',encoding='utf8') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def main():
    start=time.process_time()
    assert not any(p.exists() for p in (TABLE,SUMMARY,LEDGER))
    lock=json.loads(LOCK.read_text())
    assert sha(DATA)==lock['data']
    with np.load(DATA,allow_pickle=False) as f:
        pred,keep,ticks=f['pred'],f['keep'],f['ticks']
        assert tuple(f['arms'])==ARMS and tuple(f['cases'])==CASES and tuple(f['views'])==VIEWS
    rows=[]
    for i in range(24):
        for c,case in enumerate(CASES):
            y=events(24+i,case)
            for v,view in enumerate(VIEWS):
                n=lock['frames'][v]
                for a,arm in enumerate(ARMS):
                    counts=measure(ticks[v,:n],pred[i,c,v,a,:n],keep[i,c,v,a,:n],y)
                    rows.append(dict(draw=i+24,case=case,view=view,arm=arm,**counts))
    save(TABLE,rows)
    save(SUMMARY,summarize(rows))
    cpu=time.process_time()-start
    files=[*ROOT.glob('s28-*.*'),*(ROOT/'s28_cache').iterdir()]
    size=sum(p.stat().st_size for p in files)
    assert cpu<120 and size<500*2**20
    with LEDGER.open('x') as f:
        json.dump(dict(cpu=cpu,bytes=size,table=sha(TABLE),summary=sha(SUMMARY),lock=sha(LOCK)),f,indent=2)
    print('S28 scored',len(rows),'tracks after lock, CPU seconds',round(cpu,3))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    main()
