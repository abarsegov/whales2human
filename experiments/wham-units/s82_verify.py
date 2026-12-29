"""Independent replay from the original G using spectral factors and permutation lookup."""
from pathlib import Path
import sys,csv,time,json,itertools,statistics,importlib
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s81_reference_middle import farthest,quartets
from s81_reference import middles,TRIPLES
from s82_reference import canonical
from s82_panelcheck import check
from s82_lock import path,sha,BIND,verify_lock,local,PINS
from s82_panels import SUMMARY,ROWS,LEDGER,GATES


def table(file):
    def cv(t):
        if t=='':
            return None
        try:
            return int(t)
        except ValueError:
            try:
                return float(t)
            except ValueError:
                return t
    with file.open(newline='') as f:
        return [{k:cv(t) for k,t in row.items()} for row in csv.DictReader(f)]


def recheck(g,y,ids,x,u):
    lab=middles(y)
    s=y[TRIPLES]>0
    mix=np.any(s,axis=1)&~np.all(s,axis=1)
    z=farthest(g)
    assert np.array_equal(z,x)
    axis=middles(u)
    assert len(u)==30
    # The locked axis and G must describe the same direction up to sign.
    eigen=g@u
    assert abs(np.linalg.norm(u)-1.)<1.e-9
    assert np.max(abs(eigen-(u@eigen)*u))<1.e-8
    assert abs(u@eigen-np.linalg.eigvalsh(g)[-1])<1.e-8
    out={}
    for method,v in [('axis',axis),('full',z)]:
        resolved,compatible=quartets(v)
        ok=v==lab
        common=int(ok[~mix].sum())
        mixed=int(ok[mix].sum())
        out[method]=dict(total=common+mixed,mixed=mixed,pure=common,ties=int(np.count_nonzero(v<0)),
            resolved=resolved,compatible=compatible,ordered=int(common*2>=910 and mixed*8>=3150*5),
            picks=canonical(v,ids))
    return out


def pair(a,b):
    r={k:(a[k]+b[k])/2 for k in ('total','mixed','pure','ties','resolved','compatible')}
    x,y=a['picks'],b['picks']
    r.update(ordered=min(a['ordered'],b['ordered']),agree=int(np.count_nonzero((x==y)&(y!=-1))))
    return r


def main():
    t=time.process_time()
    verify_lock()
    ledger=json.loads(LEDGER.read_text())
    assert sha(BIND)==ledger['bound']
    assert all(sha(ROOT/n)==h for n,h in ledger['files'].items())
    rows=table(ROWS)
    summary=table(SUMMARY)
    assert check(rows,summary,json.loads(GATES.read_text()))
    record={(q['panel'],q['arm'],q['mode'],q['method'],q['case'],q['draw']):q for q in rows}
    matrices=checked=0
    for i in PINS:
        source=importlib.import_module(f's{i}_source')
        truth=json.loads(path(i,'truth.json').read_text())
        with np.load(path(i,'predictions.npz'),allow_pickle=False) as z:
            flat,p,groups=z['g'],z['ptr'],z['groups']
        with np.load(local(i),allow_pickle=False) as z:
            vals,w,coord,b=z['values'],z['ptr'],z['coord'],z['cp']
        old={}
        for row in table(path(i,'records.csv')):
            for m in (('K4','V4') if i==76 else [row['mode']]):
                old[row['draw'],row['receiver'],row['case'],row['arm'],m]=row
        locations={}
        for j,g in enumerate(groups):
            q=truth[g[2,3]]
            locations[q['draw'],q['receiver'],q['case']]=j
        labels={}
        for d,r in itertools.product(range(24),range(2)):
            times,pars,_,_,_,ids=source.parameters(d,r)
            labels[d,r]=pars[2],ids
            v=truth[groups[locations[d,r,'Match'],0,0]]
            assert np.array_equal(v['samples'],times) and np.array_equal(v['identity'],ids) and np.array_equal(v['labels'],pars[1])
        for d,c,a,m in itertools.product(range(24),('Rank','Match','Flat','Burst','Noise'),'HJDKBUT',('K4','V4')):
            rr=[]
            avail=0
            for r in (0,1):
                j=locations[d,r,c]
                pos=14*j+2*source.ARMS.index(a)+int(m=='V4')
                avail+=int(p[pos+1]>p[pos])
                prior=old[d,r,c,a,m]
                ok=prior['valid'+(m if i==76 else '')] and b[pos+1]-b[pos]==30
                if ok:
                    u=coord[b[pos]:b[pos+1]]
                    g=flat[p[pos]:p[pos+1]].reshape(30,30)
                    y,ids=labels[d,r]
                    rr.append(recheck(g,y,ids,vals[w[pos]:w[pos+1]],u))
                    matrices+=1
            for h in ('axis','full'):
                q=record[i,a,m,h,c,d]
                assert q['available']==avail and q['complete']==int(len(rr)==2)
                if len(rr)==2:
                    test=pair(rr[0][h],rr[1][h])
                    assert all(test[k]==q[k] for k in test),(i,d,c,a,m,h)
                else:
                    assert all(q[k]==-3 for k in ('mixed','pure','ties','resolved','compatible'))
                checked+=1
        print('Verified panel',i,matrices,'CPU',round(time.process_time()-t,3),flush=True)
    for z in summary:
        i,a,m,h=[z[k] for k in ('panel','arm','mode','method')]
        def values(c,method=h):
            return [record[i,a,m,method,c,d] for d in range(24)]
        assert z['NoiseAvailable']==sum(v['available'] for v in values('Noise'))
        for c in ('Rank','Match','Flat','Burst'):
            group=[v for v in values(c) if v['complete']]
            assert z[c+'Complete']==len(group) and z[c+'Ordered']==sum(v['ordered'] for v in group)
            for k in ('total','mixed','pure','ties','resolved','compatible','agree'):
                assert z[c+'_'+k]==(statistics.median(v[k] for v in group) if group else None)
        for outcome,stat in [('gain','total'),('repeatGain','agree')]:
            diffs=[x[stat]-y[stat] for x,y,q in zip(values('Rank'),values('Rank','axis'),values('Match')) if x['complete'] and q['complete']]
            assert z['common']==len(diffs)
            assert z[outcome+'Negative']==sum(x<0 for x in diffs) and z[outcome+'Positive']==sum(x>0 for x in diffs)
    assert checked==13440
    print('PASS all rows, decisions, quartets, factored matrices',matrices,'CPU',round(time.process_time()-t,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()
