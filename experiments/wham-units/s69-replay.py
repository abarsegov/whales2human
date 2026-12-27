"""Check S69 inputs and recount locked decisions from the stored features."""
import sys,csv,json,time,hashlib
from pathlib import Path
from collections import Counter
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s69_source import render,parameters,crop,sha,CASES,SHIFTS,INDEX,ARMS,MODES
from s69_predict import load,SEAL,LOCK,PRED,combine,project
from s68_search_check import search_check
from s69_clean_check import verify
from s69_clocks import derive_clock,verify_clock,verify_crops
from s61_recount import decision
from s61_audit import native
from s69_bands import clean_check
from scipy.signal import fftconvolve
from s65_cross import reference,verify_axis,combined_factors
from s56_detector import retained_peaks
from s58_verify import matches_fine
TRUTH=ROOT/'s69-truth.json'
LEDGER=ROOT/'s69-ledger.json'


def table(name,n):
    with (ROOT/('s69-'+name+'.csv')).open(newline='') as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==n
    return rows


def part(data,name,row):
    ptr=data[name+'_ptr']
    return data[name][ptr[row]:ptr[row+1]]


def readout(data,row,name):
    if name in ('B','J','K','U'):
        t=part(data,'native',row)
    else:
        t=part(data,'times',row)
    if name=='B':
        v=part(data,'B',row)
        g=np.multiply.outer(v,v)
    elif name=='T':
        v=np.asarray([(int(y)-int(x))/88200 for x,y in zip(t,t[1:])])
        g=np.multiply.outer(np.insert(v,0,v[0]),np.insert(v,0,v[0])) if len(v) else np.zeros((len(t),len(t)))
    else:
        g=part(data,name,row).reshape((len(t),len(t)))
    return t,g


def calibration(saved):
    refs={}
    for key,vals in saved.items():
        n,r=map(int,key.split('-'))
        source=np.random.Generator(np.random.PCG64([26122768,25,n,r]))
        assert len(vals)==199
        computed=[]
        for _ in vals:
            a=source.standard_normal(size=(n,r))
            u,_=np.linalg.qr(a-a.mean(axis=0))
            computed.append(search_check(u@u.T)[1])
        np.testing.assert_allclose(computed,vals,atol=1e-10,rtol=0)
        assert np.array_equal(np.round(computed,10),np.round(vals,10))
        refs[n,r]=np.round(computed,10)
    return refs


def prediction(truth,measurements,ids,a,m,p,record,refs):
    b=ids[0]
    assert p['rows']==ids and b==p['base']==int(record['base'])
    q=truth[b]
    assert (q['draw'],q['case'],q['receiver'],q['shift'],a,m)==(
        int(record['draw']),record['case'],int(record['receiver']),int(record['shift']),
        record['arm'],record['mode'])
    tracks=[measurements[i,a] for i in ids]
    t=tracks[0][0].tolist()
    times=[w[0].tolist() for w in tracks]
    ready=all(len(v)==len(t) and all(abs(x-y)<=98784000 for x,y in zip(t,v)) for v in times)
    full=all(len(v)==len(q['samples']) and all(abs(x*88200-y)<=49392000 for x,y in zip(q['samples'],v))
             for v in times)
    grams=[w[1] for w in tracks]
    # Independently reconstruct the averaged Gram with factor concatenation.
    # Compare its singular subspace, then audit the discrete search on the
    # exact solver projector so that rounding cannot produce a different tie.
    ok,gram=combine(tracks)
    assert ok==ready
    approx=None
    if ready and len(t)>=10 and reference(grams) is not None:
        approx=combined_factors(grams)
    assert (approx is None)==(gram is None)
    if gram is not None:
        np.testing.assert_allclose(gram,approx,rtol=0,atol=2.e-8)
    g=None
    r=0
    score,step,j,reach=-1.,0,-1,-1
    if m=='Axis':
        if ready:
            assert verify_axis(grams,p['axis'])
        else:
            assert not any(p['axis'])
        call,labels=decision(p['axis'])
    else:
        g,r=project(gram,m)
        if approx is not None:
            u,values,_=np.linalg.svd(approx,full_matrices=False)
            k=min(len(t)//6,{'Line':1,'Space':4}[m],sum(values>1.e-8))
            if k and values[k-1]-values[k]<=1.e-8:
                k=0
            assert r==k
            if r:
                assert np.linalg.norm(g-u[:,:r]@u[:,:r].T)<1.e-5
                assert np.linalg.norm(g@g-g)<1.e-8
        if g is None:
            call,labels=0,[]
        else:
            labels,score,step,j=search_check(g)
            reach=int(np.count_nonzero(refs[len(g),r]>=np.round(score,10)))
            call=int(reach<10)
    assert (p['rank'],p['step'],p['anchor'],p['reach'])==(r,step,j,reach)
    assert (int(record['rank']),int(record['reach']))==(r,reach)
    assert abs(score-p['score'])<1.e-8 and abs(score-float(record['score']))<1.e-8
    assert (p['ready'],p['valid'],p['call'],p['labels'])==(ready,gram is not None,call,labels)
    correct=-1
    target=q['labels']
    if target and full and len(labels)==30:
        n=sum(x==y for x,y in zip(target,labels))
        correct=max(n,30-n)
    good=(call and correct>=26) if q['labels'] else (ready and not call)
    expected=dict(complete=full,ready=ready,valid=gram is not None,call=call,candidate=int(correct>=26),correct=correct,ok=good,
                  peaks=sum(len(v) for v in times))
    assert all(int(record[k])==v for k,v in expected.items())
    return {**expected,'labels':labels}


def subbands(x,times,s):
    # Independent windowed ideal bandpasses, FFT convolution and a common-origin projection.
    points=np.array(times,dtype=np.int64)//88200+s-16000
    if not len(points):
        return np.empty((0,0))
    u=np.arange(-128,129)
    w=np.hamming(257)
    k=np.arange(-640,641)
    centers=[]
    for a in (2500,3500,4500,5500):
        lo=a/8000
        hi=lo+.125
        h=(hi*np.sinc(u*hi)-lo*np.sinc(u*lo))*w
        e=fftconvolve(x,h,mode='same')**2
        env=e[points[:,None]+k]
        centers.append((env*k).sum(axis=1)/env.sum(axis=1))
    y=np.stack(centers)
    return y.T@(np.eye(4)-.25)@y


COLUMNS='n minus plus f R M E W Mminus Mplus Eminus Eplus Wminus Wplus'.split()


def independent_fit(points,ys):
    x=np.asarray(points,dtype=np.int64)
    # Reduce to the exact rational phase before computing complex exponentials.
    def mat(shift):
        z=np.exp((2j*np.pi/(16000*768))*(((x+shift)*44100)%(16000*768)))
        return np.stack([np.ones(30),z.imag,(z*z).imag,z.real,(z*z).real],axis=1)
    v=mat(0)
    q,r=np.linalg.qr(v,mode='reduced')
    if np.linalg.matrix_rank(r)<5:
        return None
    coef=np.linalg.solve(r,q.T@ys[0])
    def agreement(y,s):
        yhat=mat(s)@coef
        return 0. if yhat.std()<1.e-11 else float(np.corrcoef(y,yhat)[1,0]**2)
    fractions=[]
    for y in ys[1:]:
        same=sum(a==b for a,b in zip(y,ys[0]))
        fractions.append(min(same,30-same)/30)
    n,a,b=fractions
    f=(a+b)*.5
    R=agreement(ys[1],1393)
    m1,m2=agreement(ys[2],1347),agreement(ys[3],1439)
    e1,e2=agreement(ys[2],0),agreement(ys[3],0)
    w1,w2=agreement(ys[2],-1347),agreement(ys[3],-1439)
    M,E,W=(m1+m2)/2,(e1+e2)/2,(w1+w2)/2
    move=n<=.1 and f>=.2-1.e-12 and f-n>=.15-1.e-12
    predict=move and min(R,M)>=.5 and M-max(E,W)>=.2
    return [max(fractions)<=.1,move,predict],[n,a,b,f,R,M,E,W,m1,m2,e1,e2,w1,w2]


def audit(items,times,records,scene):
    pair=[]
    for r in (0,1):
        ps=items[r]
        assert len(ps)==4
        ys=[p['labels'] for p in ps]
        fit=None
        if len(times)==30 and all(p['complete'] and p['valid'] and len(p['labels'])==30
                                 and set(p['labels'])=={1,-1} for p in ps):
            fit=independent_fit(times,ys)
        status,metrics=fit or ([False]*3,[-1.]*14)
        rec=records[r]
        assert [int(rec[k]) for k in ('usable','stable','move','predict')]==[fit is not None,*status]
        np.testing.assert_allclose(metrics,[float(rec[k]) for k in COLUMNS],rtol=0,atol=1e-8)
        pair.append(([fit is not None,*status],metrics))
    ok=np.logical_and(pair[0][0],pair[1][0])
    obs=items[0]+items[1]
    calls=sum(int(p['call']) for p in obs)
    counts=dict(complete=all(p['complete'] for p in obs),calls=calls,ok=all(p['ok'] for p in obs),
                candidate=all(p['candidate'] for p in obs),incompatible=sum(not p['ready'] for p in obs),
                quiet=sum(p['peaks'] for p in obs)==0,any_call=calls>0,issued=calls==8,
                usable=ok[0],stable=ok[1],move=ok[2],predict=ok[3],move_issued=ok[2] and calls==8,
                predict_issued=ok[3] and calls==8,stable_recovery=ok[1] and all(p['candidate'] for p in obs))
    counts={k:int(v) for k,v in counts.items()}
    assert counts=={k:int(scene[k]) for k in counts}
    combined=np.mean([p[1] for p in pair],axis=0) if ok[0] else np.full(14,-1.)
    np.testing.assert_allclose(combined,[float(scene[k]) for k in COLUMNS],rtol=0,atol=1e-8)
    return counts,combined


def main():
    start=time.process_time()
    seal=json.loads(SEAL.read_text())
    assert seal['prior']==34834 and sha(TRUTH)==seal['truth']
    assert len({v['input'] for v in seal['inputs']})==len({v['codec'] for v in seal['inputs']})==1920
    assert json.loads(LOCK.read_text())==dict(seal=sha(SEAL),predictions=sha(PRED))
    ledger=json.loads(LEDGER.read_text())
    assert sha(LOCK)==ledger['lock'] and all(sha(ROOT/k)==v for k,v in ledger['files'].items())
    data=load()
    truth=json.loads(TRUTH.read_text())
    locked=json.loads(PRED.read_text())
    refs=calibration(locked['references'])
    pred={(p['base'],p['arm'],p['mode']):p for p in locked['rows']}
    rec={(int(t['base']),t['arm'],t['mode']):t for t in table('records',20160)}
    tests={(int(t['draw']),t['arm'],t['mode'],t['case'],int(t['receiver'])):t for t in table('tests',5040)}
    scenes={(int(t['draw']),t['arm'],t['mode'],t['case']):t for t in table('scenes',2520)}
    assert len(rec)==len(pred)==20160 and len(tests)==5040 and len(scenes)==2520 and len(truth)==1920
    order=np.random.default_rng([26122769,24,69]).permutation(1920).reshape(24,5,8,2)
    groups=np.array([order[d,c,z::4,r] for d,c,z,r in np.ndindex(24,5,4,2)])
    shuffle=np.random.default_rng([26122769,24,70]).permutation(960)
    assert np.array_equal(groups[shuffle],data['pairs'])
    totals={(a,m,c):Counter() for a in ARMS for m in MODES for c in CASES}
    distributions={key:[] for key in totals}
    high=peak=fine=0.
    pairs=0
    clean=[]
    for d in range(24):
        wave,info,_=render(d)
        high=max(high,verify(d,wave,info))
        clean.append(clean_check(d,wave))
        lo,hi,err=clean[-1]
        assert lo>159 and max(hi,err)<.01
        features={}
        for c,r in np.ndindex(5,2):
            audio=np.stack([crop(wave,c,r,s) for s in SHIFTS])
            pairs+=verify_crops(audio)
            for k,s in enumerate(SHIFTS):
                i=int(order[d,c,k,r])
                assert truth[i]==dict(row=i,draw=d,case=CASES[c],receiver=r,shift=s,**info[INDEX[c]])
                ticks=data['ticks'][i]
                assert verify_clock(s,ticks)
                x=audio[k]
                assert hashlib.sha256(x.tobytes()).hexdigest()==seal['inputs'][i]['input']
                times,b=native(x,ticks,16000-s)
                assert list(times)==part(data,'native',i).tolist()
                peak=max(peak,float(np.max(abs(b-part(data,'B',i)),initial=0)))
                u=subbands(x,times,s)
                fine=max(fine,float(np.max(abs(u.ravel()-part(data,'U',i)),initial=0)))
                raw=data['tracks'][i]
                p=retained_peaks(raw,ticks)
                found=part(data,'times',i)
                assert len(p)==len(found)
                assert all(matches_fine(raw,ticks,j,int(u))[0] for j,u in zip(p,found))
                for a in ARMS:
                    features[i,a]=readout(data,i,a)
        for a,m,c in totals:
            case=CASES.index(c)
            items=[[],[]]
            for r,z in np.ndindex(2,4):
                ids=[int(order[d,case,k,r]) for k in (z,z+4)]
                key=ids[0],a,m
                items[r].append(prediction(truth,features,ids,a,m,pred[key],rec[key],refs))
            group=d,a,m,c
            sums,metrics=audit(items,info[INDEX[case]]['samples'],[tests[group+(r,)] for r in (0,1)],scenes[group])
            totals[a,m,c].update(sums)
            if sums['usable']:
                distributions[a,m,c].append(metrics)
    report=json.loads((ROOT/'s69-results.json').read_text())
    for key,acc in totals.items():
        a,m,c=key
        result=report['totals'][a][m][c].copy()
        med=result.pop('median')
        assert result==dict(acc)
        if distributions[key]:
            np.testing.assert_allclose([med[k] for k in COLUMNS],np.median(distributions[key],axis=0),atol=1.e-8,rtol=0)
        else:
            assert all(v is None for v in med.values())
    control=(totals['B','Axis','Ref']['ok']>19 and totals['U','Axis','X']['ok']>19 and
             max(totals[a,'Axis','X']['ok'] for a in ('B','T'))<2 and totals['U','Space','X']['stable_recovery']>19)
    def count(a,k):
        return min(totals[a,'Space',c][k] for c in ('X','Flat'))
    movement=control and count('H','move')>19
    grid=movement and count('H','predict')>19
    assert report['gates']==dict(controls=control,movement=movement,grid=grid,shared=grid and count('D','predict')>19)
    assert peak<1.e-7 and fine<1.e-6 and pairs==6720
    measures=np.stack(clean)
    print('Clean Ref minimum, target maximum, subband error',measures[:,0].min(),*measures[:,1:].max(axis=0))
    print('PASS 1920 native hashes, 6720 overlaps, 20160 decisions, 5040 receiver and 2520 draw tests,',
          'wave',high,'centroid',peak,'subband Gram',fine,'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()
