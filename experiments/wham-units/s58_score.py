"""S58. Unseal native pulse times only after anonymous predictions are frozen."""
import sys,json,csv,time
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s58_source import sha,code,CASES,VIEWS,DEN
from s58_predict import BANK,SEAL,PROP,LOCK,STEP
TRUTH=ROOT/'s58-truth.json'
LEDGER=ROOT/'s58-ledger.json'
UNIT=16*DEN
FAMILIES=('Short','Long')


def inputs():
    stamp=json.loads(SEAL.read_text())
    lock=json.loads(LOCK.read_text())
    assert lock['seal']==sha(SEAL) and lock['predictions']==sha(PROP)
    assert stamp['bank']==sha(BANK) and stamp['truth']==sha(TRUTH)
    assert stamp['seconds']<3600 and stamp['prior']==23506 and stamp['projection_error']<1.e-8
    assert all(code(ROOT/n)==h for n,h in stamp['scripts'].items())
    pred=json.loads(PROP.read_text())
    truth=json.loads(TRUTH.read_text())
    with np.load(BANK,allow_pickle=False) as z:
        clocks=z['ticks']
    assert len(pred)==960 and len(truth)==480 and clocks.shape==(480,459)
    return pred,truth,clocks


def track(r,p,clock):
    native=np.array(r['samples'],dtype=np.int64)*DEN
    c=clock[p['peaks']]
    f=np.asarray(p['fine'],dtype=np.int64)
    assert len(f)==len(c) and (abs(f-c)<=STEP//2).all()
    complete=len(c)==30 and bool((abs(c-native)<=560*DEN).all())
    def err(y):
        return int(abs(np.diff(y)-np.diff(native)).sum()) if complete else -1
    return dict(native=native,c=c,f=f,complete=complete,coarse=err(c),fine=err(f))


def compare(x,y):
    signs=np.sign(y['native']-x['native'])
    assert (abs(y['native']-x['native'])==64*DEN).all() and not signs.sum()
    empty=dict(same=0,right=0,reverse=0,tie=0,sham_right=0,delta_sum=0,direction=0,sham=0)
    if not (x['complete'] and y['complete']):
        return empty
    same=x['c']==y['c']
    n=int(same.sum())
    change=y['f']-x['f']
    signed=(change*signs)[same]
    sham=(change*np.roll(signs,-7))[same]
    right=int((signed>0).sum())
    bogus=int((sham>0).sum())
    return dict(same=n,right=right,reverse=int((signed<0).sum()),tie=int((signed==0).sum()),
                sham_right=bogus,delta_sum=int(signed.sum()),
                direction=int(n>=15 and 4*right>=3*n),sham=int(n>=15 and 4*bogus>=3*n))


def decision(d,a,group,noise):
    assert len(group)==8 and len(noise)==4
    ok=all(q['complete'] for q in group)
    sums=[sum(q[k] for q in group) if ok else -1 for k in ('coarse_sum','fine_sum')]
    both=all(sum(q['fine_sum']-q['coarse_sum'] for q in group if q['family']==name)<0
             for name in FAMILIES)
    return dict(draw=d,arm=a,complete=int(ok),noise_clear=int(not any(noise)),
                direction=int(ok and all(q['direction'] for q in group)),
                sham=int(ok and all(q['sham'] for q in group)),
                interval=int(ok and sums[0]>0 and 10*sums[1]<=9*sums[0] and both),
                coarse_sum=sums[0],fine_sum=sums[1])


def evaluate(pred,truth,clocks,draws):
    by={(q['draw'],q['case'],q['view']):q for q in truth}
    p={(q['row'],q['arm']):q for q in pred}
    assert len(by)==len(truth) and len(p)==len(pred)
    pairs=[]
    scenes=[]
    negatives=[]
    for d in draws:
        for arm in ('H','A'):
            group=[]
            noise=[]
            for v in VIEWS:
                r=by[d,'Noise',v]
                count=len(p[r['row'],arm]['peaks'])
                noise.append(count)
                negatives.append(dict(draw=d,arm=arm,view=v,peaks=count))
                for fam in FAMILIES:
                    xy=[]
                    for side in 'XY':
                        r=by[d,fam+side,v]
                        i=r['row']
                        xy.append(track(r,p[i,arm],clocks[i]))
                    x,y=xy
                    good=int(x['complete'] and y['complete'])
                    group.append(dict(draw=d,arm=arm,view=v,family=fam,complete=good,
                                xpeaks=len(x['c']),ypeaks=len(y['c']),
                                coarse_sum=x['coarse']+y['coarse'] if good else -1,
                                fine_sum=x['fine']+y['fine'] if good else -1,**compare(x,y)))
            pairs.extend(group)
            scenes.append(decision(d,arm,group,noise))
    return scenes,pairs,negatives


def results(scenes,pairs,negatives):
    out={}
    for a in ('H','A'):
        ss=[q for q in scenes if q['arm']==a]
        nc=[q for q in negatives if q['arm']==a]
        counts={k:sum(q[k] for q in ss) for k in ('complete','noise_clear','direction','sham','interval')}
        valid=counts['complete']>=20 and counts['noise_clear']>=20
        ids={q['draw'] for q in ss if q['complete']}
        describe={}
        for name in ('Both',*FAMILIES):
            pp=[q for q in pairs if q['arm']==a and q['draw'] in ids and
                (name=='Both' or name==q['family'])]
            s={k:sum(q[k] for q in pp) for k in ('same','right','sham_right','reverse','tie',
                                                'delta_sum','coarse_sum','fine_sum')}
            assert s['same']==s['right']+s['tie']+s['reverse']
            n=58*len(pp)
            describe[name]=dict(**s,eligible_pool=len(pp)*30,intervals=n,
                 coarse_ms=s['coarse_sum']/(UNIT*n) if n else None,
                 fine_ms=s['fine_sum']/(UNIT*n) if n else None,
                 signed_movement_ms=s['delta_sum']/(UNIT*s['same']) if s['same'] else None)
        lower=sum(q['fine_sum']<q['coarse_sum'] for q in ss if q['complete'])
        higher=sum(q['fine_sum']>q['coarse_sum'] for q in ss if q['complete'])
        out[a]=dict(**counts,lower=lower,higher=higher,equal=len(ids)-lower-higher,
                    noise_peaks=sum(q['peaks'] for q in nc),
                    noise_views=sum(q['peaks']>0 for q in nc),
                    controls=valid,direction_pass=valid and counts['direction']>=20 and counts['sham']<=1,
                    interval_pass=valid and counts['interval']>=20,description=describe)
    return out


def toy():
    ticks=np.arange(459,dtype=np.int64)*STEP
    anchors=20+13*np.arange(30)
    s=np.tile([1,1,-1,-1,-1,1],5)
    def make(sign):
        samples=np.rint(ticks[anchors]/DEN).astype(int)+32*s*sign
        return track(dict(samples=samples),dict(peaks=anchors,fine=samples*DEN),ticks)
    x,y=make(-1),make(1)
    z=compare(x,y)
    assert z['same']==30 and z['right']==30 and z['direction']==1 and z['sham']==0
    assert x['fine']==y['fine']==0 and x['coarse']>0
    assert not compare(dict(x,complete=False),y)['direction']
    assert compare(dict(x,f=y['f']),y)['tie']==30
    print('PASS manufactured displacement, tie and missing peak')


def main():
    if sys.argv[1:]==['--toy']:
        toy()
        return
    check=sys.argv[1:]==['--check']
    assert check or (len(sys.argv)==1 and not LEDGER.exists())
    start=time.process_time()
    scenes,pairs,noise=evaluate(*inputs(),range(24))
    assert (len(scenes),len(pairs),len(noise))==(48,384,192)
    files={}
    for name,rows in [('scenes',scenes),('pairs',pairs),('noise',noise)]:
        path=ROOT/('s58-'+name+'.csv')
        if check:
            with path.open(newline='') as f:
                assert list(csv.DictReader(f))==[{k:str(v) for k,v in w.items()} for w in rows]
        else:
            with path.open('x',newline='') as f:
                w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
                w.writeheader()
                w.writerows(rows)
        files[path.name]=sha(path)
    r=results(scenes,pairs,noise)
    path=ROOT/'s58-results.json'
    if check:
        assert r==json.loads(path.read_text())
    else:
        with path.open('x') as f:
            json.dump(r,f,indent=2,allow_nan=False)
    files[path.name]=sha(path)
    meta=dict(lock=sha(LOCK),files=files)
    if check:
        assert meta==json.loads(LEDGER.read_text())
    else:
        with LEDGER.open('x') as f:
            json.dump(meta,f,indent=2)
    print('PASS S58 score ledger',sha(LEDGER),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    main()
