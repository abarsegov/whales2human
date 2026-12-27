"""Check S65 inputs and recount locked decisions from the stored features."""
import sys,csv,json,time,hashlib
from pathlib import Path
from collections import Counter
from statistics import median
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s65_source import render,parameters,crop,sha,CASES,SHIFTS,INDEX,ARMS,PRIMARY,MODES
from s65_predict import load,SEAL,LOCK,PRED
from s65_pair_check import verify
from s65_clocks import derive_clock,verify_clock,verify_crops
from s61_recount import decision
from s61_audit import native
from s65_cross import reference,verify_axis,combined_factors
from s56_detector import retained_peaks
from s58_verify import matches_fine
TRUTH=ROOT/'s65-truth.json'
LEDGER=ROOT/'s65-ledger.json'


def table(name,n):
    with (ROOT/('s65-'+name+'.csv')).open(newline='') as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==n
    return rows


def part(data,name,row):
    ptr=data[name+'_ptr']
    return data[name][ptr[row]:ptr[row+1]]


def readout(data,row,name):
    if name in ('B','J','K'):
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
    if q['labels']:
        if full and len(labels)==30:
            n=sum(x==y for x,y in zip(q['labels'],labels))
            correct=max(n,30-n)
        good=call and correct>=26
    else:
        good=ready and not call
    expected=dict(complete=full,ready=ready,valid=g is not None,call=call,correct=correct,ok=good,
                  peaks=sum(len(v) for v in times))
    assert all(int(record[k])==v for k,v in expected.items())
    return expected,g


def scene(items,s):
    outcome={}
    for c in CASES:
        outcome[c.lower()]=int(all(items[c,r,z][0]['ok'] for r,z in np.ndindex(2,2)))
    outcome['strict']=min(outcome.values())
    outcome['recovery']=min(outcome['x'],outcome['bits'])
    outcome['quiet']=int(not any(items['Noise',r,z][0]['peaks'] for r,z in np.ndindex(2,2)))
    outcome['incompatible']=sum(not p['ready'] for p,g in items.values())
    outcome['stable_sat']=int(any(sum(items['Sat',r,z][0]['call'] for z in range(2))==2 for r in range(2)))
    changes=0
    drift=[]
    for c in PRIMARY:
        for r in range(2):
            (p,g),(q,h)=[items[c,r,z] for z in (0,1)]
            same=p['ready'] and q['ready'] and p['call']==q['call']
            changes+=int(not same)
            if p['complete'] and q['complete'] and g is not None and h is not None:
                drift.append(1.-float(np.vdot(g,h)))
    outcome['changes']=changes
    assert set(s)=={'draw','arm','mode','drift',*outcome}
    assert all(int(s[k])==v for k,v in outcome.items())
    outcome['drift']=max(0.,sum(drift)/6) if len(drift)==6 else -1.
    assert abs(float(s['drift'])-outcome['drift'])<1e-8
    return outcome


def comparison(rows,t):
    one,near,half=[rows[m] for m in MODES]
    drift=[row['drift'] for row in rows.values()]
    good=min(drift)>=0
    limit=min(one['drift'],near['drift'])
    out=dict(valid=int(good),stable=int(good and max(drift)<=.02),
             geom=int(good and half['drift']<=min(.75*limit,limit-.02)),
             fewer=int(half['changes']<one['changes'] and half['changes']<near['changes']))
    for mode in ('One','Near'):
        for k in ('recovery','strict'):
            out[k+'_loss_'+mode]=int(rows[mode][k]>half[k])
            out[k+'_gain_'+mode]=int(rows[mode][k]<half[k])
    assert set(t)=={'arm','draw',*out}
    assert all(int(t[k])==v for k,v in out.items())
    return out


def main():
    start=time.process_time()
    seal=json.loads(SEAL.read_text())
    assert seal['prior']==28306 and sha(TRUTH)==seal['truth']
    assert len({v['input'] for v in seal['inputs']})==len({v['codec'] for v in seal['inputs']})==1728
    assert json.loads(LOCK.read_text())==dict(seal=sha(SEAL),predictions=sha(PRED))
    ledger=json.loads(LEDGER.read_text())
    assert sha(LOCK)==ledger['lock'] and all(sha(ROOT/k)==v for k,v in ledger['files'].items())
    data=load()
    truth=json.loads(TRUTH.read_text())
    pred={(p['base'],p['arm'],p['mode']):p for p in json.loads(PRED.read_text())}
    rec={(int(t['base']),t['arm'],t['mode']):t for t in table('records',10368)}
    tests={(int(t['draw']),t['arm']):t for t in table('tests',144)}
    scenes={(int(t['draw']),t['arm'],t['mode']):t for t in table('scenes',432)}
    assert len(rec)==len(pred)==10368 and len(tests)==144 and len(scenes)==432 and len(truth)==1728
    order=np.random.default_rng([26122765,24,65]).permutation(1728).reshape(24,6,6,2)
    triples=np.array([order[d,c,z::2,r] for d,c,z,r in np.ndindex(24,6,2,2)])
    shuffle=np.random.default_rng([26122765,24,66]).permutation(576)
    assert np.array_equal(triples[shuffle],data['triples'])
    checks={a:Counter() for a in ARMS}
    totals={(a,m):Counter() for a in ARMS for m in MODES}
    drifts={k:[] for k in totals}
    high=peak=0.
    pairs=0
    for d in range(24):
        wave,info,_=render(d)
        perm=parameters(d)[-1]
        high=max(high,verify(d,wave,info,perm.tolist()))
        features={}
        for c,r in np.ndindex(6,2):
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
                raw=data['tracks'][i]
                p=retained_peaks(raw,ticks)
                found=part(data,'times',i)
                assert len(p)==len(found)
                assert all(matches_fine(raw,ticks,j,int(u))[0] for j,u in zip(p,found))
                for a in ARMS:
                    features[i,a]=readout(data,i,a)
        for a in ARMS:
            outcomes={}
            for m in MODES:
                items={}
                for c,r,z in np.ndindex(6,2,2):
                    subset={'One':[z],'Near':[z,z+2],'Half':[z,z+4]}[m]
                    ids=[int(order[d,c,k,r]) for k in subset]
                    key=ids[0],a,m
                    items[CASES[c],r,z]=prediction(truth,features,ids,a,m,pred[key],rec[key])
                row=scene(items,scenes[d,a,m])
                totals[a,m].update({k:v for k,v in row.items() if k!='drift'})
                if row['drift']>=0:
                    drifts[a,m].append(row['drift'])
                outcomes[m]=row
            checks[a].update(comparison(outcomes,tests[d,a]))
    report=json.loads((ROOT/'s65-results.json').read_text())
    for (a,m),data in totals.items():
        actual=report['totals'][a][m].copy()
        dv=drifts[a,m]
        val=actual.pop('median')
        assert actual.pop('complete_drift')==len(dv)
        assert (not dv and val is None) or abs(val-median(dv))<1.e-8
        assert actual==dict(data)
    assert report['comparisons']=={a:dict(x) for a,x in checks.items()}
    h,b=checks['H'],checks['B']
    x=totals['H','Half']
    gates=dict(geometry=min(h['geom'],b['stable'])>=20 and b['geom']<2,
               decisions=h['fewer']>=20,structure=all(x[k]>=20 for k in ('recovery','strict','quiet'))
               and not any(h[k+'_loss_'+m] for k in ('recovery','strict') for m in ('One','Near'))
               and min(h['strict_gain_One'],h['strict_gain_Near'])>0)
    assert gates==report['gates'] and report['passed']==all(gates.values())
    assert peak<1e-7 and pairs==4320
    print('PASS 1728 native hashes, 4320 overlaps, 10368 outputs, 432 summaries and 144 comparisons,',
          'magnitude',high,'centroid',peak,'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()
