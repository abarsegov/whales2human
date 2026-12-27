"""S74. Clock correction and directional coverage only after prediction lock."""
import sys,csv,json,time
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s74_source import ARMS,CASES,BASE,DEN,parameters,sha,rng
from s74_predict import SEAL,PRED,LOCK,load,slot,matrices,unit,basis,MODES
TRUTH=ROOT/'s74-truth.json'
LEDGER=ROOT/'s74-ledger.json'
FLAGS=[s+m for m in MODES for s in ('valid','call','hit')]+['full','spectral','covered','beyond','spread','reduced','preserved','clock']
DETAIL='L A F extra rest WR WC WV drop vsV qR qC qV'.split()
COUNTS=['peaks','availableR','availableC','availableV']


def permutations(d):
    out=[]
    for r in (0,1):
        gen=rng(d,30+r)
        out.append(np.stack([gen.permutation(30) for _ in range(199)]))
    return out


def direction(g,q,shuffle):
    vals,u=np.linalg.eigh((g+g.T)*.5)
    if np.min(np.diff(vals[-5:]))<=1.e-8:
        return None
    v=u[:,:-5:-1]
    weights=np.square(q@v)
    lead,top,total=float(weights[0]),float(max(weights)),float(sum(weights))
    perm=np.square(q[shuffle]@v).sum(axis=1)
    return dict(L=lead,A=top,F=total,extra=total-lead,rest=total-top),perm


def measure(d,c,r,j,i,truth,found,z,shuffle):
    a=ARMS[j]
    group=z['groups'][i]
    meta=truth[group[0,0]]
    times=np.asarray(meta['samples'],dtype=np.int64)*DEN
    tracks=[found[row][a] for row in group.ravel()]
    assert z['counts'][i,j].ravel().tolist()==[len(t) for t in tracks]
    good=all(len(y)==len(times)==30 and np.max(abs(y-times))<=560*DEN for y in tracks)
    row=dict(draw=d,case=c,arm=a,receiver=r,k=meta['shift'],peaks=sum(len(t) for t in tracks))
    row.update(dict.fromkeys(DETAIL,-3.))
    row.update(spectral=0,reduced=0,preserved=0,clock=0)
    q=None
    if c!='Noise':
        vec=parameters(d,r)[1][2 if c=='Rank' else 1]
        q=unit(vec-np.mean(vec))
        if c=='X':
            assert np.array_equal(vec,meta['labels'])
    mats=[]
    perm=None
    for k,m in enumerate(MODES):
        g,labels=slot(z,i,j,k)
        mats.append(g)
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
    row['full']=int(all(row['valid'+m] for m in MODES))
    if row['validR']:
        spectral=direction(mats[0],q,shuffle)
        if spectral is not None:
            x,perm=spectral
            row.update(spectral=1,**x)
    if row['full']:
        Q=basis(times)
        assert Q is not None
        for m,g in zip(MODES,mats):
            row['W'+m]=float(np.sum((g@Q)**2))
            if c!='Flat':
                row['q'+m]=float(q@g@q)
        row['drop']=row['WR']-row['WC']
        row['vsV']=row['WV']-row['WC']
        row['reduced']=int(min(row['drop'],row['vsV'])>=.10)
        if c!='Flat':
            row['preserved']=int(row['qC']>=.10 and row['qR']-row['qC']<=.05)
        row['clock']=int(row['reduced'] and (c=='Flat' or row['preserved']))
    return row,perm


def scene(d,c,a,part):
    assert len(part)==4
    rows,perms=zip(*part)
    t=dict(draw=d,case=c,arm=a)
    for k in COUNTS:
        t[k]=sum(v[k] for v in rows)
    for k in FLAGS:
        if k in ('covered','beyond','spread'):
            continue
        t[k]=int((any if k.startswith('call') else all)(v[k] for v in rows))
    for k in DETAIL:
        x=[v[k] for v in rows]
        t[k]=float(np.mean(x)) if min(x)>-3. else -3.
    t.update(minF=-3.,minExtra=-3.,minRest=-3.,ties=-1,covered=0,beyond=0,spread=0)
    if t['spectral']:
        t['minF']=min(v['F'] for v in rows)
        t['minExtra']=min(v['extra'] for v in rows)
        t['minRest']=min(v['rest'] for v in rows)
        null=np.min(np.stack(perms),axis=0)
        t['ties']=int(np.sum(np.round(null,10)>=np.round(t['minF'],10)))
        t['covered']=int(t['minF']>=.50 and t['ties']<=9)
        t['beyond']=int(t['covered'] and t['minExtra']>=.20)
        t['spread']=int(t['beyond'] and t['minRest']>=.20)
    return t


def gates(totals,cross):
    u=totals['U']
    ctrl=all(u[c]['validR']>=20 for c in CASES[:3]) and cross['U']['R']>=20 and not u['Noise']['availableR']
    ctrl=ctrl and all(totals[a]['X']['validR']>=20 and totals[a]['X']['hitR']<=1 for a in ('B','T'))
    def claims(a):
        t=totals[a]
        x=cross[a]
        neg=t['Flat']['spectral']>=20 and t['Flat']['covered']<=1
        result={k:bool(ctrl and neg and t['X'][k]>=20) for k in ('covered','beyond','spread')}
        result['clock']=bool(ctrl and t['X']['clock']>=20 and t['Flat']['clock']>=20)
        result['blind']=bool(ctrl and x['C']>=20 and all(t[c]['callC']<=1 for c in CASES[1:]))
        result['gain']=bool(result['blind'] and all(x['win'+m]>=12 and x['lose'+m]<=1 for m in ('R','V')))
        return result
    h=claims('H')
    codec=claims('D')
    return dict(control=bool(ctrl),**h,**{k+'_shared':h[k] and codec[k] for k in h})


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
            for k in DETAIL+['minF','minExtra','minRest','ties']:
                x=[v[k] for v in rows if v[k]>=0] if k=='ties' else [v[k] for v in rows if v[k]>-3.]
                t[k]=float(np.median(x)) if x else None
            totals[a][c]=t
        assert all(len(w)==4 for w in by_draw)
        good={m:{d for d,row in enumerate(by_draw) if all(v['hit'+m] for v in row)} for m in MODES}
        x={m:len(good[m]) for m in MODES}
        for m in ('R','V'):
            x['win'+m]=len(good['C']-good[m])
            x['lose'+m]=len(good[m]-good['C'])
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
        k=q['draw'],q['case'],q['receiver'],q['shift']
        assert k not in keys and q['shift'] in BASE
        keys[k]=i
        for ph,p in np.ndindex(3,2):
            row=int(group[ph,p])
            assert truth[row]==dict(q,row=row,shift=q['shift']+27*p,phase=ph)
            found[row]={a:t for a,(t,g) in matrices(data,row).items()}
    assert len(keys)==384 and len(found)==2304
    rows,scenes=[],[]
    for d in range(24):
        perm=permutations(d)
        for c in CASES:
            for j,a in enumerate(ARMS):
                part=[measure(d,c,r,j,keys[d,c,r,k],truth,found,z,perm[r]) for r in (0,1) for k in BASE]
                rows.extend(item for item,_ in part)
                scenes.append(scene(d,c,a,part))
    assert len(rows)==2688 and len(scenes)==672
    result=summarize(scenes)
    filenames={}
    for name,values in [('records',rows),('scenes',scenes)]:
        path=ROOT/('s74-'+name+'.csv')
        if check:
            with path.open(newline='') as f:
                assert list(csv.DictReader(f))==[{k:str(v) for k,v in w.items()} for w in values]
        else:
            with path.open('x',newline='') as f:
                writer=csv.DictWriter(f,list(values[0]),lineterminator='\n')
                writer.writeheader()
                writer.writerows(values)
        filenames[path.name]=sha(path)
    path=ROOT/'s74-results.json'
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
    print('PASS S74 direction and clock tests',sha(LEDGER),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    assert sys.argv[1:] in ([],['--check'])
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
