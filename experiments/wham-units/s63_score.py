"""S63. Score locked blind decisions and the separate planted-assignment tests."""
import sys,time,csv,json
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s63_source import parameters,ARMS,CASES,VIEWS,DEN,sha,rng
from s63_predict import SEAL,LOCK,PRED,load
from s61_predict import vectors
TRUTH=ROOT/'s63-truth.json'
LEDGER=ROOT/'s63-ledger.json'
KINDS=('full','first','residual')
PAIRS=('Rank','Sat')


def grade(q,w):
    t=np.array(w['times'],np.int64)
    s=np.array(q['samples'],np.int64)*DEN
    complete=int(len(t)==len(s) and np.all(abs(t-s)<=560*DEN))
    correct=-1
    if q['case'] in CASES[:2]:
        if complete and len(w['labels'])==30:
            correct=int((30+abs(np.dot(q['labels'],w['labels'])))//2)
        ok=int(w['call'] and correct>=26)
        final=int(w['kept'] and correct>=26)
    else:
        ok=1-w['call']
        final=1-w['kept']
    return dict(row=q['row'],draw=q['draw'],case=q['case'],view=q['view'],arm=w['arm'],
                complete=complete,peaks=len(t),correct=correct,raw=w['call'],kept=w['kept'],
                ok=ok,final=final,ready=w['ready'],veto=w['veto'])


def blind(draw,a,r):
    out=dict(draw=draw,arm=a)
    for tag,field in [('base','ok'),('new','final')]:
        stats={k:int(all(r[k,v][field] for v in VIEWS)) for k in CASES}
        out.update({tag+'_'+k.lower():b for k,b in stats.items()})
        out[tag+'_recovery']=int(all(stats[k] for k in CASES[:2]))
        out[tag+'_strict']=int(all(stats.values()))
    out['quiet']=int(not any(r['Noise',v]['peaks'] for v in VIEWS))
    out['loss']=int(out['base_recovery']>out['new_recovery'])
    out['gain']=int(out['base_strict']<out['new_strict'])
    out['drop']=int(out['base_strict']>out['new_strict'])
    for k in CASES:
        for flag in ('ready','veto'):
            out[flag+'_'+k.lower()]=r[k,'A'][flag]
    return out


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


def scores(g,axis,u,q,w):
    a=center(center(g,u).T,u).T
    x=center(np.asarray(axis),u)
    scale=np.linalg.norm(a)
    if scale<=1e-10:
        return np.zeros((len(q),3))
    def values(z):
        return np.stack((((z@a)*z).sum(axis=1),(z@x)**2),axis=1)
    full,first=((values(q)-values(w))/scale).T
    return np.column_stack((full,first,full-first))


def diagnostic(d,j,u,v,a,members):
    q,w=targets(d,j,u,v)
    details=[]
    worst=np.full((200,3),np.inf)
    for side,view,complete,g,axis in members:
        if complete:
            m=scores(g,axis,u,q,w)*(1-2*side)
            assert np.isfinite(m).all()
            worst=np.minimum(worst,m)
        else:
            m=np.full((1,3),-2.)
            worst[:]=-2.
        details.append(dict(draw=d,pair=PAIRS[j],arm=a,side=side,view=view,complete=int(complete),
                            **dict(zip(KINDS,map(float,m[0])))))
    assert len(details)==(2 if a=='Z' else 8)
    result=dict(draw=d,pair=PAIRS[j],arm=a,complete=int(all(r['complete'] for r in details)))
    for k,col in enumerate(KINDS):
        result['min_'+col]=float(worst[0,k])
        result[col]=int(worst[0,k]>=.10)
    return details,result,(worst[1:]>=.10).astype(int)


def summarize(scenes,tests,nulls):
    totals={}
    for a in ARMS:
        group=[w for w in scenes if w['arm']==a]
        assert len(group)==24
        totals[a]={key:sum(w[key] for w in group) for key in group[0] if key not in ('draw','arm')}
    diag={}
    for pair in PAIRS:
        panel={}
        for a in (*ARMS,'Z'):
            group=[r for r in tests if r['pair']==pair and r['arm']==a]
            assert len(group)==24
            counts={k:sum(r[k] for r in group) for k in ('complete',*KINDS)}
            for k,col in enumerate(KINDS):
                b=nulls[pair,a][:,k]
                counts[col+'_reach']=int(sum(b>=counts[col]))
                counts[col+'_max']=int(b.max())
            panel[a]=counts
        panel['gate']={c:panel['H'][c]>=20 and panel['T'][c]<=1 and panel['H'][c+'_reach']<=9
                        and panel['Z']['full']>=20 for c in KINDS}
        diag[pair]=panel
    full=all(diag[p]['gate']['full'] for p in PAIRS)
    extra=full and all(diag[p]['gate']['residual'] for p in PAIRS)
    h=totals['H']
    passed=min(h['new_recovery'],h['new_strict'],h['quiet'])>=20 and h['loss']==0
    return dict(totals=totals,diagnostics=diag,full=full,extra=extra,blind=passed)


def main(check):
    start=time.process_time()
    assert json.loads(LOCK.read_text())==dict(seal=sha(SEAL),predictions=sha(PRED))
    assert sha(TRUTH)==json.loads(SEAL.read_text())['truth']
    data=load()
    truth=json.loads(TRUTH.read_text())
    pred=json.loads(PRED.read_text())
    assert len(truth)==768 and len(pred)==3072
    index,records={},{}
    for w in pred:
        q=truth[w['row']]
        assert q['row']==w['row']
        index[q['row'],w['arm']]=w
        records[q['draw'],w['arm'],q['case'],q['view']]=grade(q,w)
    assert len(index)==len(records)==3072
    nulls={(p,a):np.zeros((199,3),int) for p in PAIRS for a in (*ARMS,'Z')}
    scenes,tests,details=[],[],[]
    for d in range(24):
        z=parameters(d)[1]
        for a in ARMS:
            r={(k,v):records[d,a,k,v] for k in CASES for v in VIEWS}
            scenes.append(blind(d,a,r))
        for j,pair in enumerate(PAIRS):
            s=CASES.index(pair)
            u,v=z[s:s+2]
            packed={}
            for i in range(2):
                for view in VIEWS:
                    row=records[d,'H',CASES[s+i],view]['row']
                    packed[i,view]=vectors(data,row)
            for a in (*ARMS,'Z'):
                members=[]
                for i,t in enumerate((u,v)):
                    if a=='Z':
                        members.append((i,'-',1,np.outer(t,t),t-t.mean()))
                    else:
                        for view in VIEWS:
                            rec=records[d,a,CASES[s+i],view]
                            g=packed[i,view][a][1]
                            members.append((i,view,rec['complete'],g,index[rec['row'],a]['axis']))
                rows,result,b=diagnostic(d,j,u,v,a,members)
                details.extend(rows)
                tests.append(result)
                nulls[pair,a]+=b
    assert len(scenes)==96 and len(tests)==240 and len(details)==1632
    result=summarize(scenes,tests,nulls)
    panels=[dict(pair=p,arm=a,shuffle=i+1,**dict(zip(KINDS,map(int,b))))
            for (p,a),arr in nulls.items() for i,b in enumerate(arr)]
    filenames={}
    for name,values in [('records',list(records.values())),('margins',details),('panels',panels),('tests',tests),('scenes',scenes)]:
        path=ROOT/('s63-'+name+'.csv')
        if check:
            with path.open(newline='') as f:
                assert list(csv.DictReader(f))==[{k:str(v) for k,v in w.items()} for w in values]
        else:
            with path.open('x',newline='') as f:
                writer=csv.DictWriter(f,list(values[0]),lineterminator='\n')
                writer.writeheader()
                writer.writerows(values)
        filenames[path.name]=sha(path)
    path=ROOT/'s63-results.json'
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
    print('PASS S63 component and paired decisions',sha(LEDGER),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    assert sys.argv[1:] in ([],['--check'])
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
