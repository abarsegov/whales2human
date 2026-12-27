"""S69. Measure label changes and phase prediction only after the blind lock."""
import sys,time,csv,json
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s69_source import ARMS,CASES,POSITIVES,NEGATIVES,BASE,DEN,MODES,sha
from s69_predict import SEAL,LOCK,PRED,load,matrices,combine
TRUTH=ROOT/'s69-truth.json'
LEDGER=ROOT/'s69-ledger.json'


VIEWS=tuple((r,b) for r in (0,1) for b in BASE)
BINARY=('Ref',)+POSITIVES


def grade(q,p,tracks):
    s=np.array(q['samples'],np.int64)*DEN
    complete=int(all(len(t)==len(s) and np.all(abs(t-s)<=560*DEN) for t,g in tracks))
    ready,g=combine(tracks)
    assert ready==p['ready'] and int(g is not None)==p['valid']
    correct=-1
    if complete and len(p['labels'])==30 and q['case'] in BINARY:
        truth=q['labels']
        correct=int((30+abs(np.dot(truth,p['labels'])))//2)
    ok=int(p['call'] and correct>=26) if q['case'] in BINARY else int(ready and not p['call'])
    out=dict(draw=q['draw'],arm=p['arm'],mode=p['mode'],case=q['case'],receiver=q['receiver'],
             shift=q['shift'],base=q['row'],complete=complete,ready=ready,valid=p['valid'],
             peaks=sum(len(t) for t,k in tracks),correct=correct,call=p['call'],ok=ok,rank=p['rank'],
             score=p['score'],reach=p['reach'],candidate=int(correct>=26))
    return out,g


MEASURES=('n','minus','plus','f','R','M','E','W','Mminus','Mplus','Eminus','Eplus','Wminus','Wplus')


def design(t):
    a=2*np.pi*np.asarray(t)*44100/(16000*768)
    return np.column_stack([np.ones(len(t)),np.cos(a),np.sin(a),np.cos(2*a),np.sin(2*a)])


def r2(x,y):
    x=x-x.mean()
    y=y-y.mean()
    if min(np.linalg.norm(x),np.linalg.norm(y))<1e-10:
        return 0.
    return float(np.clip((x@y)**2/((x@x)*(y@y)),0,1))


def transport(t,labels):
    if any(len(y)!=30 or len(set(y))!=2 for y in labels):
        return None
    ys=np.array(labels,dtype=float)
    assert ys.shape==(4,30) and set(ys.ravel())=={-1.,1.}
    t=np.array(t,dtype=int)
    assert t.shape==(30,)
    beta,_,rank,_=np.linalg.lstsq(design(t),ys[0],rcond=None)
    if rank!=5:
        return None
    changed=[]
    scores=[]
    for s,y in zip(BASE[1:],ys[1:]):
        k=int((y!=ys[0]).sum())
        changed.append(min(k,30-k))
        scores.append([r2(design(t+u)@beta,y) for u in (s,0,-s)])
    n,l,h=changed
    m,e,w=np.mean(scores[1:],axis=0).tolist()
    a,b,c=scores[1]
    d,f,g=scores[2]
    move=n<=3 and l+h>=12 and l+h-2*n>=9
    predict=move and scores[0][0]>=.5 and m>=.5 and m-e>=.2 and m-w>=.2
    values=[n/30,l/30,h/30,(l+h)/60,scores[0][0],m,e,w,a,d,b,f,c,g]
    return dict(stable=int(max(changed)<=3),move=int(move),predict=int(predict),**dict(zip(MEASURES,values)))


def scene(d,a,m,c,rows,labels,t):
    part=[rows[r,b] for r,b in VIEWS]
    out=dict(draw=d,arm=a,mode=m,case=c,complete=int(all(x['complete'] for x in part)),
             calls=sum(x['call'] for x in part),ok=int(all(x['ok'] for x in part)),
             candidate=int(all(x['candidate'] for x in part)),incompatible=sum(1-x['ready'] for x in part),
             quiet=int(not any(x['peaks'] for x in part)))
    out['any_call']=int(out['calls']>0)
    out['issued']=int(out['calls']==8)
    checks=[]
    for r in (0,1):
        usable=c!='Noise' and all(rows[r,b]['complete'] and rows[r,b]['valid'] for b in BASE)
        result=transport(t,[labels[r,b] for b in BASE]) if usable else None
        v=dict(draw=d,arm=a,mode=m,case=c,receiver=r,usable=int(result is not None))
        if result is None:
            result=dict(stable=0,move=0,predict=0,**{k:-1. for k in MEASURES})
        checks.append({**v,**result})
    for k in ('usable','stable','move','predict'):
        out[k]=int(all(v[k] for v in checks))
    for k in ('move','predict'):
        out[k+'_issued']=out[k]*out['issued']
    out['stable_recovery']=out['stable']*out['candidate']
    for k in MEASURES:
        out[k]=(checks[0][k]+checks[1][k])/2 if out['usable'] else -1.
    return out,checks


def gates(totals):
    u=totals['U']
    b=totals['B']['Axis']
    t=totals['T']['Axis']
    controls=(u['Axis']['X']['ok']>=20 and b['Ref']['ok']>=20 and b['X']['ok']<=1
              and t['X']['ok']<=1 and u['Space']['X']['stable_recovery']>=20)
    def both(a,k):
        return all(totals[a]['Space'][c][k]>=20 for c in ('X','Flat'))
    move=controls and both('H','move')
    grid=move and both('H','predict')
    return dict(controls=controls,movement=move,grid=grid,shared=grid and both('D','predict'))


def summarize(scenes):
    totals={a:{m:{} for m in MODES} for a in ARMS}
    for a in ARMS:
        for m in MODES:
            for c in CASES:
                rows=[s for s in scenes if (s['arm'],s['mode'],s['case'])==(a,m,c)]
                assert len(rows)==24
                complete=[q for q in rows if q['usable']]
                sums={k:sum(q[k] for q in rows) for k in list(rows[0])[4:] if k not in MEASURES}
                sums['median']={k:float(np.median([q[k] for q in complete])) if complete else None for k in MEASURES}
                totals[a][m][c]=sums
    return dict(totals=totals,gates=gates(totals))


def main(check):
    start=time.process_time()
    assert json.loads(LOCK.read_text())==dict(seal=sha(SEAL),predictions=sha(PRED))
    assert sha(TRUTH)==json.loads(SEAL.read_text())['truth']
    data=load()
    truth=json.loads(TRUTH.read_text())
    ps=json.loads(PRED.read_text())['rows']
    pred={(p['base'],p['arm'],p['mode']):p for p in ps}
    assert len(truth)==1920 and len(pred)==len(ps)==20160
    by_draw={d:[] for d in range(24)}
    for pair in data['pairs'].tolist():
        by_draw[truth[pair[0]]['draw']].append(pair)
    scenes,tests,records=[],[],[]
    for d in range(24):
        rec={}
        labels={}
        for pair in by_draw[d]:
            b=pair[0]
            q=truth[b]
            v=truth[pair[1]]
            assert q['shift'] in BASE and v['shift']==q['shift']+7105
            assert all(q[k]==v[k] for k in ('draw','case','receiver','samples','labels'))
            lookup=[matrices(data,i) for i in pair]
            for a in ARMS:
                for m in MODES:
                    p=pred[b,a,m]
                    assert p['rows']==pair
                    row,_=grade(q,p,[view[a] for view in lookup])
                    key=(a,m,q['case'],q['receiver'],q['shift'])
                    rec[key]=row
                    labels[key]=p['labels']
                    records.append(row)
        assert len(rec)==840
        for a in ARMS:
            for m in MODES:
                for c in CASES:
                    sub={(r,b):rec[a,m,c,r,b] for r,b in VIEWS}
                    y={(r,b):labels[a,m,c,r,b] for r,b in VIEWS}
                    times=truth[sub[0,0]['base']]['samples']
                    assert all(truth[row['base']]['samples']==times for row in sub.values())
                    out,checks=scene(d,a,m,c,sub,y,times)
                    scenes.append(out)
                    tests.extend(checks)
    assert len(records)==20160 and len(tests)==5040 and len(scenes)==2520
    result=summarize(scenes)
    filenames={}
    for name,values in [('records',records),('tests',tests),('scenes',scenes)]:
        path=ROOT/('s69-'+name+'.csv')
        if check:
            with path.open(newline='') as f:
                assert list(csv.DictReader(f))==[{k:str(v) for k,v in w.items()} for w in values]
        else:
            with path.open('x',newline='') as f:
                writer=csv.DictWriter(f,list(values[0]),lineterminator='\n')
                writer.writeheader()
                writer.writerows(values)
        filenames[path.name]=sha(path)
    path=ROOT/'s69-results.json'
    if check:
        assert result==json.loads(path.read_text())
    else:
        with path.open('x') as f:
            json.dump(result,f,indent=2,allow_nan=False)
    filenames[path.name]=sha(path)
    ledger=dict(lock=sha(LOCK),files=filenames)
    if check:
        assert ledger==json.loads(LEDGER.read_text())
    else:
        with LEDGER.open('x') as f:
            json.dump(ledger,f,indent=2)
    print('PASS S69 decisions and transport',sha(LEDGER),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    assert sys.argv[1:] in ([],['--check'])
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
