"""Check S67 inputs and recount locked decisions from the stored features."""
import sys,csv,json,time,hashlib
from pathlib import Path
from collections import Counter
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s67_source import render,parameters,crop,sha,CASES,SHIFTS,INDEX,ARMS,MODES
from s67_predict import load,SEAL,LOCK,PRED
from s67_clean_check import verify
from s66_clocks import derive_clock,verify_clock,verify_crops
from s61_recount import decision
from s61_audit import native
from s67_bands import clean_check
from scipy.signal import fftconvolve
from s65_cross import reference,verify_axis,combined_factors
from s56_detector import retained_peaks
from s58_verify import matches_fine
TRUTH=ROOT/'s67-truth.json'
LEDGER=ROOT/'s67-ledger.json'


def table(name,n):
    with (ROOT/('s67-'+name+'.csv')).open(newline='') as f:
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


def prediction(truth,measurements,ids,a,m,p,record):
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
    g=None
    if ready:
        assert verify_axis(grams,p['axis'])
        if len(t)>=10 and reference(grams) is not None:
            g=combined_factors(grams)
    else:
        assert len(p['axis'])==len(t) and not any(p['axis'])
    call,labels=decision(p['axis'])
    assert (p['ready'],p['valid'],p['call'],p['labels'])==(ready,g is not None,call,labels)
    if not ready or g is None:
        assert not call
    correct=-1
    target=q['labels']
    if q['case']=='Sat':
        target=parameters(q['draw'])[1][2].tolist()
    if target and full and len(labels)==30:
        n=sum(x==y for x,y in zip(target,labels))
        correct=max(n,30-n)
    good=(call and correct>=26) if q['labels'] else (ready and not call)
    expected=dict(complete=full,ready=ready,valid=g is not None,call=call,correct=correct,ok=good,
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
            missing=any(failures)
            abstain=not missing and min(p['call'] for p in records)==0
            out[key+'_detection']=int(missing)
            out[key+'_split']=int(abstain)
            out[key+'_labels']=1-out[key]-int(missing)-int(abstain)
        else:
            out[key+'_false']=max(p['call'] for p in records)
    out['joint']=min(out['x'],out['bits'],out['scatter'])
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
    rng=np.random.Generator(np.random.PCG64([26122767,d,30]))
    x=np.random.Generator(np.random.PCG64([26122767,d,1])).permutation([-1]*15+[1]*15)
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
    reach=np.count_nonzero(vals[1:]>=vals[0])
    hit=int(good and reach<10 and vals[0]>=.1)
    assert abs(vals[0]-float(test['minimum']))<1.e-8
    assert (int(test['reach']),int(test['valid']),int(test['aligned']))==(reach,good,hit)
    return int(good),hit


def main():
    start=time.process_time()
    seal=json.loads(SEAL.read_text())
    assert seal['prior']==31762 and sha(TRUTH)==seal['truth']
    assert len({v['input'] for v in seal['inputs']})==len({v['codec'] for v in seal['inputs']})==1536
    assert json.loads(LOCK.read_text())==dict(seal=sha(SEAL),predictions=sha(PRED))
    ledger=json.loads(LEDGER.read_text())
    assert sha(LOCK)==ledger['lock'] and all(sha(ROOT/k)==v for k,v in ledger['files'].items())
    data=load()
    truth=json.loads(TRUTH.read_text())
    pred={(p['base'],p['arm'],p['mode']):p for p in json.loads(PRED.read_text())}
    rec={(int(t['base']),t['arm'],t['mode']):t for t in table('records',10752)}
    panels=np.load(ROOT/'s67-panels.npy',allow_pickle=False)
    assert panels.shape==(672,200)
    tests={(int(t['draw']),t['arm'],t['mode'],t['case']):(t,panels[j])
           for j,t in enumerate(table('tests',672))}
    scenes={(int(t['draw']),t['arm'],t['mode']):t for t in table('scenes',336)}
    assert len(rec)==len(pred)==10752 and len(tests)==672 and len(scenes)==336 and len(truth)==1536
    order=np.random.default_rng([26122767,24,67]).permutation(1536).reshape(24,8,4,2)
    groups=np.array([order[d,c,z::2,r] for d,c,z,r in np.ndindex(24,8,2,2)])
    shuffle=np.random.default_rng([26122767,24,68]).permutation(768)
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
                subset=[z] if m=='One' else [z,z+2]
                ids=[int(order[d,c,k,r]) for k in subset]
                key=ids[0],a,m
                items[CASES[c],r,z]=prediction(truth,features,ids,a,m,pred[key],rec[key])
            out=scene(items,scenes[d,a,m])
            for case in ('Ref','X'):
                ok,hit=alignment(d,items,case,*tests[d,a,m,case])
                out[case.lower()+'_valid']=ok
                out[case.lower()+'_align']=hit
            totals[a,m].update(out)
    report=json.loads((ROOT/'s67-results.json').read_text())
    for (a,m),acc in totals.items():
        assert report['totals'][a][m]==dict(acc)
    b,u,t,h=[totals[a,'Half'] for a in 'BUTH']
    control=b['ref']>19 and u['ref']>19 and u['x']>19 and b['x']<2 and t['x']<2
    binary=control and h['ref_only']<3 and h['x']>19 and h['ref']>19
    joint=binary and h['joint']>19 and h['strict']>19 and h['quiet']>19
    sign=control and all(p['x_align']>19 for p in (h,u)) and h['ref_align']>19 and b['x_align']<2 and t['x_align']<2
    assert report['gates']==dict(manipulation=control,binary=binary,structure=joint,alignment=sign)
    assert peak<1.e-7 and fine<1.e-6 and pairs==2304
    measures=np.stack(clean)
    print('Clean Ref minimum, target maximum, subband error',measures[:,0].min(),*measures[:,1:].max(axis=0))
    print('PASS 1536 native hashes, 2304 overlaps, 10752 decisions, 336 scenes and 134400 alignment scores,',
          'wave',high,'centroid',peak,'subband Gram',fine,'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()
