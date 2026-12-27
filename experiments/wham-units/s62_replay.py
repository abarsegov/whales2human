"""S62. Replay the source, order contrasts and all original and restricted scores."""
from pathlib import Path
from collections import Counter
from fractions import Fraction
import sys,csv,json,time,hashlib
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s62_source import render,parameters,crop,CASES,VIEWS,ARMS,sha
from s62_predict import load,SEAL,LOCK,PRED
from s61_predict import part,vectors
from s62_score import TRUTH,LEDGER
from s62_order_check import order,matched,veto
from s62_pair_check import verify
from s61_recount import decision
from s61_audit import native,audit_axis
from s58_verify import grid


def table(name):
    with (ROOT/('s62-'+name+'.csv')).open(newline='') as f:
        return list(csv.DictReader(f))


def check_track(q,p,r):
    i=p['row']
    assert (r['case'],r['view'],r['arm'],int(r['draw']),int(r['row']))==(
        q['case'],q['view'],p['arm'],q['draw'],i)
    call,labels=decision(p['axis'])
    assert (call,labels)==(p['call'],p['labels'])
    ratio=order(p['axis'])
    forbid=veto(*ratio)
    kept=call and not forbid
    assert (p['num'],p['den'],p['veto'],p['kept'])==(*ratio,forbid,kept)
    times=p['times']
    samples=q['samples']
    complete=(len(times)==len(samples) and all(abs(x*88200-y)<=560*88200 for x,y in zip(samples,times)))
    correct=-1
    if q['labels']:
        if complete and len(labels)==30:
            n=sum(x==y for x,y in zip(q['labels'],labels))
            correct=max(n,30-n)
        good=correct>=26
        old,new=call and good,kept and good
    elif q['case']=='Move':
        old=new=-1
    else:
        old,new=not call,not kept
    for k,x in dict(num=ratio[0],den=ratio[1],raw=call,kept=kept,peaks=len(times),complete=complete,
                    correct=correct,ok=old,final=new).items():
        assert int(r[k])==x,(k,i,p['arm'])


def check_pair(row,axes,full):
    ratios=[order(a) for a in axes]
    valid=full and all(den>0 for _,den in ratios)
    assert int(row['complete'])==full and int(row['valid'])==valid
    for k,(num,den) in zip(('sat','move','bits','twin'),ratios):
        assert float(row[k])==(num/den if den else -1.)
    assert int(row['passed'])==int(full and matched(*ratios))


def audit():
    start=time.process_time()
    stamp=json.loads(SEAL.read_text())
    assert stamp['prior']==25522 and sha(TRUTH)==stamp['truth']
    assert len({v['input'] for v in stamp['inputs']})==len({v['codec'] for v in stamp['inputs']})==864
    assert json.loads(LOCK.read_text())==dict(seal=sha(SEAL),predictions=sha(PRED))
    ledger=json.loads(LEDGER.read_text())
    assert sha(LOCK)==ledger['lock'] and all(sha(ROOT/k)==v for k,v in ledger['files'].items())
    data=load()
    truth=json.loads(TRUTH.read_text())
    pred={(p['row'],p['arm']):p for p in json.loads(PRED.read_text())}
    records={(int(x['row']),x['arm']):x for x in table('records')}
    comparisons={(int(x['draw']),x['arm'],x['view'],x['mode']):x for x in table('orders')}
    scenes={(int(x['draw']),x['arm']):x for x in table('scenes')}
    assert len(records)==len(pred)==3456 and len(comparisons)==792 and len(scenes)==96
    expected=np.random.default_rng([26122762,24,62]).permutation(864).reshape(24,9,4)
    high=peak=0.
    exact=0
    totals={a:Counter() for a in ARMS}
    for d in range(24):
        wave,info,_=render(d)
        _,z,_,_,_,perm=parameters(d)
        high=max(high,verify(d,wave,info,perm.tolist()))
        source=comparisons[d,'Z','-','exact']
        check_pair(source,[z[j].tolist() for j in (3,4,1,2)],True)
        exact+=int(source['passed'])
        by={}
        for c,v in np.ndindex(9,4):
            i=int(expected[d,c,v])
            t=truth[i]
            assert t==dict(row=i,draw=d,case=CASES[c],view=VIEWS[v],**info[c])
            ticks=grid(VIEWS[v])
            assert np.array_equal(ticks,data['ticks'][i])
            x=crop(wave,c,v)
            assert hashlib.sha256(x.tobytes()).hexdigest()==stamp['inputs'][i]['input']
            times,b=native(x,ticks,(16000,9000)[v//2])
            assert list(times)==part(data,'native',i).tolist()
            peak=max(peak,float(np.max(abs(b-part(data,'B',i)),initial=0)))
            for a,(times,g) in vectors(data,i).items():
                p=pred[i,a]
                assert times.tolist()==p['times'] and audit_axis(g,p['axis'])
                check_track(t,p,records[i,a])
                by[a,CASES[c],VIEWS[v]]=i
        assert len(by)==144
        for a in ARMS:
            for v in VIEWS:
                ids=[by[a,k,v] for k in ('Sat','Move','Bits','Twin')]
                axes=[pred[i,a]['axis'] for i in ids]
                comp=[int(records[i,a]['complete']) for i in ids]
                check_pair(comparisons[d,a,v,'live'],axes,all(comp))
                stored=[]
                for j in (0,2):
                    original=axes[j]
                    stored.extend([original,[original[i] for i in perm] if comp[j] else []])
                check_pair(comparisons[d,a,v,'stored'],stored,bool(comp[0] and comp[2]))
            s=scenes[d,a]
            counts={}
            for mode in ('live','stored'):
                for key in ('complete','valid','passed'):
                    counts[mode+'_'+key]=min(int(comparisons[d,a,v,mode][key]) for v in VIEWS)
            for prefix,col in [('base','ok'),('new','final')]:
                errors=set()
                for c in ('X','Bits','Twin','Rank','Arc','Sat','Flat','Noise'):
                    good=all(int(records[by[a,c,v],a][col]) for v in VIEWS)
                    if not good:
                        errors.add(c)
                    counts[prefix+'_'+c.lower()]=int(good)
                counts[prefix+'_strict']=int(not errors)
                counts[prefix+'_recovery']=int(not errors.intersection(('X','Bits','Twin')))
            counts['quiet']=int(all(len(pred[by[a,'Noise',v],a]['times'])==0 for v in VIEWS))
            counts['lost']=int(counts['new_recovery']<counts['base_recovery'])
            counts['gains']=int(counts['new_strict']>counts['base_strict'])
            counts['losses']=int(counts['new_strict']<counts['base_strict'])
            assert set(counts)==set(s)-{'draw','arm'} and all(int(s[k])==n for k,n in counts.items())
            totals[a].update(counts)
    report=json.loads((ROOT/'s62-results.json').read_text())
    assert report['exact']==exact and report['totals']=={k:dict(v) for k,v in totals.items()}
    t=totals['H']
    passed=t['live_passed']>=20 and totals['T']['live_passed']<=1
    assert report['order']==passed
    assert report['passed']==(passed and min(exact,t['new_recovery'],t['new_strict'],t['quiet'])>=20 and not t['lost'])
    assert peak<1e-7
    print('PASS 864 native hashes, 3456 decisions, 792 order checks, 96 scene rows, magnitude',high,
          'centroid',peak,'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        audit()
