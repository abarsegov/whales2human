"""Check S68 inputs and recount locked decisions from the stored features."""
import sys,csv,json,time,hashlib
from pathlib import Path
from collections import Counter
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s68_source import render,parameters,crop,sha,CASES,SHIFTS,INDEX,ARMS,MODES
from s68_predict import load,SEAL,LOCK,PRED,combine,project
from s68_search_check import search_check
from s68_clean_check import verify
from s66_clocks import derive_clock,verify_clock,verify_crops
from s61_recount import decision
from s61_audit import native
from s68_bands import clean_check
from scipy.signal import fftconvolve
from s65_cross import reference,verify_axis,combined_factors
from s56_detector import retained_peaks
from s58_verify import matches_fine
TRUTH=ROOT/'s68-truth.json'
LEDGER=ROOT/'s68-ledger.json'


def table(name,n):
    with (ROOT/('s68-'+name+'.csv')).open(newline='') as f:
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
    if q['case']=='Sat':
        target=parameters(q['draw'])[1][2].tolist()
    if target and full and len(labels)==30:
        n=sum(x==y for x,y in zip(target,labels))
        correct=max(n,30-n)
    good=(call and correct>=26) if q['labels'] else (ready and not call)
    expected=dict(complete=full,ready=ready,valid=gram is not None,call=call,candidate=int(correct>=26),correct=correct,ok=good,
                  peaks=sum(len(v) for v in times))
    assert all(int(record[k])==v for k,v in expected.items())
    return expected,g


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


def scene(items,row):
    out={}
    for c in CASES:
        records=[p for (name,r,z),(p,g) in items.items() if name==c]
        assert len(records)==4
        key=c.lower()
        out[key]=int(all(p['ok'] for p in records))
        failures=[not p['complete'] for p in records]
        if c in ('Ref','X','Bits','Scatter'):
            out[key+'_candidate']=min(p['candidate'] for p in records)
            missing=any(failures)
            abstain=not missing and min(p['call'] for p in records)==0
            out[key+'_detection']=int(missing)
            out[key+'_split']=int(abstain)
            out[key+'_labels']=1-out[key]-int(missing)-int(abstain)
        else:
            out[key+'_false']=max(p['call'] for p in records)
    out['joint']=min(out['x'],out['bits'],out['scatter'])
    out['joint_candidate']=min(out[k+'_candidate'] for k in ('x','bits','scatter'))
    out['strict']=min(out['joint'],out['rank'],out['sat'],out['flat'],out['noise'])
    out['quiet']=int(sum(p['peaks'] for (k,_,_),(p,g) in items.items() if k=='Noise')==0)
    out['ref_only']=int(out['ref']>out['x'])
    out['x_only']=int(out['ref']<out['x'])
    out['incompatible']=sum(1-p['ready'] for p,g in items.values())
    sat=[p['correct'] for (k,_,_),(p,g) in items.items() if k=='Sat' and p['call']]
    out.update(sat_calls=len(sat),sat_complete=sum(x!=-1 for x in sat),sat_exact=sat.count(30),
               sat_close=sum(x>25 for x in sat))
    assert set(row)=={'draw','arm','mode',*out}
    assert all(int(row[k])==v for k,v in out.items())
    return out


def alignment(d,items,c,test,actual):
    rng=np.random.Generator(np.random.PCG64([26122768,d,30]))
    x=np.random.Generator(np.random.PCG64([26122768,d,1])).permutation([-1]*15+[1]*15)
    q=np.array([x]+[rng.permutation(x) for j in range(199)])
    vals=np.full(200,np.inf)
    for r,b in np.ndindex(2,2):
        p,g=items[c,r,b]
        if not p['complete'] or g is None:
            vals.fill(-2.)
            break
        v=np.einsum('ik,kl,il->i',q,g,q,optimize=True)/30
        vals=np.minimum(vals,v)
    np.testing.assert_allclose(vals,actual,rtol=1e-7,atol=1e-8)
    good=vals[0]>-2
    reach=np.count_nonzero(np.round(vals[1:],10)>=np.round(vals[0],10))
    hit=int(good and reach<10 and vals[0]>=.50)
    assert abs(vals[0]-float(test['minimum']))<1.e-8
    assert (int(test['reach']),int(test['valid']),int(test['aligned']))==(reach,good,hit)
    return int(good),hit


def main():
    start=time.process_time()
    seal=json.loads(SEAL.read_text())
    assert seal['prior']==33298 and sha(TRUTH)==seal['truth']
    assert len({v['input'] for v in seal['inputs']})==len({v['codec'] for v in seal['inputs']})==1536
    assert json.loads(LOCK.read_text())==dict(seal=sha(SEAL),predictions=sha(PRED))
    ledger=json.loads(LEDGER.read_text())
    assert sha(LOCK)==ledger['lock'] and all(sha(ROOT/k)==v for k,v in ledger['files'].items())
    data=load()
    truth=json.loads(TRUTH.read_text())
    locked=json.loads(PRED.read_text())
    refs=calibration(locked['references'])
    pred={(p['base'],p['arm'],p['mode']):p for p in locked['rows']}
    rec={(int(t['base']),t['arm'],t['mode']):t for t in table('records',16128)}
    panels=np.load(ROOT/'s68-panels.npy',allow_pickle=False)
    assert panels.shape==(672,200)
    tests={(int(t['draw']),t['arm'],t['mode'],t['case']):(t,panels[j])
           for j,t in enumerate(table('tests',672))}
    scenes={(int(t['draw']),t['arm'],t['mode']):t for t in table('scenes',504)}
    assert len(rec)==len(pred)==16128 and len(tests)==672 and len(scenes)==504 and len(truth)==1536
    order=np.random.default_rng([26122768,24,68]).permutation(1536).reshape(24,8,4,2)
    groups=np.array([order[d,c,z::2,r] for d,c,z,r in np.ndindex(24,8,2,2)])
    shuffle=np.random.default_rng([26122768,24,69]).permutation(768)
    assert np.array_equal(groups[shuffle],data['pairs'])
    totals={(a,m):Counter() for a in ARMS for m in MODES}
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
        for c,r in np.ndindex(8,2):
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
        for a,m in totals:
            items={}
            for c,r,z in np.ndindex(8,2,2):
                subset=[z,z+2]
                ids=[int(order[d,c,k,r]) for k in subset]
                key=ids[0],a,m
                items[CASES[c],r,z]=prediction(truth,features,ids,a,m,pred[key],rec[key],refs)
            out=scene(items,scenes[d,a,m])
            for case in (() if m=='Axis' else ('Ref','X')):
                ok,hit=alignment(d,items,case,*tests[d,a,m,case])
                out[case.lower()+'_valid']=ok
                out[case.lower()+'_align']=hit
            totals[a,m].update(out)
    report=json.loads((ROOT/'s68-results.json').read_text())
    for (a,m),acc in totals.items():
        assert report['totals'][a][m]==dict(acc)
    paired={}
    for a in ARMS:
        paired[a]={}
        for m in ('Line','Axis'):
            paired[a][m]={}
            for key,col in (('candidate','x_candidate'),('issued','x')):
                before={d for d in range(24) if int(scenes[d,a,m][col])}
                after={d for d in range(24) if int(scenes[d,a,'Space'][col])}
                paired[a][m][key]=dict(gain=len(after-before),loss=len(before-after))
    assert paired==report['pairs']
    b,u,t=[totals[a,'Axis'] for a in 'BUT']
    control=b['ref']>19 and u['ref']>19 and u['x']>19 and b['x']<2 and t['x']<2
    b,u,t,h=[totals[a,'Space'] for a in 'BUTH']
    def wins(label,col):
        pair=paired['H']['Line'][label]
        return (pair['gain']>5 and pair['loss']<2 and h['ref'+col]>19 and h['x'+col]>19 and
                u['x'+col]>19 and b['x'+col]<2 and t['x'+col]<2)
    proposal=control and wins('candidate','_candidate')
    issued=proposal and wins('issued','')
    structure=issued and all(h[k]>19 for k in ('joint','strict','sat','quiet'))
    sign=control and all(p['x_align']>19 for p in (h,u)) and h['ref_align']>19 and b['x_align']<2 and t['x_align']<2
    assert report['gates']==dict(manipulation=control,candidate=proposal,issued=issued,structure=structure,coverage=sign)
    print('Search reference distributions',sorted(refs))
    assert peak<1.e-7 and fine<1.e-6 and pairs==2304
    measures=np.stack(clean)
    print('Clean Ref minimum, target maximum, subband error',measures[:,0].min(),*measures[:,1:].max(axis=0))
    print('PASS 1536 native hashes, 2304 overlaps, 16128 decisions, 504 scenes and 134400 alignment scores,',
          'wave',high,'centroid',peak,'subband Gram',fine,'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()
