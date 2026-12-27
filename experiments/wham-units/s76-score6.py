"""S76. Vector averaging only after prediction lock."""
import sys,csv,json,time
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s76_source import ARMS,CASES,SHIFTS,DEN,parameters,sha
from s76_predict import SEAL,PRED,LOCK,load,slot,matrices,unit,MODES
TRUTH=ROOT/'s76-truth.json'
LEDGER=ROOT/'s76-ledger.json'
FLAGS=[s+m for m in MODES for s in ('valid','call','hit')]+['full','reduced','preserved','clock']
DETAIL='energy WK4 WV4 drop qK4 qV4 gain leadK4 leadV4 gapK4 gapV4'.split()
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
    if c in ('X','Rank','Match'):
        vec=parameters(d,r)[1][2 if c=='Rank' else 1]
        q=unit(vec-np.mean(vec))
        if c in ('X','Match'):
            assert np.array_equal(vec,meta['labels'])
    for k,m in enumerate(MODES):
        g,labels=slot(z,i,j,k)
        ok=good and g is not None
        call=len(labels)>0
        row['available'+m]=int(g is not None)
        row['valid'+m]=int(ok)
        row['call'+m]=int(call)
        if c in ('X','Match'):
            count=int(np.sum(labels==vec)) if ok and call else 0
            row['hit'+m]=int(ok and call and max(count,30-count)>=26)
        else:
            row['hit'+m]=int((ok or c=='Noise') and not call)
        if ok:
            row['gap'+m]=float(z['gaps'][14*i+2*j+k])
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


def contrasts(rows):
    index={(v['arm'],v['draw'],v['receiver'],v['case']):v for v in rows}
    out={}
    for a in ARMS:
        summary={}
        for key,x,y in [('shape','Match','Rank'),('scale','X','Match')]:
            for m in MODES:
                diffs=[]
                for d in range(24):
                    delta=[]
                    for r in (0,1):
                        p,q=[index[a,d,r,c]['gap'+m] for c in (x,y)]
                        if min(p,q)>-3.:
                            delta.append(p-q)
                    if len(delta)==2:
                        diffs.append(delta)
                summary[key+m]=dict(n=len(diffs),higher=sum(min(v)>=.05 for v in diffs),
                                    lower=sum(max(v)<=-.05 for v in diffs),
                                    median=float(np.median(np.mean(diffs,axis=1))) if diffs else None)
        out[a]=summary
    return out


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


def gates(totals,cross,paired):
    u=totals['U']
    ctrl=True
    for m in MODES:
        ctrl=ctrl and cross['U']['base'+m]>=20 and not u['Noise']['available'+m]
        ctrl=ctrl and all(totals[a][c]['valid'+m]>=20 and totals[a][c]['hit'+m]<=1
                          for a in ('B','T') for c in ('X','Match'))
    def claims(a):
        t=totals[a]
        x=cross[a]
        ok=t['Burst']
        burst=ctrl and ok['validV4']>=20 and ok['hitV4']>=20 and ok['callV4']<=1
        blind=burst and x['V4']>=20 and all(t[c]['callV4']<=1 for c in ('Rank','Flat','Noise'))
        alignment=ctrl and min(t[c]['clock'] for c in ('Match','Rank'))>=20
        shape=ctrl and paired[a]['shapeV4']['higher']>=20
        scale=ctrl and paired[a]['scaleV4']['higher']>=20
        return dict(blind=blind,burst=burst,alignment=alignment,shape=shape,scale=scale)
    h=claims('H')
    codec=claims('D')
    return dict(control=ctrl,**h,**{k+'_shared':h[k] and codec[k] for k in h})


def summarize(scenes,records):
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
        assert all(len(w)==len(CASES) for w in by_draw)
        good={m:{d for d,row in enumerate(by_draw) if all(v['hit'+m] for v in row)} for m in MODES}
        x={m:len(good[m]) for m in MODES}
        for m in MODES:
            x['base'+m]=sum(all(v['hit'+m] for v in row if v['case']!='Burst') for row in by_draw)
        x['wins']=len(good['V4']-good['K4'])
        x['losses']=len(good['K4']-good['V4'])
        cross[a]=x
    paired=contrasts(records)
    return dict(totals=totals,cross=cross,paired=paired,gates=gates(totals,cross,paired))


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
    assert len(keys)==288 and len(found)==3456
    rows,scenes=[],[]
    for d in range(24):
        for c in CASES:
            for j,a in enumerate(ARMS):
                part=[measure(d,c,r,j,keys[d,c,r],truth,found,z) for r in (0,1)]
                rows.extend(part)
                scenes.append(scene(d,c,a,part))
    assert len(rows)==2016 and len(scenes)==1008
    result=summarize(scenes,rows)
    filenames={}
    for name,values in [('records',rows),('scenes',scenes)]:
        path=ROOT/('s76-'+name+'.csv')
        if check:
            with path.open(newline='') as f:
                assert list(csv.DictReader(f))==[{k:str(v) for k,v in w.items()} for w in values]
        else:
            with path.open('x',newline='') as f:
                writer=csv.DictWriter(f,list(values[0]),lineterminator='\n')
                writer.writeheader()
                writer.writerows(values)
        filenames[path.name]=sha(path)
    path=ROOT/'s76-results.json'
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
    print('PASS S76 matched variance and burst tests',sha(LEDGER),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    assert sys.argv[1:] in ([],['--check'])
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
