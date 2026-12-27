"""S77. Score locked direction candidates, geometry calls and previous split."""
import sys,csv,json,time
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s77_source import ARMS,CASES,SHIFTS,DEN,parameters,sha
from s77_predict import SEAL,PRED,LOCK,load,slot,matrices,extra,MODES
TRUTH=ROOT/'s77-truth.json'
LEDGER=ROOT/'s77-ledger.json'
FLAGS='valid hit call oldhit oldcall radial axial candhit candidate'.split()
COUNT=['peaks','available']
DETAIL=['R','L']
POS=('X','Match')
NEG=('Rank','Flat','Burst','Ring','Noise')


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
    radius,axis,candidate,call=extra(z,14*i+2*j+k)
    if g is None:
        assert radius==axis==-3. and not len(candidate) and not len(call)
    else:
        assert len(candidate) in (0,len(g))
    assert not len(call) or np.array_equal(call,candidate)
    valid=good and g is not None and min(radius,axis)>=0
    result=dict(arm=a,mode=m,case=c,draw=d,receiver=r,peaks=sum(len(t) for t in tracks),
                available=int(g is not None),valid=int(valid),call=int(bool(len(call))),
                oldcall=int(bool(len(old))),candidate=int(bool(len(candidate))),
                radial=int(valid and radius<=.4),axial=int(valid and axis>=.75),
                R=float(radius) if valid else -3.,L=float(axis) if valid else -3.)
    sign=parameters(d,r)[1][1] if c in POS+('Rank',) else None
    if c in POS:
        assert np.array_equal(sign,meta['labels'])
    def accuracy(b):
        if sign is None or not valid or not len(b):
            return -1
        n=int((b==sign).sum())
        return max(n,30-n)
    result['correct']=accuracy(candidate)
    result['candhit']=int(result['correct']>=26)
    for key,y in [('hit',call),('oldhit',old)]:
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
        t[k]=int((any if k in ('call','oldcall') else all)(v[k] for v in rows))
    for k in DETAIL:
        t[k]=float(np.mean([v[k] for v in rows])) if t['valid'] else -3.
    return t


def pair(index,d,a,m):
    row=dict(arm=a,mode=m,draw=d)
    for name,key,x,y,cut in [('radius','R','Rank','Match',.20),('axis','L','Match','Ring',.125)]:
        values=[]
        for r in (0,1):
            p,q=[index[a,m,d,r,c][key] for c in (x,y)]
            diff=p-q if min(p,q)>=0 else -100.
            row[name+str(r)]=diff
            values.append(diff)
        row[name]=int(min(values)>=cut)
        row[name+'full']=int(min(values)>-100.)
    row['both']=row['radius']*row['axis']
    return row


def gates(totals,cross):
    ctrl=True
    for m in MODES:
        u=totals['U'][m]
        ctrl=ctrl and cross['U'][m]['joint']>=20 and not u['Noise']['available']
        for a in ('B','T'):
            for c in POS:
                v=totals[a][m][c]
                ctrl=ctrl and v['valid']>=20 and v['hit']<=1
    def claims(a):
        t=totals[a]['V4']
        x=cross[a]['V4']
        blind=ctrl and x['joint']>=20 and all(t[c]['call']<=1 for c in NEG)
        return dict(blind=blind,gain=blind and x['wins']>=12 and x['losses']<=1,
                    radius=ctrl and x['radius']>=20,axis=ctrl and x['axis']>=20,
                    candidate=ctrl and min(t[c]['candhit'] for c in POS)>=20)
    h=claims('H')
    codec=claims('D')
    return dict(control=ctrl,**h,**{k+'_shared':h[k] and codec[k] for k in h})


def summarize(scenes,records):
    index={(v['arm'],v['mode'],v['draw'],v['receiver'],v['case']):v for v in records}
    keys={(v['arm'],v['mode'],v['draw'],v['case']):v for v in scenes}
    assert len(index)==len(records)==4704 and len(keys)==len(scenes)==2352
    totals,cross,pairs={},{},[]
    for a in ARMS:
        totals[a]={}
        cross[a]={}
        for m in MODES:
            t={}
            for c in CASES:
                data=[keys[a,m,d,c] for d in range(24)]
                v={k:sum(x[k] for x in data) for k in FLAGS+COUNT}
                for k in DETAIL:
                    z=[x[k] for x in data if x['valid']]
                    v[k]=float(np.median(z)) if z else None
                t[c]=v
            joint,old=[{d for d in range(24) if all(keys[a,m,d,c][flag] for c in CASES)}
                       for flag in ('hit','oldhit')]
            local=[pair(index,d,a,m) for d in range(24)]
            for x in local:
                x['joint']=int(x['draw'] in joint)
                x['old']=int(x['draw'] in old)
            pairs.extend(local)
            metrics={k:sum(v[k] for v in local) for k in ('radius','axis','both','radiusfull','axisfull')}
            for key in ('radius','axis'):
                values=[(v[key+'0']+v[key+'1'])/2 for v in local if v[key+'full']]
                metrics[key+'Median']=float(np.median(values)) if values else None
            totals[a][m]=t
            cross[a][m]=dict(joint=len(joint),old=len(old),wins=len(joint-old),losses=len(old-joint),**metrics)
    return dict(totals=totals,cross=cross,gates=gates(totals,cross)),pairs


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
    assert len(keys)==336 and len(found)==4032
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
    filenames={}
    for name,values in [('records',rows),('scenes',scenes),('pairs',pairs)]:
        path=ROOT/('s77-'+name+'.csv')
        if check:
            with path.open(newline='') as f:
                assert list(csv.DictReader(f))==[{k:str(v) for k,v in w.items()} for w in values]
        else:
            with path.open('x',newline='') as f:
                writer=csv.DictWriter(f,list(values[0]),lineterminator='\n')
                writer.writeheader()
                writer.writerows(values)
        filenames[path.name]=sha(path)
    path=ROOT/'s77-results.json'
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
    print('PASS S77 geometry and candidate tests',sha(LEDGER),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    assert sys.argv[1:] in ([],['--check'])
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
