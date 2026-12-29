"""S82. Engineering witnesses using artificial matrices only."""
from pathlib import Path
import sys
import numpy as np
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s82_lock import answer
from s82_panels import parameters,assess,paired,summaries,middle
from s82_verify import recheck,pair
from s82_panelcheck import check,standins,selftest
from s82_intervention import score_one
from s80_source import parameters as reference


def main():
    selftest()
    rng=np.random.default_rng(8182)
    for i in (76,78,79,80):
        raw=[]
        for r in range(2):
            t,ids,y=parameters(i,24,r)
            if i==80:
                target=reference(24,r)
                assert np.array_equal(target[0],t) and np.array_equal(target[1][2],y)
            for example in (y[:,None],rng.normal(size=(30,7)),np.sign(y)[:,None]):
                f=example-example.mean(axis=0)
                g=f@f.T
                g/=np.linalg.norm(g)
                z=answer(g.ravel(),[0,0,900])
                assert z['ptr'].tolist()==[0,0,4060]
                x,u=z['values'],z['coord']
                other=recheck(g,y,ids,x,u)
                observations=[]
                for k,v in [('axis',middle(u)),('full',x)]:
                    p=assess(v,ids,y)
                    assert all(p[n]==other[k][n] for n in p if n!='canon')
                    assert paired([p,p])['agree']==pair(other[k],other[k])['agree']
                    assert paired([p,None])['agree']==-1
                    observations.append(p)
                item=dict(case='Rank',complete=1)
                score_one(item,x,middle(u),ids,y)
                assert item['mixed']==observations[1]['mixed']
                if np.unique(example).size==30:
                    raw.append(observations[1])
                if np.unique(example).size==2:
                    assert np.all(x==-1) and paired([observations[1]]*2)['agree']==0
        assert paired(raw)['agree']==4060 and paired(raw)['ordered']==1
    test=standins()
    for v in test:
        v.update(mixed=1000,pure=100,ties=0,resolved=27405,compatible=27405)
    summary,decisions=summaries(test)
    assert check(test,summary,decisions) and decisions['shared']['loss']
    print('PASS S82 witnesses including sparse coverage, tied distances, chronology and joint gain')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()
