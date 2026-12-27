"""Exercise the complete S58 scoring path on engineering pulses only."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s58_source import schedule,CASES,VIEWS,DEN
from s58_score import evaluate,results
from s58_predict import detect,STEP
from s58_verify import grid,matches_fine
from s58_count import recount


def main():
    truth,pred,clocks=[],[],[]
    xy=schedule(24)
    for c,v in np.ndindex(5,4):
        row=len(truth)
        t=grid(VIEWS[v])
        clocks.append(t)
        native=xy[c].tolist() if c<4 else []
        truth.append(dict(row=row,draw=24,case=CASES[c],view=VIEWS[v],samples=native))
        x=np.zeros(len(t))
        for k in native:
            j=int(np.argmin(abs(t-k*DEN)))
            delta=(k*DEN-t[j])/STEP
            x[j-1:j+2]=5-(np.arange(-1,2)-delta)**2
        out=detect(x,t)
        assert all(matches_fine(x,t,i,val)[0] for i,val in zip(out['peaks'],out['fine']))
        assert out['fine']==[k*DEN for k in native]
        for a in ('H','A'):
            pred.append(dict(row=row,arm=a,**out))
    summary,detail,background=evaluate(pred,truth,np.asarray(clocks),[24])
    direct=recount(truth,pred)
    for w in summary:
        assert w==dict(draw=24,arm=w['arm'],**direct[24,w['arm']])
        assert w['complete'] and w['noise_clear'] and w['interval'] and w['fine_sum']==0
    z=results(summary,detail,background)
    assert z['H']['description']['Both']['intervals']==464
    print('PASS fabricated complete pipeline on engineering schedule')


if __name__=='__main__':
    main()
