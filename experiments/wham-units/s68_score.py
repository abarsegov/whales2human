"""S68. Independent binary, structural and coverage gates after locking."""
import sys,time,csv,json
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s68_source import ARMS,CASES,POSITIVES,NEGATIVES,parameters,rng,DEN,MODES,sha
from s68_predict import SEAL,LOCK,PRED,load,matrices,combine,project
TRUTH=ROOT/'s68-truth.json'
LEDGER=ROOT/'s68-ledger.json'


VIEWS=((0,0),(0,34),(1,0),(1,34))
BINARY=('Ref',)+POSITIVES


def grade(q,p,tracks):
    s=np.array(q['samples'],np.int64)*DEN
    complete=int(all(len(t)==len(s) and np.all(abs(t-s)<=560*DEN) for t,g in tracks))
    ready,g=combine(tracks)
    assert ready==p['ready'] and int(g is not None)==p['valid']
    correct=-1
    if complete and len(p['labels'])==30 and q['case'] in (*BINARY,'Sat'):
        truth=q['labels'] if q['labels'] else parameters(q['draw'])[1][2]
        correct=int((30+abs(np.dot(truth,p['labels'])))//2)
    ok=int(p['call'] and correct>=26) if q['case'] in BINARY else int(ready and not p['call'])
    out=dict(draw=q['draw'],arm=p['arm'],mode=p['mode'],case=q['case'],receiver=q['receiver'],
             shift=q['shift'],base=q['row'],complete=complete,ready=ready,valid=p['valid'],
             peaks=sum(len(t) for t,k in tracks),correct=correct,call=p['call'],ok=ok,rank=p['rank'],
             score=p['score'],reach=p['reach'],candidate=int(correct>=26))
    return out,g


def scene(d,a,m,rows):
    result=dict(draw=d,arm=a,mode=m)
    for c in CASES:
        part=[rows[c,r,s] for r,s in VIEWS]
        key=c.lower()
        result[key]=int(all(t['ok'] for t in part))
        if c in BINARY:
            result[key+'_candidate']=int(all(t['candidate'] for t in part))
            fail='ok'
            if not all(t['complete'] for t in part):
                fail='detection'
            elif not all(t['call'] for t in part):
                fail='split'
            elif not result[key]:
                fail='labels'
            assert result[key]==(fail=='ok')
            for k in ('detection','split','labels'):
                result[key+'_'+k]=int(fail==k)
    result['joint']=int(all(result[c.lower()] for c in POSITIVES))
    result['joint_candidate']=int(all(result[c.lower()+'_candidate'] for c in POSITIVES))
    result['strict']=int(result['joint'] and all(result[c.lower()] for c in NEGATIVES))
    result['quiet']=int(not any(rows['Noise',r,s]['peaks'] for r,s in VIEWS))
    result['ref_only']=result['ref']*(1-result['x'])
    result['x_only']=result['x']*(1-result['ref'])
    result['incompatible']=sum(1-x['ready'] for x in rows.values())
    for c in NEGATIVES:
        result[c.lower()+'_false']=int(any(rows[c,r,s]['call'] for r,s in VIEWS))
    calls=[x for x in rows.values() if x['case']=='Sat' and x['call']]
    result.update(sat_calls=len(calls),sat_complete=sum(x['correct']>=0 for x in calls),
                  sat_exact=sum(x['correct']==30 for x in calls),sat_close=sum(x['correct']>=26 for x in calls))
    return result


def targets(d):
    x=parameters(d)[1][0]
    q=(x-x.mean())/np.linalg.norm(x-x.mean())
    gen=rng(d,30)
    return np.stack([q]+[q[gen.permutation(30)] for j in range(199)])


def diagnostic(d,a,m,c,views,q):
    assert len(views)==4
    valid=all(complete and g is not None for complete,g in views)
    if valid:
        worst=np.minimum.reduce([((q@g)*q).sum(axis=1) for _,g in views])
        reach=int(np.sum(np.round(worst[1:],10)>=np.round(worst[0],10)))
    else:
        worst=np.full(200,-2.)
        reach=199
    return dict(draw=d,arm=a,mode=m,case=c,valid=int(valid),minimum=float(worst[0]),
                reach=reach,aligned=int(valid and worst[0]>=.50 and reach<=9)),worst


def gates(totals,pairs):
    b,u,t=[totals[k]['Axis'] for k in ('B','U','T')]
    control=min(b['ref'],u['ref'],u['x'])>=20 and max(b['x'],t['x'])<=1
    h,b,u,t=[totals[k]['Space'] for k in ('H','B','U','T')]
    def pass_sign(key):
        gains=pairs['H']['Line'][key]
        return (min(h['ref'+key],h['x'+key],u['x'+key])>=20 and max(b['x'+key],t['x'+key])<=1
                and gains['gain']>=6 and gains['loss']<=1)
    candidate=control and pass_sign('_candidate')
    issued=candidate and pass_sign('')
    structure=issued and min(h['joint'],h['strict'],h['sat'],h['quiet'])>=20
    coverage=control and min(h['ref_align'],h['x_align'],u['x_align'])>=20 and max(b['x_align'],t['x_align'])<=1
    return dict(manipulation=control,candidate=candidate,issued=issued,structure=structure,coverage=coverage)


def summarize(scenes,tests):
    totals={a:{} for a in ARMS}
    for a in ARMS:
        for m in MODES:
            rows=[r for r in scenes if (r['arm'],r['mode'])==(a,m)]
            assert len(rows)==24
            total={k:sum(r[k] for r in rows) for k in rows[0] if k not in ('draw','arm','mode')}
            for c in (() if m=='Axis' else ('Ref','X')):
                selection=[r for r in tests if (r['arm'],r['mode'],r['case'])==(a,m,c)]
                assert len(selection)==24
                total[c.lower()+'_align']=sum(r['aligned'] for r in selection)
                total[c.lower()+'_valid']=sum(r['valid'] for r in selection)
            totals[a][m]=total
    pairs={}
    by={(s['draw'],s['arm'],s['mode']):s for s in scenes}
    for a in ARMS:
        pairs[a]={}
        for m in ('Axis','Line'):
            pair={}
            for key in ('','_candidate'):
                v=[by[d,a,'Space']['x'+key]-by[d,a,m]['x'+key] for d in range(24)]
                pair[key]=dict(gain=v.count(1),loss=v.count(-1))
            pairs[a][m]=pair
    decisions=gates(totals,pairs)
    named={a:{m:dict(candidate=p['_candidate'],issued=p['']) for m,p in w.items()} for a,w in pairs.items()}
    return dict(totals=totals,pairs=named,gates=decisions)


def main(check):
    start=time.process_time()
    assert json.loads(LOCK.read_text())==dict(seal=sha(SEAL),predictions=sha(PRED))
    assert sha(TRUTH)==json.loads(SEAL.read_text())['truth']
    data=load()
    truth=json.loads(TRUTH.read_text())
    ps=json.loads(PRED.read_text())['rows']
    pred={(p['base'],p['arm'],p['mode']):p for p in ps}
    assert len(truth)==1536 and len(pred)==len(ps)==16128
    by_draw={d:[] for d in range(24)}
    for pair in data['pairs'].tolist():
        by_draw[truth[pair[0]]['draw']].append(pair)
    scenes,tests,records=[],[],[]
    panels=[]
    for d in range(24):
        rec={}
        geometry={}
        for pair in by_draw[d]:
            b=pair[0]
            q=truth[b]
            lookup={i:matrices(data,i) for i in pair}
            for a in ARMS:
                for m in MODES:
                    p=pred[b,a,m]
                    v,g=grade(q,p,[lookup[i][a] for i in p['rows']])
                    key=(a,m,q['case'],q['receiver'],q['shift'])
                    rec[key]=v
                    geometry[key]=g
                    records.append(v)
        assert len(rec)==672
        q=targets(d)
        for a in ARMS:
            for m in MODES:
                sub={k[2:]:v for k,v in rec.items() if k[:2]==(a,m)}
                assert len(sub)==32
                scenes.append(scene(d,a,m,sub))
                for c in (() if m=='Axis' else ('Ref','X')):
                    views=[]
                    for r,s in VIEWS:
                        p,rank=project(geometry[a,m,c,r,s],m)
                        assert rank==sub[c,r,s]['rank']
                        views.append((sub[c,r,s]['complete'],p))
                    test,scores=diagnostic(d,a,m,c,views,q)
                    tests.append(test)
                    panels.append(scores)
    assert len(records)==16128 and len(tests)==672 and len(scenes)==504
    result=summarize(scenes,tests)
    filenames={}
    path=ROOT/'s68-panels.npy'
    if check:
        np.testing.assert_allclose(np.load(path,allow_pickle=False),np.stack(panels),rtol=1e-9,atol=1e-10)
    else:
        with path.open('xb') as f:
            np.save(f,np.stack(panels),allow_pickle=False)
    filenames[path.name]=sha(path)
    for name,values in [('records',records),('tests',tests),('scenes',scenes)]:
        path=ROOT/('s68-'+name+'.csv')
        if check:
            with path.open(newline='') as f:
                assert list(csv.DictReader(f))==[{k:str(v) for k,v in w.items()} for w in values]
        else:
            with path.open('x',newline='') as f:
                writer=csv.DictWriter(f,list(values[0]),lineterminator='\n')
                writer.writeheader()
                writer.writerows(values)
        filenames[path.name]=sha(path)
    path=ROOT/'s68-results.json'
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
    print('PASS S68 decisions and coverage',sha(LEDGER),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    assert sys.argv[1:] in ([],['--check'])
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
