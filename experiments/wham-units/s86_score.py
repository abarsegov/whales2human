"""S86. Score locked distance comparisons at the prespecified probe coordinates."""
from pathlib import Path
import json,time,itertools,csv,sys
import numpy as np
from scipy.stats import beta
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s86_source import CASES,DEN,sha
from s86_blind import ARMS
from s86_preflight import PRE,manifest
SEAL=ROOT/'s86-seal.json'
TRUTH=ROOT/'s86-truth.json'
ROWS=ROOT/'s86-rows.csv'
SUMMARY=ROOT/'s86-summary.json'
LEDGER=ROOT/'s86-ledger.json'
N=1680


def read():
    seal=json.loads(SEAL.read_text())
    assert manifest() and sha(PRE)==seal['preflight'] and 0<seal['seconds']<2400
    assert set(seal['files'])=={f's86-chunk-{i:02d}.npz' for i in range(24)}
    assert all(sha(ROOT/n)==v for n,v in seal['files'].items())
    assert sha(TRUTH)==seal['truth']
    meta=json.loads(TRUTH.read_text())
    index=np.array(meta['index'])
    assert index.shape==(24,4,2,2) and np.array_equal(np.sort(index.ravel()),np.arange(384))
    return index,meta['settings']


def triples(u):
    x,y,z=np.where((abs(u[:,None,None])<.01)&(abs(u[None,:,None])>.01)&
                   (u[:,None,None]*u[None,:,None]>0)&(u[:,None,None]*u[None,None,:]<0))
    assert len(x)==N and np.all(np.unique(x,return_counts=True)[1]==120)
    return x,y,z


def outcome(times,dist,meta,tr):
    ts=np.array(meta['samples'],np.int64)*DEN
    if times.shape!=(30,) or dist.shape!=(30,30) or max(abs(times-ts))>560*DEN:
        return None
    assert np.all(np.diff(times)>0)
    order=np.argsort(meta['ids'])
    i,j,k=[order[v] for v in tr]
    return dist[j,k]-dist[i,k]>1e-10


def report(hits):
    counts=[-1 if x is None else int(x.sum()) for x in hits]
    full=min(counts)>=0
    same=int(np.logical_and.reduce(hits).sum()) if full else -1
    return counts,full,same


def absolute(counts,same):
    return 20*min(counts)>=13*N and 4*same>=N


def record(d,a,keys,meta,bank):
    assert meta[0]['u']==meta[1]['u']
    tr=triples(np.asarray(meta[0]['u']))
    row=dict(draw=d,arm=a)
    groups={}
    for c,name in enumerate(CASES):
        flags=[]
        for j,r in np.ndindex(2,2):
            rec=bank[keys[c,j,r]]
            times=rec['wh' if a in 'HD' else 'ac']
            assert np.all(np.diff(times)>0)
            if c==3:
                flags.append(int(len(times)>=30))
            else:
                flags.append(outcome(times,rec['d'+a],meta[r],tr))
        if c==3:
            row.update(noise=sum(flags),noiseAll=int(all(flags)))
            continue
        counts,full,same=report(flags)
        for j,v in enumerate(counts):
            row[name+str(j)]=v
        row[name+'Full']=int(full)
        row[name+'Same']=same
        row[name+'Pass']=int(absolute(counts,same))
        groups[name]=(counts,full)
    p,pf=groups['Probe']
    b,bf=groups['Binary']
    delta=[x-y for x,y in zip(p,b)] if pf and bf else [-2*N]*4
    for j,v in enumerate(delta):
        row['gain'+str(j)]=v
    row['minimum']=min(delta)
    row['success']=int(row['ProbePass'] and 10*row['minimum']>=N)
    return row


def lower(n):
    return float(beta.ppf(.05,n,25-n)) if n else 0.


def summarize(rows):
    out={}
    passed={}
    for a in ARMS:
        z=[v for v in rows if v['arm']==a]
        assert len(z)==24 and [v['draw'] for v in z]==list(range(24))
        s={k:sum(v[k] for v in z) for k in ('success','noise','noiseAll')}
        passed[a]={v['draw'] for v in z if v['success']}
        s['lower']=lower(s['success'])
        for c in CASES[:3]:
            q=[v for v in z if v[c+'Full']]
            s[c+'Full']=len(q)
            s[c+'Pass']=sum(v[c+'Pass'] for v in z)
            s[c+'Mean']=float(np.mean([v[c+str(j)] for v in q for j in range(4)])/N) if q else None
            s[c+'Same']=float(np.mean([v[c+'Same'] for v in q])/N) if q else None
        q=[v for v in z if v['ProbeFull'] and v['BinaryFull']]
        s['paired']=len(q)
        s['meanMinimum']=float(np.mean([v['minimum'] for v in q])/N) if q else None
        s['complete']=min(s[c+'Full'] for c in CASES[:3])>=20
        s['controls']=s['complete'] and max(s['BinaryPass'],s['BurstPass'],s['noiseAll'])<20
        s['passes']=s['controls'] and s['success']>=20 and s['lower']>.5
        out[a]=s
    cal=out['U']['passes'] and all(out[a]['complete'] and out[a]['success']<20 for a in 'BT')
    overlap=len(passed['H']&passed['D'])
    return dict(arms=out,calibration=cal,overlap=overlap,primary=cal and out['H']['passes'],
                shared=cal and overlap>=20 and all(out[a]['passes'] for a in 'HD'))


def write(f,x,check):
    if check:
        assert json.loads(f.read_text())==x
    else:
        with f.open('x',encoding='utf8',newline='') as stream:
            json.dump(x,stream,indent=2,allow_nan=False)


def main(check):
    start=time.process_time()
    if not check:
        assert not any(p.exists() for p in [ROWS,SUMMARY,LEDGER])
    index,meta=read()
    rows=[]
    for d in range(24):
        with np.load(ROOT/f's86-chunk-{d:02d}.npz',allow_pickle=False) as z:
            bank={i:{k:z[f'{i}_{k}'] for k in ['wh','ac']+['d'+a for a in ARMS]} for i in index[d].ravel()}
        for a in ARMS:
            rows.append(record(d,a,index[d],meta[d],bank))
    if check:
        with ROWS.open(newline='') as stream:
            assert list(csv.DictReader(stream))==[{k:str(v) for k,v in r.items()} for r in rows]
    else:
        with ROWS.open('x',encoding='utf8',newline='') as stream:
            writer=csv.DictWriter(stream,list(rows[0]),lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)
    write(SUMMARY,summarize(rows),check)
    write(LEDGER,dict(seal=sha(SEAL),rows=sha(ROWS),summary=sha(SUMMARY)),check)
    print('PASS 168 draw rows',sha(LEDGER),'CPU',round(time.process_time()-start,2))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
