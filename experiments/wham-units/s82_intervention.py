"""S82 archived S80. Compare paired local choices with the S80 projected readout on common support."""
from pathlib import Path
import sys,time,itertools,json,csv
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s82_lock import BIND,DEC,verify_lock
from s81_score import TRI,ARMS,MODES,CASES,LINEAR,NULL,middle,scene,summarize,sha
from s80_source import parameters
SEAL,PRED,TRUTH,LEDGER=[ROOT/('s80-'+n) for n in ('seal.json','predictions.npz','truth.json','ledger.json')]
Q=np.array(list(itertools.combinations(range(30),4)))
LOOK=np.full((30,30,30),-1,np.int32)
LOOK[tuple(TRI.T)]=np.arange(len(TRI))
CLOSE=np.stack([LOOK[tuple(Q[:,cols].T)] for cols in itertools.combinations(range(4),3)],axis=1)
assert CLOSE.shape==(27405,4) and np.min(CLOSE)==0
METRICS=('axisResolved','axisCompatible','resolved','compatible','axisTies','ties')
FIELDS=('complete','ordered','pure','mixed','opposite','total','unresolved','agree')+METRICS
PAIR=('joint','order','reverse','phase','back','directComplete','direct','both','changed','stable','diff')
RESULT=ROOT/'s82-geometry.json'
BOOK=ROOT/'s82-geometry-ledger.json'


def consistency(x):
    a,b,c,d=np.sort(x[CLOSE],axis=1).T
    resolved=a>=0
    good=resolved&(a==b)&(b<c)&(c==d)
    return int(resolved.sum()),int(good.sum())


def align(x,identity):
    idx=np.asarray(identity)
    assert np.array_equal(np.sort(idx),np.arange(30))
    slots=LOOK[tuple(np.sort(idx[TRI],axis=1).T)]
    out=np.full(len(x),-1,np.int16)
    good=x>=0
    out[slots[good]]=idx[x[good]]
    return out


def score_one(v,x,projected,identity,rank):
    c=v['case']
    v.update(ordered=0,total=-1,pure=-1,mixed=-1,opposite=-1,unresolved=-1,
             _canon=None,_correct=None,_mixed=None)
    v.update(dict.fromkeys(METRICS,-1))
    if not v['complete']:
        return
    assert x.shape==projected.shape==(4060,)
    assert np.all((x==-1)|np.any(TRI==x[:,None],axis=1))
    v['_canon']=align(x,identity)
    v['resolved'],v['compatible']=consistency(x)
    v['axisResolved'],v['axisCompatible']=consistency(projected)
    v['ties']=int(np.sum(x<0))
    v['axisTies']=int(np.sum(projected<0))
    assert v['axisResolved']==v['axisCompatible']
    if c=='Swap':
        return
    y,w=middle(rank),middle(np.sign(rank)-rank)
    if c=='Reverse':
        y,w=w,y
    mix=y!=w
    assert mix.sum()==3150
    ok=x==y
    a,b=int(ok[~mix].sum()),int(ok[mix].sum())
    v.update(pure=a,mixed=b,total=a+b,opposite=int((x[mix]==w[mix]).sum()),
             ordered=int(a>=455 and b>=1969),unresolved=v['ties'])
    if c in ('Rank','Reverse'):
        v['_correct'],v['_mixed']=ok,mix


def get_csv(name,key):
    with (ROOT/('s80-'+name+'.csv')).open(newline='') as f:
        data=[{k:(v if k in ('arm','mode','case') else float(v) if '.' in v or 'e' in v.lower() else int(v))
               for k,v in row.items()} for row in csv.DictReader(f)]
    lookup={tuple(v[k] for k in key):v for v in data}
    assert len(data)==len(lookup)
    return lookup


def improvement(ok,combined,correct,agree):
    return int(ok and combined and correct>=203 and agree>=203)


def qualify(report,axis,stats):
    def tests(q,a):
        g=q['cross'][a]['V4']
        t=q['totals'][a]['V4']
        ok=all(t[c]['complete']>=20 and t[c]['ordered']<=1 for c in NULL)
        return ok and min(g['order'],g['direct'],g['both'])>=20
    ctrl=all(q['gates']['control'] and tests(q,'U') for q in (report,axis))
    out={'control':ctrl}
    for a in ('H','D'):
        full=ctrl and tests(report,a)
        line=ctrl and tests(axis,a)
        loss=full and not line and stats[a]['V4']['margin']>=20
        out[a]=dict(full=full,axis=line,loss=loss)
    out['shared']={k:out['H'][k] and out['D'][k] for k in out['H']}
    return out


def med(seq):
    return float(np.median(seq)) if seq else None


def compare(new,old,pairs,base):
    stats={a:{} for a in ARMS}
    details=[]
    for p in pairs:
        a,m,d=[p[k] for k in ('arm','mode','draw')]
        x=base[a,m,d]
        assert p['directComplete']==x['directComplete']
        row={k:p[k] for k in ('arm','mode','draw')+PAIR}
        row.update({'axis_'+k:x[k] for k in PAIR})
        good=p['directComplete']
        correct=agree=-5000.
        if good:
            def mean(name):
                return float(np.mean([new[a,m,d,c][name]-old[a,m,d,c][name] for c in LINEAR]))
            correct,agree=mean('total'),mean('agree')
        row.update(gain=correct,repeatGain=agree,margin=improvement(good,p['both'],correct,agree))
        details.append(row)
    for a,m in itertools.product(ARMS,MODES):
        sub=[v for v in details if v['arm']==a and v['mode']==m]
        assert len(sub)==24
        s={'margin':sum(v['margin'] for v in sub)}
        both=[v for v in sub if v['directComplete']]
        s['n']=len(both)
        for k in ('gain','repeatGain'):
            s[k]=med([v[k] for v in both])
            s[k+'Negative']=sum(v[k]<0 for v in both)
            s[k+'Positive']=sum(v[k]>0 for v in both)
        stats[a][m]=s
    return stats,details


def build():
    verify_lock()
    assert sha(TRUTH)==json.loads(SEAL.read_text())['truth']
    ledger=json.loads(LEDGER.read_text())
    assert ledger['lock']==json.loads(BIND.read_text())['projection']
    assert all(sha(ROOT/k)==h for k,h in ledger['files'].items())
    truth=json.loads(TRUTH.read_text())
    with np.load(PRED,allow_pickle=False) as f:
        group,coord,p=[f[k] for k in ('groups','coord','candidate_ptr')]
    with np.load(DEC,allow_pickle=False) as f:
        ptr,values=f['ptr'],f['values']
    assert ptr.shape==(8065,) and np.all(np.diff(ptr)>=0) and ptr[0]==0 and ptr[-1]==len(values)
    base=get_csv('pairs',('arm','mode','draw'))
    old=get_csv('scenes',('arm','mode','draw','case'))
    orig=get_csv('records',('arm','mode','draw','case','receiver'))
    assert (len(base),len(old),len(orig))==(336,4032,8064)
    records=[]
    result={}
    summary=[]
    ranks={(d,r):parameters(d,r)[1][2] for d in range(24) for r in range(2)}
    for i,g in enumerate(group):
        q=truth[g[0,0]]
        key=q['draw'],q['case'],q['receiver']
        assert key not in result
        result[key]=(i,q['identity'])
    assert len(result)==576
    for a,m,d,c in itertools.product(ARMS,MODES,range(24),CASES):
        rows=[]
        k=a,m,d,c
        for r in (0,1):
            i,ids=result[d,c,r]
            slot=14*i+2*ARMS.index(a)+MODES.index(m)
            v=orig[k+(r,)].copy()
            x=values[ptr[slot]:ptr[slot+1]]
            u=coord[p[slot]:p[slot+1]]
            projected=middle(u) if v['complete'] else None
            score_one(v,x,projected,ids,ranks[d,r])
            rows.append(v)
        records.extend(rows)
        t=scene(d,c,a,m,rows)
        assert t['complete']==old[k]['complete']
        for name in METRICS:
            t[name]=sum(v[name] for v in rows)/2 if t['complete'] else -3.
        summary.append(t)
    report,pairs=summarize(summary,records)
    axis=json.loads((ROOT/'s80-results.json').read_text())
    scenes={(v['arm'],v['mode'],v['draw'],v['case']):v for v in summary}
    for a,m,c in itertools.product(ARMS,MODES,CASES):
        sub=[scenes[a,m,d,c] for d in range(24) if scenes[a,m,d,c]['complete']]
        cell=report['totals'][a][m][c]
        assert len(sub)==cell['complete']==axis['totals'][a][m][c]['complete']
        for name in METRICS:
            cell[name]=med([v[name] for v in sub])
    stats,details=compare(scenes,old,pairs,base)
    trimmed={a:{m:{c:{k:v[k] for k in FIELDS} for c,v in cells.items()} for m,cells in modes.items()}
             for a,modes in report['totals'].items()}
    obj=dict(totals=trimmed,cross=report['cross'],paired=stats,decision=qualify(report,axis,stats))
    rec=[{k:v[k] for k in ('arm','mode','draw','case','receiver')+FIELDS if k!='agree'} for v in records]
    rows=[{k:v[k] for k in ('arm','mode','draw','case')+FIELDS} for v in summary]
    return obj,dict(individual=rec,comparison=rows,contrasts=details)


def main(check):
    t=time.process_time()
    obj,tables=build()
    hashes={}
    for name,data in tables.items():
        path=ROOT/('s82-'+name+'.csv')
        if check:
            with path.open(newline='') as f:
                assert list(csv.DictReader(f))==[{k:str(v) for k,v in row.items()} for row in data]
        else:
            with path.open('x',newline='') as f:
                out=csv.DictWriter(f,list(data[0]),lineterminator='\n')
                out.writeheader()
                out.writerows(data)
        hashes[path.name]=sha(path)
    if check:
        assert json.loads(RESULT.read_text())==obj
    else:
        with RESULT.open('x') as f:
            json.dump(obj,f,allow_nan=False,indent=1)
    hashes[RESULT.name]=sha(RESULT)
    book=dict(bound=sha(BIND),axis=sha(LEDGER),files=hashes)
    if check:
        assert json.loads(BOOK.read_text())==book
    else:
        with BOOK.open('x') as f:
            json.dump(book,f,indent=2)
    print('PASS S82 archived S80 full geometry and paired comparison',sha(BOOK),'CPU',round(time.process_time()-t,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Assertions and optional --check only')
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
