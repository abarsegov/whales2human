"""S81. Score locked direction candidates, geometry, central interval and triplet order."""
import sys,csv,json,time,itertools
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s81_source import ARMS,CASES,SHIFTS,DEN,parameters,sha,curves,polarity
from s81_predict import SEAL,PRED,LOCK,load,slot,matrices,extra,MODES
TRUTH=ROOT/'s81-truth.json'
LEDGER=ROOT/'s81-ledger.json'
FLAGS='valid hit call oldhit oldcall geohit geocall radial axial candhit candidate complete ordered'.split()
COUNT=['peaks','available']
DETAIL=['R','L','F','total','pure','mixed','opposite','unresolved']
POS=CASES[:4]
LINEAR=CASES[4:8]
NEG=CASES[4:]
NULL=('Match','Phase','Back','Flat','Burst')
TRI=np.array(list(itertools.combinations(range(30),3)))
assert TRI.shape==(4060,3)


def middle(x):
    assert np.shape(x)==(30,)
    v=x[TRI]
    order=np.argsort(v,axis=1)
    y=np.take_along_axis(v,order,axis=1)
    ties=np.min(np.diff(y,axis=1),axis=1)<=1.e-10
    return np.where(ties,-1,TRI[np.arange(4060),order[:,1]])


def order_stats(item,coord,identity,rank,c):
    # Truth enters only here, after loading the locked coordinate.
    ok=bool(item['valid'] and len(coord)==30)
    item.update(complete=int(ok),ordered=0,total=-1,pure=-1,mixed=-1,opposite=-1,unresolved=-1)
    item['_canon']=item['_correct']=item['_mixed']=None
    if not ok:
        return
    assert sorted(identity)==list(range(30))
    canonical=np.empty(30)
    canonical[identity]=coord
    item['_canon']=middle(canonical).astype(np.int8)
    if c=='Swap':
        return
    true=middle(rank)
    alternative=middle(np.sign(rank)-rank)
    mix=true!=alternative
    assert mix.sum()==3150 and np.sum(~mix)==910
    projected=middle(coord)
    if c=='Reverse':
        true,alternative=alternative,true
    correct=projected==true
    total=int(correct.sum())
    mixed=int(correct[mix].sum())
    other=int(np.count_nonzero(projected[mix]==alternative[mix]))
    item.update(total=total,pure=total-mixed,mixed=mixed,opposite=other,unresolved=int((projected<0).sum()),
                ordered=int(total-mixed>=455 and mixed>=1969))
    if c in ('Rank','Reverse'):
        item['_correct']=correct
        item['_mixed']=mix


def measure(d,c,r,j,i,truth,found,z,m):
    group=z['groups'][i]
    a=ARMS[j]
    meta=truth[group[0,0]]
    times=np.asarray(meta['samples'],dtype=np.int64)*DEN
    tracks=[found[row][a] for row in group.ravel()]
    assert z['counts'][i,j].ravel().tolist()==[len(t) for t in tracks]
    good=all(len(y)==len(times)==30 and np.max(abs(y-times))<=560*DEN for y in tracks)
    k=MODES.index(m)
    g,old=slot(z,i,j,k)
    radius,axis,f,candidate,geo,call=extra(z,14*i+2*j+k)
    if g is None:
        assert radius==axis==-3. and not len(candidate) and not len(call)
    else:
        assert len(candidate) in (0,len(g))
    assert not len(geo) or np.array_equal(geo,candidate)
    assert np.array_equal(call,geo if f>=.4 else np.empty(0,np.int8))
    assert (f>0)==bool(len(candidate))
    valid=good and g is not None and min(radius,axis)>=0
    result=dict(arm=a,mode=m,case=c,draw=d,receiver=r,peaks=sum(len(t) for t in tracks),
                available=int(g is not None),valid=int(valid),call=int(bool(len(call))),
                oldcall=int(bool(len(old))),geocall=int(bool(len(geo))),candidate=int(bool(len(candidate))),
                radial=int(valid and radius<=.4),axial=int(valid and axis>=.75),
                R=float(radius) if valid else -3.,L=float(axis) if valid else -3.,F=float(f) if valid else -3.)
    lo,hi=z['candidate_ptr'][14*i+2*j+k:14*i+2*j+k+2]
    coord=z['coord'][lo:hi]
    assert np.array_equal(np.sign(coord),candidate)
    _,params,*_=parameters(d,r)
    s,rank=params[1],params[2]
    sign=s*polarity(d,rank) if c=='Swap' else s if c!='Noise' else None
    if c in POS:
        assert np.array_equal(sign,meta['labels'])
    def accuracy(b):
        if sign is None or not valid or not len(b):
            return -1
        n=int((b==sign).sum())
        return max(n,30-n)
    result['correct']=accuracy(candidate)
    result['candhit']=int(result['correct']>=26)
    order_stats(result,coord,meta['identity'],rank,c)
    for key,y in [('hit',call),('oldhit',old),('geohit',geo)]:
        if c in POS:
            result[key]=int(accuracy(y)>=26)
        else:
            result[key]=int((valid or c=='Noise') and not len(y))
    return result


def scene(d,c,a,m,rows):
    assert len(rows)==2
    t=dict(arm=a,mode=m,case=c,draw=d)
    for k in COUNT:
        t[k]=sum(v[k] for v in rows)
    for k in FLAGS:
        t[k]=int((any if k in ('call','oldcall','geocall') else all)(v[k] for v in rows))
    for k in DETAIL:
        t[k]=float(np.mean([v[k] for v in rows])) if all(v[k]>=0 for v in rows) else -3.
    a0,a1=[v['_canon'] for v in rows]
    t['agree']=int(((a0==a1)&(a0>=0)).sum()) if t['complete'] else -1
    return t


TESTS=['joint','geometry','old','calibration','order','reverse','phase','back','direct','both','directComplete']


def gates(totals,cross):
    calibration=True
    for m in MODES:
        u=totals['U'][m]
        calibration=calibration and cross['U'][m]['calibration']>=20 and u['Sharp']['valid']>=20 and not u['Noise']['available']
        for a in ('B','T'):
            for name in POS:
                x=totals[a][m][name]
                calibration=calibration and x['valid']>=20 and x['hit']<=1
    def order(a):
        v=totals[a]['V4']
        return cross[a]['V4']['order']>=20 and all(v[k]['complete']>=20 and v[k]['ordered']<=1 for k in NULL)
    u=cross['U']['V4']
    ctrl1=calibration and order('U')
    ctrl2=calibration and u['direct']>=20
    def claims(a):
        x=cross[a]['V4']
        blind=calibration and x['joint']>=20 and all(totals[a]['V4'][k]['call']<=1 for k in NEG)
        success=ctrl1 and order(a)
        stable=ctrl2 and x['direct']>=20
        return dict(blind=blind,order=success,direct=stable,both=success and stable and min(u['both'],x['both'])>=20)
    h,d=claims('H'),claims('D')
    return dict(control=calibration,orderControl=ctrl1,directControl=ctrl2,**h,**{k+'_shared':h[k] and d[k] for k in h})


def summarize(scenes,records):
    index={(v['arm'],v['mode'],v['draw'],v['receiver'],v['case']):v for v in records}
    keys={(v['arm'],v['mode'],v['draw'],v['case']):v for v in scenes}
    assert len(index)==len(records)==8064 and len(keys)==len(scenes)==4032
    totals,cross,pairs={},{},[]
    for a in ARMS:
        totals[a]={}
        cross[a]={}
        for m in MODES:
            totals[a][m]={}
            for c in CASES:
                data=[keys[a,m,d,c] for d in range(24)]
                v={k:sum(x[k] for x in data) for k in FLAGS+COUNT}
                for k in DETAIL+['agree']:
                    z=[x[k] for x in data if x[k]>=0]
                    v[k]=float(np.median(z)) if z else None
                totals[a][m][c]=v
            local=[]
            for d in range(24):
                q={c:keys[a,m,d,c] for c in CASES}
                row=dict(arm=a,mode=m,draw=d)
                for col,flag in [('joint','hit'),('geometry','geohit'),('old','oldhit')]:
                    row[col]=int(all(k[flag] for k in q.values()))
                row['calibration']=int(all(q[c]['hit'] for c in CASES if c!='Sharp'))
                row['order']=int(all(q[c]['ordered'] for c in LINEAR))
                for k,c in zip(('reverse','phase','back'),LINEAR[1:]):
                    row[k]=q['Rank']['ordered']*q[c]['ordered']
                for c in LINEAR+('Match','Sharp','Flat','Burst'):
                    row[c+'Agree']=q[c]['agree']
                    row[c+'Ordered']=q[c]['ordered']
                row['directComplete']=int(all(q[c]['complete'] for c in LINEAR+('Match',)))
                row['diff']=q['Rank']['agree']-q['Match']['agree'] if min(q['Rank']['agree'],q['Match']['agree'])>=0 else -5000
                row['direct']=int(row['directComplete'] and row['diff']>=406 and min(q[c]['agree'] for c in LINEAR)>=2030)
                row['both']=row['order']*row['direct']
                counts=[]
                for r in (0,1):
                    x,y=[index[a,m,d,r,c] for c in ('Rank','Reverse')]
                    if x['complete'] and y['complete']:
                        assert np.array_equal(x['_mixed'],y['_mixed'])
                        same=x['_correct']&y['_correct']
                        k=int(same[x['_mixed']].sum())
                        counts.append((k,int(same.sum())-k))
                row['changed'],row['stable']=np.mean(counts,axis=0).tolist() if len(counts)==2 else (-1.,-1.)
                local.append(row)
            pairs.extend(local)
            out={k:sum(q[k] for q in local) for k in TESTS}
            for k in ('changed','stable','diff'):
                threshold=-5000 if k=='diff' else -1
                vals=[v[k] for v in local if v[k]>threshold]
                out[k+'Full']=len(vals)
                out[k+'Median']=float(np.median(vals)) if vals else None
            cross[a][m]=out
    return dict(totals=totals,cross=cross,gates=gates(totals,cross)),pairs


def main(check):
    start=time.process_time()
    assert json.loads(LOCK.read_text())==dict(seal=sha(SEAL),predictions=sha(PRED))
    from s81_distance import verify_lock
    verify_lock()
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
    assert len(keys)==576 and len(found)==6912
    rows,scenes=[],[]
    for d in range(24):
        for c in CASES:
            for j,a in enumerate(ARMS):
                for m in MODES:
                    part=[measure(d,c,r,j,keys[d,c,r],truth,found,z,m) for r in (0,1)]
                    rows.extend(part)
                    scenes.append(scene(d,c,a,m,part))
    result,pairs=summarize(scenes,rows)
    assert len(pairs)==336
    rows=[{k:v for k,v in q.items() if not k.startswith('_')} for q in rows]
    filenames={}
    for name,values in [('records',rows),('scenes',scenes),('pairs',pairs)]:
        path=ROOT/('s81-'+name+'.csv')
        if check:
            with path.open(newline='') as f:
                assert list(csv.DictReader(f))==[{k:str(v) for k,v in w.items()} for w in values]
        else:
            with path.open('x',newline='') as f:
                writer=csv.DictWriter(f,list(values[0]),lineterminator='\n')
                writer.writeheader()
                writer.writerows(values)
        filenames[path.name]=sha(path)
    path=ROOT/'s81-results.json'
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
    print('PASS S81 triplet order and direct agreement',sha(LEDGER),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    assert sys.argv[1:] in ([],['--check'])
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
