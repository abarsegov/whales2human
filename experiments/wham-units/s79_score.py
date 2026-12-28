"""S79. Score locked direction candidates, geometry, central interval and previous split."""
import sys,csv,json,time
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s79_source import ARMS,CASES,SHIFTS,DEN,parameters,sha,curves,polarity
from s79_predict import SEAL,PRED,LOCK,load,slot,matrices,extra,MODES
TRUTH=ROOT/'s79-truth.json'
LEDGER=ROOT/'s79-ledger.json'
FLAGS='valid hit call oldhit oldcall geohit geocall radial axial candhit candidate'.split()
COUNT=['peaks','available']
DETAIL=['R','L','F']
POS=CASES[:4]
STEEP=CASES[4:8]
NEG=CASES[4:]
FAMILIES=(('binary',POS),('steep',STEEP))


def within(g,signs,rank,sharp):
    if not len(signs):
        return -3.
    c=(g+g.T)*.5-(np.eye(30)-1/30)*(np.trace(g)/29)
    v=np.linalg.eigh(c)[1][:,-1]
    assert np.array_equal(np.sign(v*v[0]),signs)
    s=np.sign(rank)
    z=float(v@s)
    if abs(z)<=1.e-10:
        return -3.
    p=np.eye(30)-(np.ones((30,30))+np.outer(s,s))/30
    x=p@(v*np.sign(z))
    y=p@(curves(rank)[0] if sharp else rank)
    a,b=np.linalg.norm(x),np.linalg.norm(y)
    if min(a,b)<=1.e-10:
        return -3.
    return float((x@y)/(a*b))


def match(bits1,bits2):
    if not bits1 or not bits2:
        return -1
    assert len(bits1)==len(bits2)==30
    n=sum(a==b for a,b in zip(bits1,bits2))
    return max(n,30-n)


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
    _,z,*_=parameters(d,r)
    s,rank=z[1],z[2]
    swap=s*polarity(d,rank)
    changed=c in ('Swap','Switch')
    sign=swap if changed else s if c!='Noise' else None
    other=s if changed else swap
    if c in POS:
        assert np.array_equal(sign,meta['labels'])
    def accuracy(b):
        if sign is None or not valid or not len(b):
            return -1
        n=int((b==sign).sum())
        return max(n,30-n)
    result['correct']=accuracy(candidate)
    result['candhit']=int(result['correct']>=26)
    bits=''.join('+' if v==1 else '-' for v in candidate) if valid else ''
    result['bits']=bits
    result['wrong']=match(bits,''.join('+' if v==1 else '-' for v in other)) if c in POS+STEEP else -1
    for target in ('Rank','Sharp'):
        result['corr'+target]=within(g,candidate,rank,target=='Sharp') if valid and c in (target,'Match') else -3.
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
    return t


def pair(index,d,a,m):
    out=dict(arm=a,mode=m,draw=d)
    def pick(r,c):
        return index[a,m,d,r,c]
    for label,family in FAMILIES:
        root=family[0]
        for name,c in zip(('Swap','Phase','Back'),family[1:]):
            k=label+name
            passes=[]
            for r in (0,1):
                p,q=pick(r,root),pick(r,c)
                same=match(p['bits'],q['bits'])
                out[k+str(r)]=same
                good=p['correct']>=26 and q['correct']>=26
                if name=='Swap':
                    good=good and all(v['correct']-v['wrong']>=6 for v in (p,q))
                else:
                    good=good and same>=24
                passes.append(good)
            out[k]=int(all(passes))
        out[label]=int(all(out[label+n] for n in ('Swap','Phase','Back')))
    out['both']=out['binary']*out['steep']
    for tag in ('Rank','Sharp'):
        for k,c in [('true'+tag,tag),('null'+tag,'Match')]:
            values=[pick(r,c)['corr'+tag] for r in (0,1)]
            out[k+'0'],out[k+'1']=values
            out[k]=int(min(values)>=.40)
    return out


INTER=[f+x for f,_ in FAMILIES for x in ('Swap','Phase','Back')]
TARGET=['trueRank','nullRank','trueSharp','nullSharp']


def gates(totals,cross):
    ctrl=True
    for m in MODES:
        u=totals['U'][m]
        ctrl=ctrl and cross['U'][m]['calibration']>=20 and not u['Noise']['available']
        ctrl=ctrl and all(u[c]['valid']>=20 for c in STEEP)
        for a in ('B','T'):
            for c in POS:
                v=totals[a][m][c]
                ctrl=ctrl and v['valid']>=20 and v['hit']<=1
    def eligible(a):
        t=totals[a]['V4']
        return all(t[c]['valid']>=20 and t[c]['candidate']>=20 and t[c]['candhit']<=1 for c in ('Flat','Burst'))
    def magnitude(a,tag):
        x=cross[a]['V4']
        return (min(x[k+tag+'Full'] for k in ('true','null'))>=20
                and x['true'+tag]>=20 and x['null'+tag]<=1)
    intervention=ctrl and eligible('U') and min(cross['U']['V4'][f] for f in ('binary','steep'))>=20
    def claims(a):
        t=totals[a]['V4']
        x=cross[a]['V4']
        out={'blind':ctrl and x['joint']>=20 and all(t[c]['call']<=1 for c in NEG)}
        for f in ('binary','steep','both'):
            out[f]=intervention and eligible(a) and x[f]>=20
        for tag in ('Rank','Sharp'):
            out['magnitude'+tag]=ctrl and magnitude('U',tag) and magnitude(a,tag)
        return out
    h=claims('H')
    codec=claims('D')
    return dict(control=ctrl,interventionControl=intervention,rankControl=ctrl and magnitude('U','Rank'),
                sharpControl=ctrl and magnitude('U','Sharp'),**h,**{k+'_shared':h[k] and codec[k] for k in h})


def summarize(scenes,records):
    index={(v['arm'],v['mode'],v['draw'],v['receiver'],v['case']):v for v in records}
    keys={(v['arm'],v['mode'],v['draw'],v['case']):v for v in scenes}
    assert len(index)==len(records)==8064 and len(keys)==len(scenes)==4032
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
                    z=[x[k] for x in data if x[k]>=0]
                    v[k]=float(np.median(z)) if z else None
                t[c]=v
            joint,old,geo=[{d for d in range(24) if all(keys[a,m,d,c][flag] for c in CASES)}
                       for flag in ('hit','oldhit','geohit')]
            calibration={d for d in range(24) if all(keys[a,m,d,c]['hit'] for c in CASES if c not in STEEP)}
            local=[pair(index,d,a,m) for d in range(24)]
            for x in local:
                x['joint']=int(x['draw'] in joint)
                x['old']=int(x['draw'] in old)
                x['geometry']=int(x['draw'] in geo)
                x['calibration']=int(x['draw'] in calibration)
            pairs.extend(local)
            metrics={k:sum(v[k] for v in local) for k in INTER+TARGET+['binary','steep','both']}
            for key in INTER+TARGET:
                valid=-1 if key in INTER else -3
                values=[(v[key+'0']+v[key+'1'])/2 for v in local if min(v[key+'0'],v[key+'1'])>valid]
                metrics[key+'Full']=len(values)
                metrics[key+'Median']=float(np.median(values)) if values else None
            totals[a][m]=t
            cross[a][m]=dict(joint=len(joint),old=len(old),geometry=len(geo),calibration=len(calibration),
                             wins=len(joint-geo),losses=len(geo-joint),**metrics)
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
    filenames={}
    for name,values in [('records',rows),('scenes',scenes),('pairs',pairs)]:
        path=ROOT/('s79-'+name+'.csv')
        if check:
            with path.open(newline='') as f:
                assert list(csv.DictReader(f))==[{k:str(v) for k,v in w.items()} for w in values]
        else:
            with path.open('x',newline='') as f:
                writer=csv.DictWriter(f,list(values[0]),lineterminator='\n')
                writer.writeheader()
                writer.writerows(values)
        filenames[path.name]=sha(path)
    path=ROOT/'s79-results.json'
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
    print('PASS S79 sign interventions and within-sign tests',sha(LEDGER),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    assert sys.argv[1:] in ([],['--check'])
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
