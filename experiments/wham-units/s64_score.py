"""S64. Factorial crop comparisons and structural checks on locked predictions."""
import sys,time,csv,json
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s64_source import ARMS,CASES,SHIFTS,PRIMARY,DEN,sha
from s64_predict import SEAL,LOCK,PRED,load,matrices
from s64_square import square,FIELDS
from s61_predict import center
TRUTH=ROOT/'s64-truth.json'
LEDGER=ROOT/'s64-ledger.json'
EDGES=((0,1),(2,3),(0,2),(1,3),(0,3),(1,2))


def grade(q,w):
    t=np.array(w['times'],np.int64)
    s=np.array(q['samples'],np.int64)*DEN
    complete=int(len(t)==len(s) and np.all(abs(t-s)<=560*DEN))
    correct=-1
    if q['case'] in CASES[:2]:
        if complete and len(w['labels'])==30:
            correct=int((30+abs(np.dot(q['labels'],w['labels'])))//2)
        ok=int(w['call'] and correct>=26)
    else:
        ok=1-w['call']
    return dict(row=q['row'],draw=q['draw'],case=q['case'],receiver=q['receiver'],shift=q['shift'],
                arm=w['arm'],complete=complete,peaks=len(t),correct=correct,call=w['call'],ok=ok)


def shape(g):
    y=center(g)
    scale=np.linalg.norm(y)
    return y/scale if scale>1.e-10 else None


def group(d,a,c,r,records,kernels):
    calls=[p['call'] for p in records]
    out=dict(draw=d,arm=a,case=c,receiver=r,code=''.join(map(str,calls)),**square(calls))
    out['complete']=int(all(x['complete'] for x in records))
    valid=out['complete'] and c in PRIMARY and all(g is not None for g in kernels)
    out['valid']=int(valid)
    for i,j in EDGES:
        drift=-1.
        if valid:
            u,v=kernels[i],kernels[j]
            drift=1-float(np.sum(u*v))
            assert abs(drift-float(np.sum((u-v)**2))*.5)<1e-10
            drift=max(0.,drift)
        out['d'+str(i)+str(j)]=drift
    return out


def scene(d,a,records,groups):
    out=dict(draw=d,arm=a)
    targets={}
    for c in CASES:
        targets[c]=int(all(p['ok'] for p in records if p['case']==c))
        out[c.lower()]=targets[c]
    out['recovery']=int(targets['X'] and targets['Bits'])
    out['strict']=int(all(targets.values()))
    out['quiet']=int(not any(p['peaks'] for p in records if p['case']=='Noise'))
    primary=[g for g in groups if g['case'] in PRIMARY]
    assert len(records)==48 and len(groups)==12 and len(primary)==6
    for prefix,items in (('',primary),('all_',groups)):
        for k in FIELDS:
            out[prefix+k]=sum(row[k] for row in items)
        out[prefix+'any']=int(any(row['short']+row['long'] for row in items))
        out[prefix+'rep']=int(out[prefix+'diagonal']>0)
        for k,j in [('short','long'),('long','short')]:
            out[prefix+'more_'+k]=int(out[prefix+k]>out[prefix+j])
    ok=int(all(g['valid'] for g in primary))
    out['valid']=ok
    u,v=[sum(g[k] for k in keys for g in primary)/12 if ok else -1.
         for keys in [('d01','d23'),('d02','d13')]]
    out.update(drift_short=u,drift_long=v,geom_short=int(ok and u>=2*v and u-v>=.02),
               geom_long=int(ok and v>=2*u and v-u>=.02),stable=int(ok and max(u,v)<=.02))
    return out


def summary(scenes):
    totals={}
    by={}
    for a in ARMS:
        group=[w for w in scenes if w['arm']==a]
        assert len(group)==24
        totals[a]={key:sum(w[key] for w in group) for key in group[0] if key not in
                   ('draw','arm','drift_short','drift_long')}
        for w in group:
            by[a,w['draw']]=w
    changes={}
    for k in ('recovery','strict'):
        for label,u,v in [('gain','J','H'),('loss','H','J')]:
            changes[k+'_'+label]=sum(by[u,d][k]>by[v,d][k] for d in range(24))
    h,j,b=totals['H'],totals['J'],totals['B']
    gates={}
    for k in ('short','long'):
        gates['calls_'+k]=h['more_'+k]>=20 and h['rep']>=20 and b['any']<=1
        gates['drift_'+k]=h['geom_'+k]>=20 and b['stable']>=20
        gates['persists_'+k]=gates['drift_'+k] and j['geom_'+k]>=20
    gates['candidate']=min(j['recovery'],j['strict'],j['quiet'])>=20 and changes['recovery_loss']==0
    return dict(totals=totals,changes=changes,gates=gates)


def main(check):
    start=time.process_time()
    assert json.loads(LOCK.read_text())==dict(seal=sha(SEAL),predictions=sha(PRED))
    assert sha(TRUTH)==json.loads(SEAL.read_text())['truth']
    data=load()
    truth=json.loads(TRUTH.read_text())
    pred=json.loads(PRED.read_text())
    assert len(truth)==1152 and len(pred)==6912
    records={}
    for w in pred:
        q=truth[w['row']]
        assert q['row']==w['row']
        records[q['draw'],w['arm'],q['case'],q['receiver'],q['shift']]=grade(q,w)
    assert len(records)==6912
    groups=[]
    scenes=[]
    for d in range(24):
        shapes={}
        for c in PRIMARY:
            for r in (0,1):
                for s in SHIFTS:
                    i=records[d,'H',c,r,s]['row']
                    for a,(_,g) in matrices(data,i).items():
                        shapes[a,c,r,s]=shape(g)
        for a in ARMS:
            rec=[]
            block=[]
            for c in CASES:
                for r in (0,1):
                    items=[records[d,a,c,r,s] for s in SHIFTS]
                    kernels=[shapes.get((a,c,r,s)) for s in SHIFTS]
                    block.append(group(d,a,c,r,items,kernels))
                    rec.extend(items)
            groups.extend(block)
            scenes.append(scene(d,a,rec,block))
    assert len(scenes)==144 and len(groups)==1728
    result=summary(scenes)
    filenames={}
    for name,values in [('records',list(records.values())),('groups',groups),('scenes',scenes)]:
        path=ROOT/('s64-'+name+'.csv')
        if check:
            with path.open(newline='') as f:
                assert list(csv.DictReader(f))==[{k:str(v) for k,v in w.items()} for w in values]
        else:
            with path.open('x',newline='') as f:
                writer=csv.DictWriter(f,list(values[0]),lineterminator='\n')
                writer.writeheader()
                writer.writerows(values)
        filenames[path.name]=sha(path)
    path=ROOT/'s64-results.json'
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
    print('PASS S64 crop, geometry and structural decisions',sha(LEDGER),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    assert sys.argv[1:] in ([],['--check'])
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
