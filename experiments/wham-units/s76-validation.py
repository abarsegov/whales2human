"""Exercise S76 replay on engineering draw 24 and artificial features only."""
from pathlib import Path
import runpy,sys
import numpy as np
from threadpoolctl import threadpool_limits
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
from s76_predict import split,combine,gap_fraction
p=runpy.run_path(str(root/'s76-score6.py'))
scene,measure,summarize=[p[n] for n in ('scene','measure','summarize')]
original=(root/'s76_score.py').read_text()
assert original.count('assert all(len(w)==4 for w in by_draw)')==1
assert original.replace('len(w)==4 for w in by_draw','len(w)==len(CASES) for w in by_draw')==(root/'s76-score6.py').read_text()
from s76_source import DEN,ARMS,CASES,render,parameters
r=runpy.run_path(str(root/'s76-replay.py'))


def main():
    w,info,_=render(24)
    output=[]
    all_rows=[]
    locked={}
    groups={(a,c):[] for a in ARMS for c in CASES}
    g=np.random.default_rng(100076)
    for case,c in enumerate(CASES):
        values=[]
        for receiver in (0,1):
            meta=info[receiver][case+1]
            t=np.asarray(meta['samples'],dtype=np.int64)*DEN
            q=r['target'](24,receiver,c,info)
            if c=='Rank':
                assert np.allclose(q,parameters(24,receiver)[1][2])
            y=g.normal(size=(len(t),8))
            if c in ('X','Match','Rank'):
                y[:,0]+=q*10.
            tracks=[(t,y+g.normal(size=y.shape)*.05) for i in range(12)]
            flags,en,gs=combine(tracks)
            labels=[split(g) for g in gs]
            z=dict(groups=np.arange(12).reshape(1,3,4),ready=np.array(flags).reshape(1,1,4),
                   counts=np.full((1,1,3,4),len(t)),energy=np.array(en).reshape(1,1,3),
                   g=np.concatenate([v.ravel() if v is not None else np.empty(0) for v in gs]),
                   ptr=np.r_[0,np.cumsum([v.size if v is not None else 0 for v in gs])],
                   cuts=np.r_[0,np.cumsum(list(map(len,labels)))],calls=np.concatenate(labels),
                   gaps=np.array(list(map(gap_fraction,gs))))
            record=measure(24,c,receiver,0,0,[meta],[{'H':t}]*12,z)
            row=r['audit_group'](z,0,0,tracks,meta['samples'],c,q)
            r['compare_fields'](row,record)
            values.append(record)
        pair=scene(24,c,'H',values)
        alt=r['aggregate'](values)
        for arm in ARMS:
            for d in range(24):
                output.append(dict(pair,arm=arm,draw=d))
                groups[arm,c].append(alt)
                for v in values:
                    all_rows.append(dict(v,arm=arm,draw=d))
                    locked[d,arm,c,v['receiver']]=v
    results=summarize(output,all_rows)
    r['audit_totals'](groups,results,locked)
    assert not results['gates']['control']
    print('PASS six cases on excluded draw 24, dummy feature matrices, decisions, contrasts and veto')


if __name__=='__main__':
    with threadpool_limits(limits=1):
        main()
