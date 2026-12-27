"""S73. Whole-record phase averaging and blind discrimination after the lock."""
import sys,csv,json,time
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s73_source import ARMS,CASES,BASE,DEN,parameters,sha
from s73_predict import SEAL,PRED,LOCK,load,slot,matrices,unit
TRUTH=ROOT/'s73-truth.json'
LEDGER=ROOT/'s73-ledger.json'
FLAGS='base valid usable issued call basepass hit similar retained joint'.split()
DETAIL='P S M gain over C O before after'.split()
COUNTS='peaks matrices pooled'.split()


def off(g):
    if g is None:
        return None
    n=len(g)
    h=g.copy()
    np.fill_diagonal(h,0.)
    r=h.sum(axis=1)/(n-2)
    h=h-r[:,None]-r[None,:]+r.sum()/(n-1)
    np.fill_diagonal(h,0.)
    assert np.max(abs(h.sum(axis=0)))<1.e-8
    return unit(h)


def similarity(series,q):
    # Each row has the three phase matrices in cyclic order and the pool.
    out=dict(similar=0,retained=0,joint=0,**dict.fromkeys(DETAIL,-3.))
    if q is not None:
        z=unit(q-np.mean(q))
        before=np.array([z@r[0]@z for r in series])
        after=np.array([z@r[3]@z for r in series])
        out.update(before=float(before.mean()),after=float(after.mean()),
                   retained=int(np.all((after>=.10)&(after>=before-.05))))
    res=[[off(g) for g in row] for row in series]
    if any(v is None for row in res for v in row):
        return out
    a=res[0]
    scores=[]
    for b,sign in zip(res[1:],(-1,1)):
        def cyclic(offset):
            return float(np.mean([np.sum(a[j]*b[(j+offset)%3]) for j in range(3)]))
        p=float(np.sum(a[0]*b[0]))
        m=float(np.sum(a[3]*b[3]))
        s=cyclic(0)
        scores.append([p,s,m,m-p,m-s,cyclic(sign),cyclic(-sign)])
    out.update(dict(zip(DETAIL[:7],np.mean(scores,axis=0).tolist())))
    out['similar']=int(all(m>=.80 and g>=.05 and v>=.05 for p,s,m,g,v,c,o in scores))
    out['joint']=int(out['similar'] and out['retained'])
    return out


def decide(case,valid,labels,calls):
    if case=='Noise':
        return int(all(len(a)==0 for a in calls))
    if not valid:
        return 0
    if case!='X':
        return int(all(len(a)==0 for a in calls))
    for a in calls:
        if len(a)!=30:
            return 0
        n=int(np.sum(a==labels))
        if max(n,30-n)<26:
            return 0
    return 1


def record(d,c,r,j,ix,truth,found,z):
    a=ARMS[j]
    q=parameters(d,r)[1][1 if c=='X' else 2] if c in ('X','Rank') else None
    labels=np.asarray(truth[z['groups'][ix[0],0,0]]['labels'])
    if c=='X':
        assert np.array_equal(labels,q)
    base=True
    valid=True
    series=[]
    called=[[],[]]
    peaks=available=pooled=0
    for i in ix:
        good=[]
        for t,rows in enumerate(z['groups'][i]):
            track=[found[row][a] for row in rows]
            ts=np.array(truth[rows[0]]['samples'],dtype=np.int64)*DEN
            assert z['counts'][i,j,t].tolist()==[len(y) for y in track]
            peaks+=sum(len(y) for y in track)
            good.append(all(len(y)==len(ts)==30 and np.max(abs(y-ts))<=560*DEN for y in track))
        vals=[slot(z,i,j,k) for k in range(4)]
        gs=[g for g,call in vals]
        series.append(gs)
        called[0].append(vals[0][1])
        called[1].append(vals[3][1])
        available+=sum(g is not None for g in gs[:3])
        pooled+=int(gs[3] is not None)
        base=base and good[0] and gs[0] is not None
        valid=valid and all(good) and all(g is not None for g in gs)
    row=dict(draw=d,case=c,arm=a,receiver=r,base=int(base),valid=int(valid),usable=int(available+pooled>0),
             issued=int(any(len(x) for x in called[0])),call=int(any(len(x) for x in called[1])),
             basepass=decide(c,base,labels,called[0]),hit=decide(c,valid,labels,called[1]),
             peaks=peaks,matrices=available,pooled=pooled)
    if valid:
        row.update(similarity(series,q))
    else:
        row.update(similar=0,retained=0,joint=0,**dict.fromkeys(DETAIL,-3.))
    return row


def scene(d,c,a,pair):
    row=dict(draw=d,case=c,arm=a)
    for k in FLAGS:
        row[k]=int((any if k in ('usable','issued','call') else all)(v[k] for v in pair))
    for k in COUNTS:
        row[k]=sum(v[k] for v in pair)
    for k in DETAIL:
        x,y=[v[k] for v in pair]
        row[k]=(x+y)/2 if min(x,y)>-3. else -3.
    return row


def gates(totals,cross):
    u=totals['U']
    ctrl=all(u[c]['valid']>=20 and u[c]['hit']>=20 for c in CASES[:3]) and not u['Noise']['usable']
    ctrl=ctrl and all(totals[a]['X']['valid']>=20 and totals[a]['X']['hit']<=1 for a in ('B','T'))
    def stop_or_pass(a):
        t=totals[a]
        geom=ctrl and min(t[c]['joint'] for c in ('X','Rank'))>=20
        discr=ctrl and cross[a]['hit']>=20 and max(t[c]['call'] for c in CASES[1:])<=1
        return geom,discr
    h,b=stop_or_pass('H')
    d,e=stop_or_pass('D')
    return dict(control=ctrl,stabilized=h,stabilized_shared=h and d,blind=b,blind_shared=b and e)


def summarize(scenes):
    totals={}
    cross={}
    for a in ARMS:
        totals[a]={}
        by_draw=[[] for _ in range(24)]
        for c in CASES:
            rows=[v for v in scenes if v['arm']==a and v['case']==c]
            assert len(rows)==24
            for v in rows:
                by_draw[v['draw']].append(v)
            t={k:sum(v[k] for v in rows) for k in FLAGS+COUNTS}
            for k in DETAIL:
                x=[v[k] for v in rows if v[k]>-3.]
                t[k]=float(np.median(x)) if x else None
            totals[a][c]=t
        assert all(len(w)==4 for w in by_draw)
        cross[a]={k:sum(all(v[k] for v in w) for w in by_draw) for k in ('basepass','hit')}
    return dict(totals=totals,cross=cross,gates=gates(totals,cross))


def main(check):
    start=time.process_time()
    assert json.loads(LOCK.read_text())==dict(seal=sha(SEAL),predictions=sha(PRED))
    assert sha(TRUTH)==json.loads(SEAL.read_text())['truth']
    truth=json.loads(TRUTH.read_text())
    data=load()
    with np.load(PRED,allow_pickle=False) as file:
        z={k:file[k] for k in file.files}
    assert np.array_equal(z['groups'],data['groups'])
    keys={}
    found={}
    for i,group in enumerate(z['groups']):
        q=truth[group[0,0]]
        k=q['draw'],q['case'],q['receiver'],q['shift']
        assert k not in keys and q['shift'] in BASE
        keys[k]=i
        for ph,p in np.ndindex(3,2):
            row=int(group[ph,p])
            assert truth[row]==dict(q,row=row,shift=q['shift']+27*p,phase=ph)
            found[row]={a:t for a,(t,g) in matrices(data,row).items()}
    assert len(keys)==576 and len(found)==3456
    rows,scenes=[],[]
    for d in range(24):
        for c in CASES:
            for j,a in enumerate(ARMS):
                pair=[]
                for r in range(2):
                    ix=[keys[d,c,r,k] for k in BASE]
                    pair.append(record(d,c,r,j,ix,truth,found,z))
                rows.extend(pair)
                scenes.append(scene(d,c,a,pair))
    assert len(rows)==1344 and len(scenes)==672
    result=summarize(scenes)
    filenames={}
    for name,values in [('records',rows),('scenes',scenes)]:
        path=ROOT/('s73-'+name+'.csv')
        if check:
            with path.open(newline='') as f:
                assert list(csv.DictReader(f))==[{k:str(v) for k,v in w.items()} for w in values]
        else:
            with path.open('x',newline='') as f:
                writer=csv.DictWriter(f,list(values[0]),lineterminator='\n')
                writer.writeheader()
                writer.writerows(values)
        filenames[path.name]=sha(path)
    path=ROOT/'s73-results.json'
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
    print('PASS S73 phase averaging and blind comparisons',sha(LEDGER),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    assert sys.argv[1:] in ([],['--check'])
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
