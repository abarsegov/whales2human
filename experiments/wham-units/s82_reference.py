"""S82 archived S80. Independent check of all common-support local answers, tables and gates."""
from pathlib import Path
import sys,csv,json,time,itertools,statistics
from functools import lru_cache
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s81_reference_middle import farthest,quartets
from s81_reference import middles,TRIPLES
from s80_source import ARMS,CASES,sha,parameters
from s82_lock import verify_lock
MODES=('K4','V4')
GRAD=('Rank','Reverse','RPhase','RBack')
NULL=('Match','Phase','Back','Flat','Burst')
SHAPE=('axisResolved','axisCompatible','resolved','compatible','axisTies','ties')
OTHER=('total','mixed','pure','opposite','unresolved')
keys=('arm','mode','draw','case','receiver')


def table(n,size,columns):
    with (ROOT/(('s80-' if n in ('records','pairs','scenes') else 's82-')+n+'.csv')).open(newline='') as f:
        q=list(csv.DictReader(f))
    assert len(q)==size
    rows={tuple(v[k] if k in ('arm','mode','case') else int(v[k]) for k in keys[:columns]):v for v in q}
    assert len(rows)==size
    return rows


def get(n):
    return json.loads((ROOT/(('s82-' if n.startswith('geometry') else 's80-')+n+'.json')).read_text())


def check(obs,expected):
    for k,v in expected.items():
        if v is None:
            assert obs[k] is None
        else:
            assert float(obs[k])==v,(k,obs[k],v)


def median(a):
    return statistics.median(a) if a else None


# For sorted positions i<j<k, colex rank kC3+jC2+i indexes all triples bijectively.
def canonical(x,ids):
    if x is None:
        return None
    i,j,k=np.sort(ids[TRIPLES],axis=1).T.astype(np.int64)
    ix=k*(k-1)*(k-2)//6+j*(j-1)//2+i
    z=np.empty(4060,np.int64)
    z[ix]=np.where(x<0,-1,ids[x])
    return z


@lru_cache(maxsize=60)
def target(d,r,reverse):
    y=parameters(d,r)[1][2]
    x=np.sign(y)-y
    s=y[TRIPLES]
    mix=(s.min(axis=1)<0)&(s.max(axis=1)>0)
    return (middles(x),middles(y),mix) if reverse else (middles(y),middles(x),mix)


def main():
    start=time.process_time()
    verify_lock()
    book=get('geometry-ledger')
    assert book['bound']==sha(ROOT/'s82-bound.json') and book['axis']==sha(ROOT/'s80-ledger.json')
    for f in (book,get('ledger')):
        assert all(sha(ROOT/name)==h for name,h in f['files'].items())
    assert sha(ROOT/'s80-truth.json')==get('seal')['truth']
    truth=get('truth')
    s=get('geometry')
    axis=get('results')
    old=table('records',8064,5)
    base=table('pairs',336,3)
    line=table('scenes',4032,4)
    rec=table('individual',8064,5)
    paired=table('comparison',4032,4)
    differences=table('contrasts',336,3)
    with np.load(ROOT/'s80-predictions.npz',allow_pickle=False) as z:
        groups,g,p,cp,coords=(z[k] for k in ('groups','g','ptr','candidate_ptr','coord'))
    with np.load(ROOT/'s82-local80.npz',allow_pickle=False) as z:
        q,x=z['ptr'],z['values']
    assert len(q)==8065 and q[0]==0 and q[-1]==len(x)
    locations={}
    for i,group in enumerate(groups):
        m=truth[group[0,0]]
        locations[m['draw'],m['case'],m['receiver']]=i,np.array(m['identity'],dtype=int)
    assert len(locations)==576
    verified=0
    claims={}
    for j,a in enumerate(ARMS):
        for u,mode in enumerate(MODES):
            cases={c:[] for c in CASES}
            draws=[]
            ref=[]
            for d in range(24):
                k=a,mode,d
                alt={}
                count={}
                for c in CASES:
                    ids=[]
                    rr=[]
                    for r in range(2):
                        h=(*k,c,r)
                        i,identity=locations[d,c,r]
                        ix=(7*i+j)*2+u
                        active=int(old[h]['complete'])
                        v=dict(complete=active,ordered=0,**dict.fromkeys(SHAPE+OTHER,-1))
                        z=None
                        if active:
                            verified+=1
                            G=g[p[ix]:p[ix+1]].reshape(30,30)
                            z=farthest(G)
                            assert np.array_equal(z,x[q[ix]:q[ix+1]]),h
                            y=middles(coords[cp[ix]:cp[ix+1]])
                            v['resolved'],v['compatible']=quartets(z)
                            v['axisResolved'],v['axisCompatible']=quartets(y)
                            v['ties'],v['axisTies']=int(sum(z<0)),int(sum(y<0))
                            if c!='Swap':
                                target1,target2,mix=target(d,r,c=='Reverse')
                                hit=z==target1
                                same=int(np.count_nonzero(hit&~mix))
                                diff=int(np.count_nonzero(hit&mix))
                                v.update(ordered=int(same>=455 and diff>=1969),total=same+diff,pure=same,
                                         mixed=diff,opposite=int(np.count_nonzero((z==target2)&mix)),unresolved=v['ties'])
                                if c in ('Rank','Reverse'):
                                    count[c,r]=(hit,mix)
                        ids.append(canonical(z,identity))
                        check(rec[h],v)
                        rr.append(v)
                    b={name:min(t[name] for t in rr) for name in ('ordered','complete')}
                    for key in OTHER+SHAPE:
                        b[key]=sum(t[key] for t in rr)/2 if rr[0][key]>=0 and rr[1][key]>=0 else -3.
                    b['agree']=int(np.count_nonzero((ids[0]==ids[1])&(ids[1]!=-1))) if b['complete'] else -1
                    check(paired[(*k,c)],b)
                    alt[c]=b
                    cases[c].append(b)
                original=base[k]
                ready=all(alt[c]['complete'] for c in GRAD+('Match',))
                diff=alt['Rank']['agree']-alt['Match']['agree'] if alt['Rank']['complete'] and alt['Match']['complete'] else -5000
                direct=ready and diff>405 and all(2*alt[c]['agree']>=4060 for c in GRAD)
                local=all(alt[c]['ordered'] for c in GRAD)
                row=dict(directComplete=int(ready),diff=diff,direct=int(direct),order=int(local),
                         both=int(direct and local),joint=int(original['joint']))
                for name,c in zip(('reverse','phase','back'),GRAD[1:]):
                    row[name]=int(alt['Rank']['ordered'] and alt[c]['ordered'])
                changed=stable=-1.
                if len(count)==4:
                    changed=stable=0.
                    for r in range(2):
                        hit,mix=count['Rank',r]
                        ok=hit&count['Reverse',r][0]
                        changed+=np.count_nonzero(ok&mix)/2
                        stable+=np.count_nonzero(ok&~mix)/2
                row.update(changed=changed,stable=stable)
                check(differences[k],{'axis_'+n:float(original[n]) for n in row})
                gain=repeat=-5000.
                if ready:
                    gain=sum(alt[c]['total']-float(line[(*k,c)]['total']) for c in GRAD)*.25
                    repeat=sum(alt[c]['agree']-int(line[(*k,c)]['agree']) for c in GRAD)*.25
                row.update(gain=gain,repeatGain=repeat,margin=int(direct and local and min(gain,repeat)*20>=4060))
                check(differences[k],row)
                draws.append(row)
                if ready:
                    ref.append(row)
            totals=s['totals'][a][mode]
            for c,entries in cases.items():
                for name in entries[0]:
                    seq=[e[name] for e in entries if e[name]>=0]
                    check(totals[c],{name:sum(seq) if name in ('ordered','complete') else median(seq)})
            cross=s['cross'][a][mode]
            for name in ('directComplete','both','reverse','phase','back','order','direct','joint'):
                check(cross,{name:sum(r[name] for r in draws)})
            for name in ('calibration','geometry','old'):
                assert cross[name]==axis['cross'][a][mode][name]
            for name in ('diff','changed','stable'):
                seq=[r[name] for r in draws if r[name]>(-5000 if name=='diff' else -1)]
                check(cross,{name+'Full':len(seq),name+'Median':median(seq)})
            t=dict(n=len(ref),margin=sum(r['margin'] for r in draws))
            for name in ('gain','repeatGain'):
                seq=[r[name] for r in ref]
                t.update({name:median(seq),name+'Negative':sum(v<0 for v in seq),name+'Positive':sum(v>0 for v in seq)})
            check(s['paired'][a][mode],t)
            if mode=='V4':
                def qualifies(v):
                    g=v['cross'][a][mode]
                    b=v['totals'][a][mode]
                    return g['both']>=20 and all(b[c]['ordered']<2 and b[c]['complete']>=20 for c in NULL)
                claims[a]=(qualifies(s),qualifies(axis),t['margin']>=20)
    ctrl=axis['gates']['control'] and all(claims['U'][:2])
    expected=dict(control=ctrl)
    for a in ('H','D'):
        full,projection,wins=claims[a]
        expected[a]=dict(full=ctrl and full,axis=ctrl and projection,loss=ctrl and full and not projection and wins)
    expected['shared']={k:expected['H'][k] and expected['D'][k] for k in expected['D']}
    assert s['decision']==expected
    print('PASS 8064 records, 4032 comparisons, 336 contrasts, factored matrices',verified,
          'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()
