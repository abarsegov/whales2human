"""S65. Post-lock explanatory counts and the exact drift decomposition."""
from pathlib import Path
import numpy as np
import sys,csv,json,time
from statistics import median
from collections import Counter
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s65_predict import load,SEAL,LOCK,PRED
from s65_source import sha,MODES,PRIMARY,CASES,ARMS
from s65_cross import reference
from s61_predict import part
LEDGER=ROOT/'s65-ledger.json'


def read(name):
    with (ROOT/('s65-'+name+'.csv')).open(newline='') as f:
        return list(csv.DictReader(f))


def contrasts(mats,k):
    """All arguments refer to the same receiver and waveform."""
    x,y=mats[:2]
    u,v=mats[k:k+2]
    a,b=x-y,u-v
    dx,du=np.vdot(a,a)/2,np.vdot(b,b)/2
    c=np.vdot(a,b)/4
    baseline=(dx+du)/4
    raw=np.vdot(a+b,a+b)/8
    assert abs(raw-baseline-c)<1.e-10
    m=(x+u)/np.linalg.norm(x+u)
    n=(y+v)/np.linalg.norm(y+v)
    post=np.vdot(m-n,m-n)/2
    return np.array([dx,du,baseline,c,raw,post],float)


def breakdown(d,a,index,bank,records,scenes):
    if not all(float(scenes[d,a,m]['drift'])>=0 for m in MODES):
        return
    accum=np.zeros((2,6))
    for c in PRIMARY:
        for r in (0,1):
            mats=[]
            for s in (0,34,6966,7000,7105,7139):
                i=index[d,c,r,s]
                x=part(bank,a,i)
                assert len(x)==900
                mats.append(reference([x.reshape(30,30)]))
            for j in range(2):
                accum[j]+=contrasts(mats,2+2*j)
    for i,m in enumerate(('Near','Half')):
        x,z,base,cross,before,after=accum[i]/6
        assert abs(x-float(scenes[d,a,'One']['drift']))<1e-8
        assert abs(after-float(scenes[d,a,m]['drift']))<1e-8
        assert base>1e-12 and -1.000001<=cross/base<=1.000001
        records.append(dict(draw=d,arm=a,mode=m,single=x,auxiliary=z,uncorrelated=base,
                            cross=cross,relative=cross/base,before=before,after=after))


def counts(a,m,idx,scenes):
    results={}
    for c in CASES:
        tally=Counter()
        for d in range(24):
            for r in (0,1):
                x,y=[idx[d,a,m,c,r,s] for s in (0,34)]
                if min(int(t['ready']) for t in (x,y))==0:
                    k='incompatible'
                elif x['call']!=y['call']:
                    k='flip'
                elif x['call']=='1':
                    k='both'
                else:
                    k='neither'
                tally[k]+=1
        assert sum(tally.values())==48
        results[c]={k:tally[k] for k in ('incompatible','flip','both','neither')}
    assert sum(results[c]['incompatible']+results[c]['flip'] for c in PRIMARY)==sum(
        int(scenes[d,a,m]['changes']) for d in range(24))
    return results


def main(check):
    start=time.process_time()
    ledger=json.loads(LEDGER.read_text())
    assert ledger['lock']==sha(LOCK)
    assert json.loads(LOCK.read_text())==dict(seal=sha(SEAL),predictions=sha(PRED))
    assert all(sha(ROOT/k)==v for k,v in ledger['files'].items())
    bank=load()
    truth=ROOT/'s65-truth.json'
    assert sha(truth)==json.loads(SEAL.read_text())['truth']
    index={(q['draw'],q['case'],q['receiver'],q['shift']):q['row'] for q in json.loads(truth.read_text())}
    idx={(int(t['draw']),t['arm'],t['mode'],t['case'],int(t['receiver']),int(t['shift'])):t
         for t in read('records')}
    scenes={(int(t['draw']),t['arm'],t['mode']):t for t in read('scenes')}
    assert len(index)==1728 and len(idx)==10368 and len(scenes)==432
    values=[]
    decomposed={}
    for a in 'HJDK':
        for d in range(24):
            breakdown(d,a,index,bank,values,scenes)
        decomposed[a]={}
        for m in ('Near','Half'):
            v=[q for q in values if q['arm']==a and q['mode']==m]
            stats={k:float(median([q[k] for q in v])) if v else None
                   for k in ('single','auxiliary','uncorrelated','cross','relative','before','after')}
            stats.update(n=len(v),negative=sum(int(q['cross']<0) for q in v))
            decomposed[a][m]=stats
    transitions={a:{m:counts(a,m,idx,scenes) for m in MODES} for a in ARMS}
    result=dict(decomposition=decomposed,transitions=transitions)
    path=ROOT/'s65-details.json'
    if check:
        old=json.loads(path.read_text())
        assert old['transitions']==transitions
        for a,methods in decomposed.items():
            for m,row in methods.items():
                for k,x in row.items():
                    y=old['decomposition'][a][m][k]
                    assert x==y or abs(x-y)<1e-8
    else:
        with path.open('x') as f:
            json.dump(result,f,indent=2,allow_nan=False)
    print('PASS S65 descriptive decomposition and transitions',len(values),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    assert sys.argv[1:] in ([],['--check'])
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
