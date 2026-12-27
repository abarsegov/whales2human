"""Recount S63 from the sealed traces. Never run the model or update decisions."""
from pathlib import Path
from collections import Counter
import sys,csv,json,time,hashlib
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s63_source import render,parameters,crop,CASES,VIEWS,ARMS,sha
from s63_predict import load,SEAL,LOCK,PRED
from s61_predict import part,vectors
from s63_score import TRUTH,LEDGER
from s63_pair_check import verify
from s63_check import candidate,margins,paired
from s61_recount import decision
from s61_audit import native,audit_axis
from s58_verify import grid

GEOM=('full','first','residual')
PAIRS=('Rank','Sat')


def read(name,n):
    with (ROOT/('s63-'+name+'.csv')).open(newline='') as f:
        items=list(csv.DictReader(f))
        assert len(items)==n
        return items


def record(t,p,r):
    assert (r['case'],r['view'],r['arm'],int(r['draw']),int(r['row']))==(
        t['case'],t['view'],p['arm'],t['draw'],t['row'])
    call,labels=decision(p['axis'])
    assert (call,labels)==(p['call'],p['labels'])
    samples=t['samples']
    times=p['times']
    complete=len(samples)==len(times) and all(abs(i*88200-j)<=49392000 for i,j in zip(samples,times))
    n=-1
    if t['labels']:
        if complete and len(labels)==30:
            n=sum(x==y for x,y in zip(t['labels'],labels))
            n=max(n,30-n)
        a,b=call and n>=26,p['kept'] and n>=26
    else:
        a,b=not call,not p['kept']
    for key,val in dict(complete=complete,peaks=len(times),correct=n,raw=call,kept=p['kept'],ok=a,
                        final=b,ready=p['ready'],veto=p['veto']).items():
        assert int(r[key])==val,(key,r)
    return complete


def scene(row,items):
    count={}
    for col,tag in [('ok','base'),('final','new')]:
        for key,group in items.items():
            count[tag+'_'+key.lower()]=min(int(t[col]) for t in group)
        count[tag+'_strict']=min(count[tag+'_'+c.lower()] for c in CASES)
        count[tag+'_recovery']=min(count[tag+'_x'],count[tag+'_bits'])
    count['loss']=count['base_recovery']-count['new_recovery']
    diff=count['new_strict']-count['base_strict']
    count['gain']=int(diff==1)
    count['drop']=int(diff==-1)
    count['quiet']=int(sum(int(r['peaks']) for r in items['Noise'])==0)
    for k in CASES:
        for flag in ('veto','ready'):
            vals={int(r[flag]) for r in items[k]}
            assert len(vals)==1
            count[flag+'_'+k.lower()]=vals.pop()
    assert set(row)=={'draw','arm',*count}
    assert all(count[k]==int(row[k]) for k in count)
    return count


def diagnostic(draw,s,arm,stored,values,detail,test):
    x,y=values
    m,z=candidate(draw,s,x,y)
    group=[]
    complete=True
    for side,t in enumerate(values):
        for view in (('-',) if arm=='Z' else VIEWS):
            check=detail[draw,PAIRS[s],arm,side,view]
            if arm=='Z':
                good,g,axis=True,np.outer(t,t),t-t.mean()
            else:
                good,g,axis=stored[CASES[2+2*s+side],view,arm]
            assert int(check['complete'])==good
            complete=complete and good
            if good:
                cols=margins(g,axis,side,x,y,m,z)
            else:
                cols=np.full((200,3),-2.)
            assert all(abs(float(check[k])-cols[0,i])<1e-8 for i,k in enumerate(GEOM))
            group.append(cols)
    all_min=np.min(group,axis=0)
    assert complete==int(test['complete'])
    for i,k in enumerate(GEOM):
        assert abs(float(test['min_'+k])-all_min[0,i])<1.e-8
        assert int(test[k])==(all_min[0,i]>=.1)
    return (all_min>=.1).astype(int),int(complete)


def main():
    start=time.process_time()
    stamp=json.loads(SEAL.read_text())
    assert stamp['prior']==26386 and sha(TRUTH)==stamp['truth']
    assert len({v['input'] for v in stamp['inputs']})==len({v['codec'] for v in stamp['inputs']})==768
    assert json.loads(LOCK.read_text())==dict(seal=sha(SEAL),predictions=sha(PRED))
    ledger=json.loads(LEDGER.read_text())
    assert sha(LOCK)==ledger['lock'] and all(sha(ROOT/k)==v for k,v in ledger['files'].items())
    data=load()
    truth=json.loads(TRUTH.read_text())
    pred={(p['row'],p['arm']):p for p in json.loads(PRED.read_text())}
    records={(int(r['row']),r['arm']):r for r in read('records',3072)}
    scenes={(int(r['draw']),r['arm']):r for r in read('scenes',96)}
    detail={(int(r['draw']),r['pair'],r['arm'],int(r['side']),r['view']):r for r in read('margins',1632)}
    tests={(int(r['draw']),r['pair'],r['arm']):r for r in read('tests',240)}
    null={(r['pair'],r['arm'],int(r['shuffle'])):r for r in read('panels',1990)}
    assert len(records)==len(pred)==3072 and len(scenes)==96 and len(truth)==768
    expected=np.random.default_rng([26122763,24,63]).permutation(768).reshape(24,8,4)
    shuffled=np.random.default_rng([26122763,24,64]).permutation(192)
    assert np.array_equal(expected.reshape(-1,4)[shuffled],data['groups'])
    totals={a:Counter() for a in ARMS}
    counts={(p,a):np.zeros((200,3),int) for p in PAIRS for a in (*ARMS,'Z')}
    detected=Counter()
    high=peak=0.
    for d in range(24):
        wave,info,_=render(d)
        _,z,_,_,_,perm=parameters(d)
        high=max(high,verify(d,wave,info,perm.tolist()))
        stored={}
        for c,v in np.ndindex(8,4):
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
                good=record(t,p,records[i,a])
                stored[CASES[c],VIEWS[v],a]=(good,g,p['axis'])
        for a in ARMS:
            items={}
            for k,c in enumerate(CASES):
                ids=expected[d,k].tolist()
                paired([pred[i,a] for i in ids],[stored[c,v,a][1] for v in VIEWS])
                items[c]=[records[i,a] for i in ids]
            totals[a].update(scene(scenes[d,a],items))
        for j,k in enumerate(PAIRS):
            for a in (*ARMS,'Z'):
                success,n=diagnostic(d,j,a,stored,z[2+2*j:4+2*j],detail,tests[d,k,a])
                counts[k,a]+=success
                detected[k,a]+=n
    report=json.loads((ROOT/'s63-results.json').read_text())
    assert report['totals']=={a:dict(c) for a,c in totals.items()}
    for (p,a),result in counts.items():
        values=report['diagnostics'][p][a]
        assert values['complete']==detected[p,a]
        for i,k in enumerate(GEOM):
            col=result[:,i]
            assert all(int(null[p,a,t][k])==col[t] for t in range(1,200))
            assert col[0]==values[k] and max(col[1:])==values[k+'_max']
            assert sum(b>=col[0] for b in col[1:])==values[k+'_reach']
    for pair,diag in report['diagnostics'].items():
        for i,k in enumerate(GEOM):
            h=counts[pair,'H'][:,i]
            good=(h[0]>=20 and counts[pair,'T'][0,i]<2 and counts[pair,'Z'][0,0]>=20 and
                  np.count_nonzero(h[1:]>=h[0])<10)
            assert diag['gate'][k]==good
    full=all(d['gate']['full'] for d in report['diagnostics'].values())
    extra=full and all(d['gate']['residual'] for d in report['diagnostics'].values())
    t=totals['H']
    blind=t['new_strict']>=20 and t['new_recovery']>=20 and t['quiet']>=20 and not t['loss']
    assert (report['full'],report['extra'],report['blind'])==(full,extra,blind)
    assert peak<1e-7
    print('PASS 768 native hashes, 3072 decisions, 1632 component comparisons, 1990 null rows,',
          'magnitude',high,'centroid',peak,'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()
