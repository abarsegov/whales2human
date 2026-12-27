"""Manufactured pipeline test. No study inputs or outputs."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s55_source import render,DEN,CASES,VIEWS
from s55_predict import detect
from s55_score import evaluate
from s55_count import expected_score,expected_draw
from s55_order import audit_record


def main():
    _,info,_=render(24)
    truth=[]
    pred=[]
    clocks=[]
    for d in range(24):
        for c,v in np.ndindex(8,4):
            row=len(truth)
            q=dict(row=row,draw=d,case=CASES[c],view=VIEWS[v],**info[c])
            truth.append(q)
            t=(16000-7000*(v//2))*DEN+np.arange(768,575*1536,1536,dtype=np.int64)*16000
            t=t[(t>=32000*DEN)&(t<160000*DEN)][-459:]
            clocks.append(t)
            for arm in ('H','A'):
                x=np.zeros(459)
                for a in q['samples']:
                    x[np.argmin(abs(t-a*DEN))]=5.
                w=dict(row=row,arm=arm,**detect(x,t))
                assert not audit_record(w,t,'demo')
                pred.append(w)
    ticks=np.asarray(clocks)
    g,rows,oracle=evaluate(truth,pred,ticks)
    assert [len(w) for w in rows.values()]==[4608,144,216,576,72,216]
    tr=dict(enumerate(truth))
    calls={(q['row'],q['arm']):q for q in pred}
    totals={}
    for w in rows['scores']:
        i,a,r=w['row'],w['arm'],w['rule']
        assert w==expected_score(tr[i],calls[i,a],ticks,r)
        totals[i,a,r]=w
    for w in rows['draws']:
        assert w==expected_draw(w['draw'],w['arm'],w['rule'],tr,calls,totals)
    assert len(oracle)==192
    print('PASS full fabricated pipeline, draw 24 only')


if __name__=='__main__':
    main()
