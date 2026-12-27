"""S51 descriptive localization after scoring. No new decision or fitting."""
from pathlib import Path
import sys,csv,json
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s51_upstream import windows,output
from s51_source import positions
from s51_score import load,DATA
from threadpoolctl import threadpool_limits


def main():
    assert __debug__
    _,ticks,targets=load()
    with np.load(DATA,allow_pickle=False) as f:
        h=f['upstream']
    with (ROOT/'s51-upstream.csv').open(newline='') as f:
        checks={(int(x['draw']),x['noise'],x['receiver'],int(x['edit'])):int(x['total'])-int(x['same'])
                for x in csv.DictReader(f) if x['region']=='Fifth' and x['state']=='Local'}
    assert len(checks)==192
    table=[]
    observed=[]
    for d in range(24):
        idx=windows(ticks,targets[d])['Fifth']
        # One tick equals 1/176400 native sample in the midpoint numerators.
        dist=ticks.sum(0)[idx,None]-176400*targets[d][None,:]
        series=np.argmin(abs(dist),axis=1)
        scaled=dist[np.arange(len(idx)),series]
        assert np.all((scaled>=-3040*176400)&(scaled<=-800*176400))
        _,schedule=positions(d)
        bins=np.minimum(13,(scaled+3040*176400)//(160*176400))
        ratio=[]
        for p,v,e in np.ndindex(2,2,2):
            change=np.any(h[d,p,e,v,idx]!=h[d,p,e+6,v,idx],axis=1)
            assert change.sum()==checks[d,('Matched','Raw')[p],'BE'[v],e]
            ratio.append(change)
            for i in np.flatnonzero(change):
                offset=scaled[i]/(16*176400)
                fifth=(schedule[e,series[i],4]-targets[d,series[i]])/16
                observed.append((offset,offset-fifth))
        for j in range(14):
            hit=np.asarray(ratio)[:,bins==j]
            table.append(dict(draw=d,lo=-190+j*10,hi=-180+j*10,changed=int(hit.sum()),frames=hit.size))
    assert len(table)==336
    summary=[]
    for j in range(14):
        rows=table[j::14]
        assert len(rows)==24
        summary.append(dict(lo=rows[0]['lo'],hi=rows[0]['hi'],changed=sum(r['changed'] for r in rows),
                            frames=sum(r['frames'] for r in rows),scenes=sum(r['changed']>0 for r in rows)))
    assert sum(r['changed'] for r in summary)==len(observed)==sum(checks.values())
    output('locality',table)
    output('locality-summary',summary)
    if observed:
        a,b=np.asarray(observed).T
        stats=[len(a),a.min(),a.max(),b.min(),b.max(),int((b<0).sum())]
    else:
        stats=[0]
    print('PASS 336 descriptive time bins. Changed, time limits, limits versus fifth, before',*stats)


if __name__=='__main__':
    with threadpool_limits(limits=1):
        main()
