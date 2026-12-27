"""Check S66 inputs and recount locked decisions from the stored features."""
import sys,csv,json,time,hashlib
from pathlib import Path
from collections import Counter
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s66_source import render,parameters,crop,sha,CASES,SHIFTS,INDEX,ARMS,MODES
from s66_predict import load,SEAL,LOCK,PRED
from s66_pair_check import verify
from s66_clocks import derive_clock,verify_clock,verify_crops
from s61_recount import decision
from s61_audit import native
from s66_edge_check import check_edge
from s65_cross import reference,verify_axis,combined_factors
from s56_detector import retained_peaks
from s58_verify import matches_fine
TRUTH=ROOT/'s66-truth.json'
LEDGER=ROOT/'s66-ledger.json'


def table(name,n):
    with (ROOT/('s66-'+name+'.csv')).open(newline='') as f:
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
    ok,value=check_edge(g,labels) if call else (False,0.)
    assert abs(value-float(record['score']))<1e-7 and abs(value-p['score'])<1e-7
    veto=int(ok and value>=1/10)
    kept=call-veto
    assert (ok,veto,kept)==(p['edge_valid'],p['veto'],p['kept'])
    correct=-1
    if q['labels']:
        if full and len(labels)==30:
            n=sum(x==y for x,y in zip(q['labels'],labels))
            correct=max(n,30-n)
        good=call and correct>=26
        after=kept and correct>=26
    elif q['case']=='Move':
        good=after=-1
    else:
        good=ready and not call
        after=ready and not kept
    expected=dict(complete=full,ready=ready,valid=g is not None,call=call,correct=correct,ok=good,
                  peaks=sum(len(v) for v in times),edge_valid=ok,veto=veto,kept=kept,final=after)
    assert all(int(record[k])==v for k,v in expected.items())
    return expected,g


def scene(items,s):
    outcome={}
    for tag in ('raw','new'):
        passed={}
        key,chosen=('ok','call') if tag=='raw' else ('final','kept')
        for c in ['X','Bits','Scatter','Rank','Swap','Sat','Flat','Noise']:
            passed[c]=min(int(items[c,r,z][0][key]) for r,z in np.ndindex(2,2))
            outcome[tag+'_'+c.lower()]=passed[c]
        outcome[tag+'_strict']=min(passed.values())
        outcome[tag+'_recovery']=min(passed[k] for k in ('X','Bits','Scatter'))
        stable=max(sum(items['Sat',r,z][0][chosen] for z in range(2)) for r in (0,1))
        outcome[tag+'_stable_sat']=int(stable==2)
    outcome['quiet']=int(not any(items['Noise',r,z][0]['peaks'] for r,z in np.ndindex(2,2)))
    outcome['incompatible']=sum(not p['ready'] for p,g in items.values())
    for k in ('strict','recovery','bits','x','scatter'):
        outcome['lost_'+k]=int(outcome['raw_'+k] and not outcome['new_'+k])
    outcome['gain_strict']=int(outcome['new_strict'] and not outcome['raw_strict'])
    assert set(s)=={'draw','arm','mode',*outcome}
    assert all(int(s[k])==v for k,v in outcome.items())
    return outcome


def candidate(d,pair,x,y):
    engine=np.random.Generator(np.random.PCG64([26122766,d,30+pair]))
    groups=[np.flatnonzero(x<0),np.flatnonzero(x>0)]
    m=np.eye(30)
    for k in groups:
        m[np.ix_(k,k)]-=1/len(k)
    target=np.column_stack((m@x,m@y))
    target/=np.linalg.norm(target,axis=0)
    shuffled=np.tile(target,(200,1,1))
    for t in range(1,200):
        for k in groups:
            shuffled[t,k]=target[engine.permutation(k)]
    return m,shuffled


def audit_pair(d,p,a,mode,items,targets,tests,counts):
    u,v,projection,z=targets
    lowest=np.full(200,np.inf)
    k=(p,a,mode)
    valid=True
    for side,c in enumerate((p,'Swap' if p=='Rank' else 'Move')):
        if a=='Z':
            matrices=[np.multiply.outer([u,v][side],[u,v][side])]
        else:
            matrices=[g if rec['complete'] else None for (name,r,b),(rec,g) in items.items() if c==name]
            assert len(matrices)==4
        for g in matrices:
            if g is None:
                valid=False
                continue
            residual=projection@g@projection
            length=np.sqrt(np.sum(residual**2))
            delta=np.zeros(200)
            if length>1.e-10:
                energies=np.einsum('aik,ij,ajk->ak',z,residual,z,optimize=True)
                delta=(energies[:,side]-energies[:,1-side])/length
            lowest=np.minimum(lowest,delta)
    if not valid:
        lowest.fill(-2.)
    result=tests[(d,*k)]
    assert valid==int(result['complete']) and abs(lowest[0]-float(result['margin']))<1e-7
    assert int(result['success'])==(lowest[0]>=.10)
    counts[k]+=np.r_[valid,lowest>=.10].astype(int)


def main():
    start=time.process_time()
    seal=json.loads(SEAL.read_text())
    assert seal['prior']==30034 and sha(TRUTH)==seal['truth']
    assert len({v['input'] for v in seal['inputs']})==len({v['codec'] for v in seal['inputs']})==1728
    assert json.loads(LOCK.read_text())==dict(seal=sha(SEAL),predictions=sha(PRED))
    ledger=json.loads(LEDGER.read_text())
    assert sha(LOCK)==ledger['lock'] and all(sha(ROOT/k)==v for k,v in ledger['files'].items())
    data=load()
    truth=json.loads(TRUTH.read_text())
    pred={(p['base'],p['arm'],p['mode']):p for p in json.loads(PRED.read_text())}
    rec={(int(t['base']),t['arm'],t['mode']):t for t in table('records',10368)}
    tests={(int(t['draw']),t['pair'],t['arm'],t['mode']):t for t in table('tests',624)}
    scenes={(int(t['draw']),t['arm'],t['mode']):t for t in table('scenes',288)}
    panels={(t['pair'],t['arm'],t['mode'],int(t['shuffle'])):int(t['count']) for t in table('panels',5174)}
    assert len(rec)==len(pred)==10368 and len(tests)==624 and len(scenes)==288 and len(truth)==1728
    assert len(panels)==5174
    order=np.random.default_rng([26122766,24,66]).permutation(1728).reshape(24,9,4,2)
    groups=np.array([order[d,c,z::2,r] for d,c,z,r in np.ndindex(24,9,2,2)])
    shuffle=np.random.default_rng([26122766,24,67]).permutation(864)
    assert np.array_equal(groups[shuffle],data['pairs'])
    totals={(a,m):Counter() for a in ARMS for m in MODES}
    counts={(p,a,m):np.zeros(201,int) for p in ['Rank','Sat'] for a,m in [*totals,('Z','Exact')]}
    high=peak=0.
    pairs=0
    for d in range(24):
        wave,info,_=render(d)
        perm=parameters(d)[-1]
        high=max(high,verify(d,wave,info,perm.tolist()))
        features={}
        for c,r in np.ndindex(9,2):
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
        z0=parameters(d)[1]
        pairspec={}
        for k,c in enumerate(('Rank','Sat')):
            x,y=z0[2*k+2:2*k+4]
            pairspec[c]=(x,y,*candidate(d,k,x,y))
            audit_pair(d,c,'Z','Exact',None,pairspec[c],tests,counts)
        for a,m in totals:
            items={}
            for c,r,z in np.ndindex(9,2,2):
                subset=[z] if m=='One' else [z,z+2]
                ids=[int(order[d,c,k,r]) for k in subset]
                key=ids[0],a,m
                items[CASES[c],r,z]=prediction(truth,features,ids,a,m,pred[key],rec[key])
            totals[a,m].update(scene(items,scenes[d,a,m]))
            for c in pairspec:
                audit_pair(d,c,a,m,items,pairspec[c],tests,counts)
    report=json.loads((ROOT/'s66-results.json').read_text())
    for (a,m),acc in totals.items():
        assert report['totals'][a][m]==dict(acc)
    raw=totals['H','Half']
    decision=(min(raw['new_'+k] for k in ('strict','sat','recovery'))>=20 and raw['quiet']>=20 and
              raw['gain_strict']>0 and not sum(raw['lost_'+k] for k in ('strict','x','bits','scatter')))
    assert decision==report['blind']
    for (p,a,m),series in counts.items():
        valid,original,*values=series
        assert all(panels[p,a,m,i+1]==b for i,b in enumerate(values))
        assert report['diagnostics'][p][a+'_'+m]==dict(complete=valid,success=original,
            maximum=max(values),reach=sum(x>=original for x in values))
    passed=[]
    for p in ('Sat','Rank'):
        h=counts[p,'H','Half']
        passed.append(min(h[1],counts[p,'Z','Exact'][1])>=20 and counts[p,'T','Half'][1]<2 and
                      np.count_nonzero(h[2:]>=h[1])<10)
        assert report['diagnostics'][p]['gate']==passed[-1]
    assert report['joint']==all(passed)
    assert peak<1e-7 and pairs==2592
    print('PASS 1728 native hashes, 2592 overlaps, 10368 decisions, 288 scenes, 624 tests and 5174 null counts,',
          'magnitude',high,'centroid',peak,'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()
