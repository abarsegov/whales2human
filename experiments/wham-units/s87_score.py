"""S87. Evaluate the locked ordinal scores on the original detector support."""
from pathlib import Path
import json,itertools,sys,time,csv
import numpy as np
from scipy.stats import beta
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s87_lock import ROOT,LOCK,DATA,SEAL,ARMS,CUES,PAIRS,SOLO,SCALE,sha,verify_lock,layout,specs
ROWS=ROOT/'s87-draws.csv'
EDGES=ROOT/'s87-edges.csv'
SUMMARY=ROOT/'s87-summary.csv'
BOOK=ROOT/'s87-ledger.json'
DEC=ROOT/'s87-decisions.json'
TRUTH=ROOT/'s86-truth.json'
GROUPS=('changed','between','anchor')
N=112


def roles(d):
    def rng(s):
        return np.random.default_rng([26122986,d,s])
    t=np.r_[np.repeat(1/1024,7),np.arange(1,16,2)/30]
    u=rng(1).permutation(np.r_[-t,t])
    ids=np.stack([np.arange(30),rng(2).permutation(30)])
    times=[]
    for r in range(2):
        g=rng(100*r+3)
        times.append(int(g.integers(35000,36501))+np.r_[0,np.cumsum(g.integers(2850,3251,29))])
    return u,ids,np.stack(times)


def validate(meta,idx,d):
    u,ids,t=roles(d)
    with np.load(ROOT/f's86-chunk-{d:02d}.npz',allow_pickle=False) as z:
        for r in (0,1):
            assert meta[d][r]==dict(u=u.tolist(),ids=ids[r].tolist(),samples=t[r].tolist())
            for c,k,m in itertools.product(range(3),range(2),('wh','ac')):
                y=z[f'{idx[d,c,k,r]}_{m}']
                assert len(y)==30 and np.all(np.diff(y)>0)
                assert np.max(abs(y-t[r]*88200))<=560*88200
    return u,ids


def test(scores,u,ids):
    inner=abs(u)==1/1024
    left,right=np.where(inner[:,None]&~inner[None,:]&(u[:,None]*u[None,:]>0))
    assert len(left)==N and np.all(np.unique(left,return_counts=True)[1]==8)
    ordered=np.stack([s[np.argsort(ids[j%2])] for j,s in enumerate(scores)])
    direction=np.sign(ordered[:,left]-ordered[:,right])
    doubled=N+direction.sum(axis=1)
    ties=np.sum(direction==0,axis=1)
    same=int((direction>0).all(axis=0).sum())
    return doubled,ties,same


def gate(values,same):
    return int(min(values)>=168 and same>=56)


def edge_stats(d,a,edges,u,ids):
    x,y=np.triu_indices(30,1)
    masks=[]
    for r in (0,1,0,1):
        hit=(abs(u[ids[r]])==1/1024).astype(int)
        masks.append(hit[x]+hit[y])
    masks=np.stack(masks)
    values=edges[:,x,y]
    row=dict(draw=d,arm=a)
    for tag,k,count in zip(GROUPS,(2,1,0),(91,224,120)):
        q=values[masks==k]
        assert len(q)==4*count
        row[tag]=float(np.median(q)/SCALE)
    return row


def lower(n):
    return float(beta.ppf(.05,n,25-n)) if n else 0.


def aggregate(rows,edges):
    summary=[]
    look={(v['method'],v['arm'],v['draw']):v for v in rows}
    by={}
    for s,a in specs():
        sub=[look[s,a,d] for d in range(24)]
        n=2 if s=='Shift' else 4
        passed={v['draw'] for v in sub if v['passed']}
        count=len(passed)
        x=dict(method=s,arm=a,draws=24,views=n,
               mean=float(np.mean([v[f'q{j}'] for v in sub for j in range(n)])/(2*N)),
               minimum=float(np.mean([v['minQ'] for v in sub])/(2*N)),
               joint=float(np.mean([v['same'] for v in sub])/N),
               tieRate=float(np.mean([v['ties'] for v in sub])/(n*N)),
               hits=count,lower=lower(count),raw=int(count>=20 and lower(count)>.5))
        summary.append(x)
        by[s,a]=passed
    report={}
    for a in ARMS+CUES:
        ctrl=all(len(by[tag,a])<20 for tag in ('Scramble','Shift'))
        result=dict(pairedControls=ctrl)
        for s in ('Pair','Cross'):
            n=len(by[s,a])
            result[s]=ctrl and n>=20 and lower(n)>.5
        overlap=len(by['Pair',a]&by['Cross',a])
        result.update(overlap=overlap,robust=result['Pair'] and result['Cross'] and overlap>=20)
        if a in ARMS:
            clean=all(len(by[tag,a])<20 for tag in ('OneBinary','OneBurst'))
            m=len(by['Single',a])
            result.update(singleControls=clean,Single=clean and m>=20 and lower(m)>.5)
            incr=0
            for d in by['Pair',a]:
                if all(20*(look['Pair',a,d][f'q{j}']-look['Pair',cue,d][f'q{j}'])>=224
                       for cue in CUES for j in range(4)):
                    incr+=1
            result.update(incrementalDraws=incr,incremental=result['Pair'] and incr>=20)
            result['edgeMedians']={key:float(np.median([v[key] for v in edges if v['arm']==a])) for key in GROUPS}
        report[a]=result
    cal=all(report['U'][s] for s in ('Pair','Cross','Single'))
    overlap=len(by['Pair','H']&by['Pair','D'])
    decisions=dict(calibration=cal,arms=report,primary=cal and report['H']['Pair'],sharedDraws=overlap,
                   shared=cal and overlap>=20 and all(report[a]['Pair'] for a in 'HD'))
    return summary,decisions


def table(f,rows,check):
    if check:
        with f.open(newline='') as stream:
            assert list(csv.DictReader(stream))==[{k:str(v) for k,v in row.items()} for row in rows]
    else:
        with f.open('x',encoding='utf8',newline='') as stream:
            w=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator='\n')
            w.writeheader()
            w.writerows(rows)


def dump(f,x,check):
    if check:
        assert json.loads(f.read_text())==x
    else:
        with f.open('x',encoding='utf8',newline='') as stream:
            json.dump(x,stream,indent=2,allow_nan=False)


def main(check):
    start=time.process_time()
    verify_lock()
    outputs=[ROWS,EDGES,SUMMARY,DEC]
    if not check:
        assert not any(f.exists() for f in outputs+[BOOK])
    assert sha(TRUTH)==json.loads(SEAL.read_text())['truth']
    obj=json.loads(TRUTH.read_text())
    idx=layout()
    assert np.array_equal(idx,obj['index'])
    with np.load(DATA,allow_pickle=False) as z:
        scores={k:z[k] for k in z.files}
    rows=[]
    edges=[]
    for d in range(24):
        u,ids=validate(obj['settings'],idx,d)
        for a in ARMS:
            edges.append(edge_stats(d,a,scores['edges'][d,ARMS.index(a)],u,ids))
        for tag,a in specs():
            values,ties,same=test(scores[tag+'_'+a][d],u,ids)
            v=dict(draw=d,method=tag,arm=a,views=len(values))
            for j in range(4):
                v[f'q{j}']=int(values[j]) if j<len(values) else -1
            v.update(minQ=int(min(values)),same=same,ties=int(ties.sum()),passed=gate(values,same))
            rows.append(v)
    assert len(rows)==1368 and len(edges)==168
    summary,decisions=aggregate(rows,edges)
    assert len(summary)==57
    for f,r in zip(outputs,(rows,edges,summary)):
        table(f,r,check)
    dump(DEC,decisions,check)
    dump(BOOK,dict(lock=sha(LOCK),truth=sha(TRUTH),files={f.name:sha(f) for f in outputs}),check)
    print('PASS 1368 draw rows, 168 edge rows and 57 summaries',sha(BOOK),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
