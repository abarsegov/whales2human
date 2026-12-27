"""S75. Vector averaging only after prediction lock."""
import sys,csv,json,time
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s75_source import ARMS,CASES,SHIFTS,DEN,parameters,sha
from s75_predict import SEAL,PRED,LOCK,load,slot,matrices,unit,MODES
TRUTH=ROOT/'s75-truth.json'
LEDGER=ROOT/'s75-ledger.json'
FLAGS=[s+m for m in MODES for s in ('valid','call','hit')]+['full','reduced','preserved','clock']
DETAIL='energy WK4 WV4 drop qK4 qV4 gain leadK4 leadV4'.split()
COUNTS=['peaks','availableK4','availableV4']


def phase_basis(t):
    w=2*np.pi*(t%24576000)/24576000
    a=np.column_stack([np.sin(w),np.cos(w),np.sin(2*w),np.cos(2*w)])
    q,s,_=np.linalg.svd(a-a.mean(axis=0),full_matrices=False)
    assert s[-1]>1.e-8
    return q


def measure(d,c,r,j,i,truth,found,z):
    group=z['groups'][i]
    a=ARMS[j]
    meta=truth[group[0,0]]
    times=np.asarray(meta['samples'],dtype=np.int64)*DEN
    tracks=[found[row][a] for row in group.ravel()]
    assert z['counts'][i,j].ravel().tolist()==[len(t) for t in tracks]
    good=all(len(y)==len(times)==30 and np.max(abs(y-times))<=560*DEN for y in tracks)
    row=dict(draw=d,case=c,arm=a,receiver=r,peaks=sum(len(t) for t in tracks))
    row.update(dict.fromkeys(DETAIL,-3.))
    row.update(reduced=0,preserved=0,clock=0)
    q=None
    if c in ('X','Rank'):
        vec=parameters(d,r)[1][2 if c=='Rank' else 1]
        q=unit(vec-np.mean(vec))
        if c=='X':
            assert np.array_equal(vec,meta['labels'])
    for k,m in enumerate(MODES):
        g,labels=slot(z,i,j,k)
        ok=good and g is not None
        call=len(labels)>0
        row['available'+m]=int(g is not None)
        row['valid'+m]=int(ok)
        row['call'+m]=int(call)
        if c=='X':
            count=int(np.sum(labels==vec)) if ok and call else 0
            row['hit'+m]=int(ok and call and max(count,30-count)>=26)
        else:
            row['hit'+m]=int((ok or c=='Noise') and not call)
        if ok:
            w=phase_basis(times)
            row['W'+m]=float(np.sum((g@w)**2))
            vals=np.linalg.eigvalsh(.5*(g+g.T))
            row['lead'+m]=float(vals[-1]**2/(vals@vals))
            if q is not None:
                row['q'+m]=float(q@g@q)
    row['full']=int(all(row['valid'+m] for m in MODES))
    if row['full']:
        fraction=z['energy'][i,j]
        assert 0<=min(fraction)<=max(fraction)<=1+1.e-10
        row['energy']=float(np.mean(fraction))
        row['drop']=row['WK4']-row['WV4']
        row['reduced']=int(row['drop']>=.10)
        if q is not None:
            row['gain']=row['qV4']-row['qK4']
            row['preserved']=int(row['qV4']>=.10 and row['gain']>=-.05)
        row['clock']=int(row['reduced'] and (c=='Flat' or row['preserved']))
    return row


def scene(d,c,a,rows):
    assert len(rows)==2
    t=dict(draw=d,case=c,arm=a)
    for k in COUNTS:
        t[k]=sum(v[k] for v in rows)
    for k in FLAGS:
        t[k]=int((any if k.startswith('call') else all)(v[k] for v in rows))
    for k in DETAIL:
        x=[v[k] for v in rows]
        t[k]=float(np.mean(x)) if min(x)>-3. else -3.
    return t


def gates(totals,cross):
    u=totals['U']
    ctrl=all(u[c]['full']>=20 for c in CASES[:3])
    for m in MODES:
        ctrl=ctrl and cross['U'][m]>=20 and not u['Noise']['available'+m]
        ctrl=ctrl and all(totals[a]['X']['valid'+m]>=20 and totals[a]['X']['hit'+m]<=1 for a in ('B','T'))
    def claims(a):
        t=totals[a]
        x=cross[a]
        clock=ctrl and min(t[c]['clock'] for c in ('X','Flat'))>=20
        grade=clock and t['Rank']['clock']>=20
        blind=ctrl and x['V4']>=20 and all(t[c]['callV4']<=1 for c in CASES[1:])
        gain=blind and x['wins']>=12 and x['losses']<=1
        return dict(clock=clock,graded=grade,blind=blind,gain=gain)
    h=claims('H')
    codec=claims('D')
    return dict(control=ctrl,**h,**{k+'_shared':h[k] and codec[k] for k in h})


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
        good={m:{d for d,row in enumerate(by_draw) if all(v['hit'+m] for v in row)} for m in MODES}
        x={m:len(good[m]) for m in MODES}
        x['wins']=len(good['V4']-good['K4'])
        x['losses']=len(good['K4']-good['V4'])
        cross[a]=x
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
        k=q['draw'],q['case'],q['receiver']
        assert k not in keys
        keys[k]=i
        for ph,p in np.ndindex(3,4):
            row=int(group[ph,p])
            assert truth[row]==dict(q,row=row,shift=SHIFTS[p],phase=ph)
            found[row]={a:t for a,(t,g) in matrices(data,row).items()}
    assert len(keys)==192 and len(found)==2304
    rows,scenes=[],[]
    for d in range(24):
        for c in CASES:
            for j,a in enumerate(ARMS):
                part=[measure(d,c,r,j,keys[d,c,r],truth,found,z) for r in (0,1)]
                rows.extend(part)
                scenes.append(scene(d,c,a,part))
    assert len(rows)==1344 and len(scenes)==672
    result=summarize(scenes)
    filenames={}
    for name,values in [('records',rows),('scenes',scenes)]:
        path=ROOT/('s75-'+name+'.csv')
        if check:
            with path.open(newline='') as f:
                assert list(csv.DictReader(f))==[{k:str(v) for k,v in w.items()} for w in values]
        else:
            with path.open('x',newline='') as f:
                writer=csv.DictWriter(f,list(values[0]),lineterminator='\n')
                writer.writeheader()
                writer.writerows(values)
        filenames[path.name]=sha(path)
    path=ROOT/'s75-results.json'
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
    print('PASS S75 feature averaging and blind tests',sha(LEDGER),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    assert sys.argv[1:] in ([],['--check'])
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
