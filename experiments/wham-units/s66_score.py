"""S66. Score locked transition decisions and the separate planted assignments."""
import sys,time,csv,json
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s66_source import ARMS,CASES,POSITIVES,NEGATIVES,parameters,rng,DEN,MODES,sha
from s66_predict import SEAL,LOCK,PRED,load,matrices,combine
TRUTH=ROOT/'s66-truth.json'
LEDGER=ROOT/'s66-ledger.json'


PAIRS=('Rank','Sat')
VIEWS=((0,0),(0,34),(1,0),(1,34))
METHODS=tuple((a,m) for a in ARMS for m in MODES)+(('Z','Exact'),)


def grade(q,p,tracks):
    s=np.array(q['samples'],np.int64)*DEN
    complete=int(all(len(t)==len(s) and np.all(abs(t-s)<=560*DEN) for t,g in tracks))
    ready,g=combine(tracks)
    assert ready==p['ready'] and int(g is not None)==p['valid']
    correct=-1
    if q['case'] in POSITIVES:
        if complete and len(p['labels'])==30:
            correct=int((30+abs(np.dot(q['labels'],p['labels'])))//2)
        ok=int(p['call'] and correct>=26)
        final=int(p['kept'] and correct>=26)
    elif q['case'] in NEGATIVES:
        ok=int(ready and not p['call'])
        final=int(ready and not p['kept'])
    else:
        assert q['case']=='Move'
        ok=final=-1
    out=dict(draw=q['draw'],arm=p['arm'],mode=p['mode'],case=q['case'],receiver=q['receiver'],
             shift=q['shift'],base=q['row'],complete=complete,ready=ready,valid=p['valid'],
             peaks=sum(len(t) for t,k in tracks),correct=correct,call=p['call'],ok=ok,final=final,
             kept=p['kept'],edge_valid=p['edge_valid'],score=p['score'],veto=p['veto'])
    return out,g


def scene(d,a,m,rows):
    result=dict(draw=d,arm=a,mode=m)
    for stage,field,call in [('raw','ok','call'),('new','final','kept')]:
        passed={k:int(all(rows[k,r,s][field] for r,s in VIEWS)) for k in POSITIVES+NEGATIVES}
        result.update({stage+'_'+c.lower():value for c,value in passed.items()})
        result[stage+'_recovery']=int(all(passed[c] for c in POSITIVES))
        result[stage+'_strict']=int(all(passed.values()))
        result[stage+'_stable_sat']=int(any(all(rows['Sat',r,s][call] for s in (0,34)) for r in (0,1)))
    result['quiet']=int(not any(rows['Noise',r,s]['peaks'] for r,s in VIEWS))
    result['incompatible']=sum(1-x['ready'] for x in rows.values())
    for field in ('x','bits','scatter','recovery','strict'):
        result['lost_'+field]=int(result['raw_'+field]>result['new_'+field])
    result['gain_strict']=int(result['raw_strict']<result['new_strict'])
    return result


def center(x,u):
    y=x.copy()
    for sign in (-1,1):
        k=np.sign(u)==sign
        y[k]-=x[k].mean(axis=0)
    return y


def targets(d,j,u,v):
    assert np.array_equal(np.sign(u),np.sign(v)) and np.all(u!=0.)
    p=np.tile(np.arange(30),(200,1))
    gen=rng(d,30+j)
    for i in range(1,200):
        for sign in (-1,1):
            idx=np.flatnonzero(np.sign(u)==sign)
            p[i,idx]=gen.permutation(idx)
    x,y=(center(a,u) for a in (u,v))
    return x[p]/np.linalg.norm(x),y[p]/np.linalg.norm(y)


def diagnostic(d,j,u,q,w,a,m,members):
    worst=np.full(200,np.inf)
    for side,complete,g in members:
        if complete and g is not None:
            v=center(center(g,u).T,u).T
            scale=np.linalg.norm(v)
            if scale<=1e-10:
                b=np.zeros(200)
            else:
                b=(((q@v)*q).sum(axis=1)-((w@v)*w).sum(axis=1))*(1-2*side)/scale
            assert np.isfinite(b).all()
            worst=np.minimum(worst,b)
        else:
            worst[:]=-2.
            break
    assert len(members)==(2 if a=='Z' else 8)
    result=dict(draw=d,pair=PAIRS[j],arm=a,mode=m,complete=int(worst[0]>-2),
                margin=float(worst[0]),success=int(worst[0]>=.10))
    return result,(worst[1:]>=.10).astype(int)


def summarize(scenes,tests,nulls):
    totals={a:{} for a in ARMS}
    for a,m in METHODS[:-1]:
        scene_rows=[r for r in scenes if (r['arm'],r['mode'])==(a,m)]
        assert len(scene_rows)==24
        totals[a][m]={k:sum(r[k] for r in scene_rows) for k in scene_rows[0]
                      if k not in ('draw','arm','mode')}
    h=totals['H']['Half']
    blind=(min(h['new_recovery'],h['new_strict'],h['new_sat'],h['quiet'])>=20
           and max(h['lost_'+k] for k in ('x','bits','scatter','strict'))==0 and h['gain_strict']>=1)
    diagnostics={}
    for pair in PAIRS:
        panel={}
        for a,m in METHODS:
            group=[r for r in tests if (r['pair'],r['arm'],r['mode'])==(pair,a,m)]
            assert len(group)==24
            b=nulls[pair,a,m]
            count=sum(r['success'] for r in group)
            panel[a+'_'+m]=dict(complete=sum(r['complete'] for r in group),success=count,
                                reach=int(sum(b>=count)),maximum=int(b.max()))
        h=panel['H_Half']
        panel['gate']=(h['success']>=20 and h['reach']<=9 and panel['T_Half']['success']<=1
                       and panel['Z_Exact']['success']>=20)
        diagnostics[pair]=panel
    return dict(totals=totals,diagnostics=diagnostics,blind=blind,
                joint=all(diagnostics[k]['gate'] for k in PAIRS))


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
    for pair in data['pairs'].tolist():
        by_draw[truth[pair[0]]['draw']].append(pair)
    scenes,tests,records=[],[],[]
    nulls={(k,a,m):np.zeros(199,int) for k in PAIRS for a,m in METHODS}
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
        assert len(rec)==432
        for a in ARMS:
            for m in MODES:
                sub={k[2:]:v for k,v in rec.items() if k[:2]==(a,m)}
                assert len(sub)==36
                scenes.append(scene(d,a,m,sub))
        z=parameters(d)[1]
        for j,tag in enumerate(PAIRS):
            u,v=z[2+2*j:4+2*j]
            q,w=targets(d,j,u,v)
            for a,m in METHODS:
                members=[]
                for side,values in enumerate((u,v)):
                    if a=='Z':
                        members.append((side,1,np.outer(values,values)))
                    else:
                        for r,s in VIEWS:
                            key=(a,m,CASES[3+2*j+side],r,s)
                            members.append((side,rec[key]['complete'],geometry[key]))
                row,b=diagnostic(d,j,u,q,w,a,m,members)
                tests.append(row)
                nulls[tag,a,m]+=b
    assert len(records)==10368 and len(tests)==624 and len(scenes)==288
    result=summarize(scenes,tests,nulls)
    panels=[dict(pair=p,arm=a,mode=m,shuffle=i+1,count=int(b))
            for (p,a,m),arr in nulls.items() for i,b in enumerate(arr)]
    filenames={}
    for name,values in [('records',records),('panels',panels),('tests',tests),('scenes',scenes)]:
        path=ROOT/('s66-'+name+'.csv')
        if check:
            with path.open(newline='') as f:
                assert list(csv.DictReader(f))==[{k:str(v) for k,v in w.items()} for w in values]
        else:
            with path.open('x',newline='') as f:
                writer=csv.DictWriter(f,list(values[0]),lineterminator='\n')
                writer.writeheader()
                writer.writerows(values)
        filenames[path.name]=sha(path)
    path=ROOT/'s66-results.json'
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
    print('PASS S66 planted assignments and blind endpoints',sha(LEDGER),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    assert sys.argv[1:] in ([],['--check'])
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
