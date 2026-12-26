"""S39. Post-lock crossover verification and paired draw counts. No model selection."""
from pathlib import Path
from hashlib import sha256
import sys, csv, json, time
from collections import Counter
import numpy as np
from threadpoolctl import threadpool_limits
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from s39_check import CASES, ARMS, VIEWS, DEN, verify, read, select, tables, close, score_groups
from s39_score import groups
from s39_replay import source

KEY = ('draw', 'case', 'arm', 'view')
PATHS = dict(HH=(0,0), HP=(0,3), PH=(3,0), PP=(3,3))
TOL = 1536 * 16000
POS = CASES[:4]


def load(tag, fields=KEY):
    return read('s39-'+tag+'.csv', fields)


def meta(tag):
    return json.loads((ROOT/('s39-'+tag+'.json')).read_text())


def write(tag, rows):
    path = ROOT/('s39-'+tag+'.csv')
    if not path.exists():
        with path.open('x',encoding='utf8',newline='') as stream:
            writer=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)
    with path.open(encoding='utf8',newline='') as stream:
        assert list(csv.DictReader(stream))==[{k:str(v) for k,v in row.items()} for row in rows]


def integrity():
    def digest(name):
        return sha256((ROOT/name).read_bytes()).hexdigest()
    ledger=meta('ledger')
    for name,h in ledger['outputs'].items():
        assert digest(name)==h
    assert digest('s39-forecast-lock.json')==ledger['forecast_lock']
    assert digest('s39-proposed.json')==meta('forecast-lock')['proposal_lock']
    for tag in ('cross','proposals'):
        assert digest('s39-'+tag+'.csv')==meta('proposed')[tag]
    assert digest('s39-lock.json')==meta('proposed')['lock']
    assert digest('s39-tracks.npz')==meta('lock')['predictions']


def compare(a,b):
    return dict(both=len(a&b),lost=len(a-b),gained=len(b-a),neither=24-len(a|b),
                net=len(b)-len(a),lost_draws=' '.join(map(str,sorted(a-b))),
                gained_draws=' '.join(map(str,sorted(b-a))))


def handoff():
    audit=load('handoff',('arm','case'))
    assert set(audit)=={(a,c) for a in ARMS for c in CASES}
    data=[load(tag+'results') for tag in ('original-','')]
    sums=[load(tag+'summary',('arm','case')) for tag in ('original-','')]
    assert len(data[0])==len(data[1])==4080
    assert set(data[0])==set(data[1])
    for key,row in data[1].items():
        old=data[0][key]
        assert row['N']==old['N'] and row['prefix_fit']==old['prefix_fit']
        if row['drop']=='0':
            assert row==old
        else:
            assert row['drop']=='1' and int(row['bridge'])+1==int(old['bridge'])
    out=[]
    for arm in ARMS:
        for case in CASES:
            h=audit[arm,case]
            positive=case in POS
            flag='detected' if positive else 'transfer'
            fn=all if positive else any
            summed=('all_' if positive else 'any_')+flag
            def rows(panel,d):
                return [panel[str(d),case,arm,v] for v in VIEWS]
            hits=[]
            for panel,summary in zip(data,sums):
                hits.append({d for d in range(24) if fn(int(z[flag]) for z in rows(panel,d))})
                assert len(hits[-1])==int(summary[arm,case][summed])
            drops={d for d in range(24) if any(int(z['drop']) for z in rows(data[1],d))}
            assert drops==set(map(int,h['removed_draws'].split()))
            assert (hits[0]^hits[1])<=drops
            assert sum(int(z['drop']) for d in range(24) for z in rows(data[1],d))==int(h['removed'])
            out.append(dict(arm=arm,case=case,criterion=summed,original=len(hits[0]),guarded=len(hits[1]),
                            **compare(*hits)))
    write('paired',out)
    h=[r for r in out if r['arm']=='H-G']
    found={int(d) for c in POS for d in audit['H-G',c]['same_draws'].split()}
    bad=sum(int(audit['H-G',c][k]) for c in CASES
            for k in ('removed_distinct','removed_unassigned','missed_same'))
    clean=bad==0 and sum(r['lost'] for r in h[:4])==0 and sum(r['gained'] for r in h[4:])==0
    improved=any(r['gained'] for r in h[:4])
    verdict='inconclusive exposure' if len(found)<3 else ('pass' if clean and improved else 'fail')
    print('H-G handoff',verdict,'positive draw IDs',sorted(found),'edge errors',bad)


def counts(stamps,signs,tgt,magnitude):
    ref,truth,_,_=tgt
    match=np.abs(stamps[:,None]-ref[None,:])<=TOL
    assert np.all(match.sum(0)<=1) and np.all(match.sum(1)<=1)
    u,y=np.where(match)
    wrong=signs[u]!=truth[y]
    out=dict(events=len(ref),peaks=len(stamps),matched=len(y),missed=len(ref)-len(y),
             extra=len(stamps)-len(u),wrong=int(wrong.sum()))
    for label,mask in [('weak',magnitude<.30),('strong',magnitude>=.30)]:
        out[label+'_events']=int(mask.sum())
        out[label+'_matched']=int(mask[y].sum())
        out[label+'_missed']=int(mask.sum()-mask[y].sum())
        out[label+'_wrong']=int(wrong[mask[y]].sum())
    for k in ('events','matched','missed','wrong'):
        assert out[k]==out['weak_'+k]+out['strong_'+k]
    return out


def diagnostic():
    cross=load('cross')
    results=load('results')
    assert len(cross)==1920 and len(results)==4080
    with np.load(ROOT/'s39-tracks.npz',allow_pickle=False) as z:
        pred,keep,ticks=z['pred'],z['keep'].astype(bool),z['ticks']
        ix={(str(d),c,v):i for i,(d,c,v) in enumerate(zip(z['draw'],z['case'],z['view']))}
        assert tuple(z['arms'])==ARMS and len(ix)==960
    counter=tables(int(keep.sum(axis=2).max()))
    for (d,c,label,v),r in sorted(cross.items(),key=lambda t:int(t[1]['L'])):
        assert label in ('HP','PH')
        i=ix[d,c,v]
        p,m=PATHS[label]
        ss=tuple(1 if pred[i,m,j,1]>=0 else -1 for j in np.flatnonzero(keep[i,p]))
        _,(method,k,a,q,n,e,b,call,paths,nums)=select(ss,counter)
        verify(r,L=len(ss),k=k,a=a,q=q,n=n,e=e,rule=method,call=call,counts=nums,paths=paths,window='Full')
        close(r['b'],b)
    print('PASS 1920 crossed choices including exact conditional counts')
    good={}
    totals={}
    views=[]
    for j in range(24):
        d=str(j)
        centers,starts,ori,marks=source(j)
        inside=(centers>=32000)&(centers<160000)
        offset=int(np.flatnonzero(inside)[0])
        true_groups=starts[(starts>=offset)&(starts+2<offset+int(inside.sum()))]-offset
        for c in POS:
            magnitude=np.abs(marks[c][inside])
            tgt=centers[inside]*DEN,np.sign(marks[c][inside]).astype(int),true_groups,ori
            for label,(p,m) in PATHS.items():
                for v in VIEWS:
                    i=ix[d,c,v]
                    f=keep[i,p]
                    ts=ticks[VIEWS.index(v)][f]
                    ss=np.where(pred[i,m,f,1]>=0,1,-1)
                    r=results[d,c,ARMS[p],v] if p==m else cross[d,c,label,v]
                    k,a,q=[int(r[t]) for t in ('k','a','q')]
                    n,f1=score_groups(ts,tgt,k,a,0)
                    assert (n,f1)==groups(ts,tgt,k,a)
                    fit=int(f1>=.90 and q==ori)
                    if p==m:
                        verify(r,prefix_fit=fit)
                    good[j,c,label,v]=fit
                    measurements=counts(ts,ss,tgt,magnitude)
                    totals.setdefault((c,label),Counter()).update(measurements)
                    views.append(dict(draw=j,case=c,path=label,view=v,k=k,a=a,q=q,
                                      group_f1=f1,prefix_fit=fit,**measurements))
    assert len(good)==1536
    write('prefix-views',views)
    summary=[]
    pairs=[]
    for c in POS:
        by={}
        for label in PATHS:
            hits={d for d in range(24) if all(good[d,c,label,v] for v in VIEWS)}
            by[label]=hits
            views=sum(good[d,c,label,v] for d in range(24) for v in VIEWS)
            summary.append(dict(case=c,path=label,correct_draws=len(hits),correct_views=views,
                                **totals[c,label]))
        for a,b in [('HH','HP'),('HH','PH'),('PH','PP'),('HP','PP')]:
            pairs.append(dict(case=c,before=a,after=b,**compare(by[a],by[b])))
    write('prefix-summary',summary)
    write('prefix-pairs',pairs)
    scores={(r['case'],r['path']):r['correct_draws'] for r in summary}
    delta=[scores[c,'HP']-scores[c,'PH'] for c in POS[1:]]
    print('HP minus PH by varying case',delta,'sign' if min(delta)>0 else 'peak' if max(delta)<0 else 'mixed or tied')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    t0=time.process_time()
    with threadpool_limits(limits=1):
        integrity()
        handoff()
        diagnostic()
    print('CPU',round(time.process_time()-t0,3))
