"""S65. Score fixed outputs and the three registered contrasts."""
import sys,time,csv,json
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s65_source import ARMS,CASES,SHIFTS,PRIMARY,DEN,MODES,sha
from s65_predict import SEAL,LOCK,PRED,load,matrices,combine
TRUTH=ROOT/'s65-truth.json'
LEDGER=ROOT/'s65-ledger.json'


def grade(q,p,tracks):
    s=np.array(q['samples'],np.int64)*DEN
    complete=int(all(len(t)==len(s) and np.all(abs(t-s)<=560*DEN) for t,g in tracks))
    ready,g=combine(tracks)
    assert ready==p['ready'] and int(g is not None)==p['valid']
    correct=-1
    if q['case'] in CASES[:2]:
        if complete and len(p['labels'])==30:
            correct=int((30+abs(np.dot(q['labels'],p['labels'])))//2)
        ok=int(p['call'] and correct>=26)
    else:
        ok=int(ready and not p['call'])
    out=dict(draw=q['draw'],arm=p['arm'],mode=p['mode'],case=q['case'],receiver=q['receiver'],
             shift=q['shift'],base=q['row'],complete=complete,ready=ready,valid=p['valid'],
             peaks=sum(len(t) for t,k in tracks),correct=correct,call=p['call'],ok=ok)
    return out,g


def scene(d,a,m,rows,kernels):
    result=dict(draw=d,arm=a,mode=m)
    for c in CASES:
        result[c.lower()]=int(all(rows[c,r,s]['ok'] for r in (0,1) for s in (0,34)))
    result['recovery']=result['x']*result['bits']
    result['strict']=int(all(result[c.lower()] for c in CASES))
    result['quiet']=int(not any(rows['Noise',r,s]['peaks'] for r in (0,1) for s in (0,34)))
    result['incompatible']=sum(1-t['ready'] for t in rows.values())
    result['stable_sat']=int(any(all(rows['Sat',r,s]['call'] for s in (0,34)) for r in (0,1)))
    changes=0
    values=[]
    for c in PRIMARY:
        for r in (0,1):
            u,v=[rows[c,r,s] for s in (0,34)]
            changes+=int(not u['ready'] or not v['ready'] or u['call']!=v['call'])
            if all(q['complete'] and q['valid'] for q in (u,v)):
                x,y=[kernels[c,r,s] for s in (0,34)]
                delta=float(np.sum((x-y)**2)/2)
                assert abs(delta-(1-np.sum(x*y)))<1e-10
                values.append(delta)
    result['changes']=changes
    result['drift']=sum(values)/6 if len(values)==6 else -1.
    return result


def compare(group):
    o,n,h=[group[k] for k in MODES]
    row=dict(draw=h['draw'],arm=h['arm'])
    good=all(x['drift']>=0 for x in (o,n,h))
    row.update(valid=int(good),stable=int(good and max(x['drift'] for x in group.values())<=.02),
               geom=int(good and all(h['drift']<=.75*x['drift'] and x['drift']-h['drift']>=.02
                                     for x in (o,n))),
               fewer=int(h['changes']<min(o['changes'],n['changes'])))
    for field in ('recovery','strict'):
        for other in (o,n):
            diff=h[field]-other[field]
            for tag,value in [('gain',1),('loss',-1)]:
                row[field+'_'+tag+'_'+other['mode']]=int(diff==value)
    return row


def summarize(scenes,tests):
    totals={}
    comparisons={}
    def counts(rows):
        assert len(rows)==24
        return {k:sum(x[k] for x in rows) for k in rows[0] if k not in ('arm','mode','draw','drift')}
    for a in ARMS:
        totals[a]={}
        comparisons[a]=counts([q for q in tests if q['arm']==a])
        for m in MODES:
            group=[x for x in scenes if x['arm']==a and x['mode']==m]
            totals[a][m]=counts(group)
            good=[x['drift'] for x in group if x['drift']>=0]
            totals[a][m].update(complete_drift=len(good),median=float(np.median(good)) if good else None)
    b,h=comparisons['B'],comparisons['H']
    x=totals['H']['Half']
    gates=dict(geometry=h['geom']>=20 and b['stable']>=20 and b['geom']<=1,
               decisions=h['fewer']>=20,
               structure=min(x['recovery'],x['strict'],x['quiet'])>=20 and all(
                   h['recovery_loss_'+m]==0 and h['strict_loss_'+m]==0 and h['strict_gain_'+m]>=1
                   for m in MODES[:2]))
    return dict(totals=totals,comparisons=comparisons,gates=gates,passed=all(gates.values()))


def main(check):
    start=time.process_time()
    assert json.loads(LOCK.read_text())==dict(seal=sha(SEAL),predictions=sha(PRED))
    assert sha(TRUTH)==json.loads(SEAL.read_text())['truth']
    data=load()
    truth=json.loads(TRUTH.read_text())
    ps=json.loads(PRED.read_text())
    pred={(p['base'],p['arm'],p['mode']):p for p in ps}
    assert len(truth)==1728 and len(pred)==len(ps)==10368
    by_draw={d:[] for d in range(24)}
    for triple in data['triples'].tolist():
        by_draw[truth[triple[0]]['draw']].append(triple)
    scenes,tests,records=[],[],[]
    for d in range(24):
        rec={}
        geometry={}
        for triple in by_draw[d]:
            b=triple[0]
            q=truth[b]
            lookup={i:matrices(data,i) for i in triple}
            for a in ARMS:
                for m in MODES:
                    p=pred[b,a,m]
                    v,g=grade(q,p,[lookup[i][a] for i in p['rows']])
                    key=(a,m,q['case'],q['receiver'],q['shift'])
                    rec[key]=v
                    geometry[key]=g
                    records.append(v)
        assert len(rec)==432
        for a in ARMS:
            group={}
            for m in MODES:
                sub={k[2:]:v for k,v in rec.items() if k[:2]==(a,m)}
                kernels={k[2:]:v for k,v in geometry.items() if k[:2]==(a,m)}
                assert len(sub)==24
                group[m]=scene(d,a,m,sub,kernels)
                scenes.append(group[m])
            tests.append(compare(group))
    assert len(records)==10368 and len(tests)==144 and len(scenes)==432
    result=summarize(scenes,tests)
    filenames={}
    for name,values in [('records',records),('tests',tests),('scenes',scenes)]:
        path=ROOT/('s65-'+name+'.csv')
        if check:
            with path.open(newline='') as f:
                assert list(csv.DictReader(f))==[{k:str(v) for k,v in w.items()} for w in values]
        else:
            with path.open('x',newline='') as f:
                writer=csv.DictWriter(f,list(values[0]),lineterminator='\n')
                writer.writeheader()
                writer.writerows(values)
        filenames[path.name]=sha(path)
    path=ROOT/'s65-results.json'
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
    print('PASS S65 phase, stability and structural counts',sha(LEDGER),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    assert sys.argv[1:] in ([],['--check'])
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
