"""S62 technical draw only. Verify the whole decision path before collection."""
import sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s62_source import render,parameters,DEN,CASES,VIEWS,ARMS
from s62_predict import infer,restrict
from s62_score import grade,evaluate_scene,compare,SELECT
from s62_replay import check_pair,check_track


def main():
    draw=24
    _,info,_=render(draw)
    samples,z,_,_,_,p=parameters(draw)
    index={}
    rec={}
    for c,k in enumerate(CASES):
        for v,view in enumerate(VIEWS):
            i=c*4+v
            t=dict(draw=draw,row=i,case=k,view=view,**info[c])
            for a in ARMS:
                times=np.asarray(t['samples'],dtype=np.int64)*DEN
                values=z[c] if len(times) else np.array([])
                if a=='T':
                    values=np.zeros_like(values)
                if a=='D' and c==3 and v==1:
                    times=times[:-1]
                    values=values[:-1]
                prediction=restrict(infer(i,a,times,np.outer(values,values)))
                index[i,a]=prediction
                record=grade(t,prediction)
                rec[draw,a,k,view]=record
                check_track(t,prediction,record)
    scenes,orders=evaluate_scene(draw,rec,index,z,p)
    assert len(scenes)==4 and len(orders)==33
    for w in orders:
        if w['mode']=='exact':
            check_pair(w,[z[j].tolist() for j in (3,4,1,2)],True)
            continue
        a,v=w['arm'],w['view']
        results=[rec[draw,a,k,v] for k in SELECT]
        axes=[index[item['row'],a]['axis'] for item in results]
        if w['mode']=='stored':
            for j in (0,2):
                axes[j+1]=[axes[j][i] for i in p] if results[j]['complete'] else []
        check_pair(w,axes,all(x['complete'] for x in results))
    assert not scenes[1]['live_complete'] and not scenes[1]['stored_complete']
    for delta in (-1,0,1):
        value=compare(draw,'H','A','live',True,[(75,100),(65+delta,100),(1,2),(1,2)])
        assert value['passed']==int(delta<=0)
    print('PASS fabricated scene accounting and exact inequalities on engineering draw 24')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    main()
