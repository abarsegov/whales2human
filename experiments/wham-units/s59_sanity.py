"""Exercise both implementations on the single engineering draw. No data files."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s59_source import render,crop,VIEWS,CASES
from s59_broadband import controls,DEN
from s59_predict import summarize,infer
from s59_score import evaluate,summarize_panel
from s59_verify import recount,summary,compare_scenes
from s59_peaks import grid,scene_metrics
from threadpoolctl import threadpool_limits


def main():
    w,info,_=render(24)
    fake=[]
    for c,v in np.ndindex(9,4):
        t=grid(VIEWS[v])
        e,b=controls(crop(w,c,v),t,(16000,9000)[v//2])
        h=np.zeros(459)
        for k in info[c]['samples']:
            h[np.argmin(abs(t-k*DEN))]=5.
        fake.append({a:summarize(z) for a,z in infer(np.stack([h,e]),t,b).items()})
    truth,props=[],[]
    for d in range(24):
        for j,dd in enumerate(fake):
            c,v=divmod(j,4)
            i=len(truth)
            truth.append(dict(row=i,draw=d,case=CASES[c],view=VIEWS[v],**info[c]))
            for arm,z in dd.items():
                props.append(dict(row=i,arm=arm,**z))
    rows,scenes,intervals=evaluate(truth,props,range(24))
    assert (len(rows),len(scenes),len(intervals))==(4536,144,120)
    totals=summarize_panel(scenes,intervals)
    check=recount(truth,props)
    compare_scenes([{k:str(v) for k,v in q.items()} for q in scenes],check)
    r=summary(check)
    assert r['totals']==totals['totals'] and r['p']==totals['p']
    pp={(p['row'],p['arm']):p['times'] for p in props}
    for q in intervals:
        start=q['draw']*36
        group=truth[start:start+36]
        z=scene_metrics(group,{i:pp[i,q['arm']] for i in range(start,start+36)})
        assert z==tuple(q[k] for k in ('complete','quiet','n','error'))
    print('PASS fabricated complete decision paths, engineering draw 24 only')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()
