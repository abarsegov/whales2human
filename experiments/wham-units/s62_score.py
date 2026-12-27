"""S62. Conditional order evidence, stored-coordinate controls and strict recovery."""
import sys,time,csv,json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s62_source import parameters,ARMS,CASES,VIEWS,DEN,sha
from s62_predict import SEAL,LOCK,PRED,evaluate
from s62_order_check import matched
TRUTH=ROOT/'s62-truth.json'
LEDGER=ROOT/'s62-ledger.json'
SELECT=('Sat','Move','Bits','Twin')
TESTS=tuple(x for x in CASES if x!='Move')


def grade(q,w):
    t=np.array(w['times'],np.int64)
    s=np.array(q['samples'],np.int64)*DEN
    complete=int(len(t)==len(s) and np.all(abs(t-s)<=560*DEN))
    correct=-1
    raw=w['call']
    guard=w['kept']
    if q['case'] in CASES[:3]:
        if complete and len(w['labels'])==30:
            correct=int((30+abs(np.dot(q['labels'],w['labels'])))//2)
        ok=int(raw and correct>=26)
        final=int(guard and correct>=26)
    elif q['case']=='Move':
        ok=final=-1
    else:
        ok=1-raw
        final=1-guard
    return dict(row=q['row'],draw=q['draw'],case=q['case'],view=q['view'],arm=w['arm'],
                complete=complete,peaks=len(t),correct=correct,raw=raw,kept=guard,ok=ok,final=final,
                num=w['num'],den=w['den'])


def compare(d,arm,view,mode,complete,ratios):
    valid=bool(complete and all(y>0 for x,y in ratios))
    points=[x/y if y else -1. for x,y in ratios]
    flag=0
    if valid:
        (s,a),(m,b),(h,c),(t,e)=ratios
        first=s*b-m*a
        other=h*e-t*c
        flag=int(4*s>=3*a and 10*first>=a*b and 10*(first*c*e-other*a*b)>=a*b*c*e)
    assert flag==int(complete and matched(*ratios))
    return dict(draw=d,arm=arm,view=view,mode=mode,complete=int(complete),valid=int(valid),
                sat=points[0],move=points[1],bits=points[2],twin=points[3],passed=flag)


def evaluate_scene(d,rec,pred,z,perm):
    orders=[]
    exact=compare(d,'Z','-','exact',True,[evaluate(z[CASES.index(k)]) for k in SELECT])
    orders.append(exact)
    scenes=[]
    for a in ARMS:
        g={(c,v):rec[d,a,c,v] for c in CASES for v in VIEWS}
        out=dict(draw=d,arm=a)
        for mode in ('live','stored'):
            cells=[]
            for v in VIEWS:
                r=[g[c,v] for c in SELECT]
                if mode=='live':
                    complete=all(q['complete'] for q in r)
                    ratios=[(q['num'],q['den']) for q in r]
                else:
                    complete=all(r[i]['complete'] for i in (0,2))
                    ratios=[]
                    for i in (0,2):
                        q=r[i]
                        vals=np.array(pred[q['row'],a]['axis'],float)
                        ratios.extend([(q['num'],q['den']),evaluate(vals[perm]) if q['complete'] else (0,0)])
                cells.append(compare(d,a,v,mode,complete,ratios))
            orders.extend(cells)
            for key in ('complete','valid','passed'):
                out[mode+'_'+key]=int(all(w[key] for w in cells))
        for label,col in (('base','ok'),('new','final')):
            ids={c:int(all(g[c,v][col] for v in VIEWS)) for c in TESTS}
            out.update({label+'_'+c.lower():ids[c] for c in TESTS})
            out[label+'_recovery']=int(all(ids[c] for c in CASES[:3]))
            out[label+'_strict']=int(all(ids.values()))
        out['quiet']=int(not any(g['Noise',v]['peaks'] for v in VIEWS))
        out['lost']=int(out['base_recovery'] and not out['new_recovery'])
        out['gains']=int(out['new_strict'] and not out['base_strict'])
        out['losses']=int(out['base_strict'] and not out['new_strict'])
        scenes.append(out)
    return scenes,orders


def summary(scenes,orders):
    totals={}
    for a in ARMS:
        group=[r for r in scenes if r['arm']==a]
        assert len(group)==24
        totals[a]={k:sum(w[k] for w in group) for k in group[0] if k not in ('draw','arm')}
    exact=sum(x['passed'] for x in orders if x['mode']=='exact')
    z=totals['H']
    gates=dict(matched=z['live_passed']>=20,interval=totals['T']['live_passed']<=1,
               exact=exact>=20,positive=z['new_recovery']>=20,strict=z['new_strict']>=20,
               quiet=z['quiet']>=20,no_loss=z['lost']==0)
    return dict(totals=totals,exact=exact,gates=gates,order=gates['matched'] and gates['interval'],
                passed=all(gates.values()))


def main(check):
    start=time.process_time()
    assert json.loads(LOCK.read_text())==dict(seal=sha(SEAL),predictions=sha(PRED))
    assert sha(TRUTH)==json.loads(SEAL.read_text())['truth']
    truth=json.loads(TRUTH.read_text())
    pred=json.loads(PRED.read_text())
    assert len(truth)==864 and len(pred)==3456
    index,records={},{}
    for w in pred:
        q=truth[w['row']]
        assert q['row']==w['row']
        index[q['row'],w['arm']]=w
        records[q['draw'],w['arm'],q['case'],q['view']]=grade(q,w)
    assert len(index)==len(records)==3456
    scenes=[]
    orders=[]
    for d in range(24):
        _,z,_,_,_,p=parameters(d)
        ss,oo=evaluate_scene(d,records,index,z,p)
        scenes.extend(ss)
        orders.extend(oo)
    assert len(scenes)==96 and len(orders)==792
    result=summary(scenes,orders)

    filenames={}
    for name,values in [('records',list(records.values())),('orders',orders),('scenes',scenes)]:
        path=ROOT/('s62-'+name+'.csv')
        if check:
            with path.open(newline='') as f:
                assert list(csv.DictReader(f))==[{k:str(v) for k,v in w.items()} for w in values]
        else:
            with path.open('x',newline='') as f:
                writer=csv.DictWriter(f,list(values[0]),lineterminator='\n')
                writer.writeheader()
                writer.writerows(values)
        filenames[path.name]=sha(path)
    path=ROOT/'s62-results.json'
    if check:
        assert result==json.loads(path.read_text())
    else:
        with path.open('x') as f:
            json.dump(result,f,indent=2,allow_nan=False)
    filenames[path.name]=sha(path)
    ledger=dict(lock=sha(LOCK),files=filenames)
    if check:
        assert ledger==json.loads(LEDGER.read_text())
    else:
        with LEDGER.open('x') as f:
            json.dump(ledger,f,indent=2)
    print('PASS S62 conditional order and structural decisions',sha(LEDGER),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    assert sys.argv[1:] in ([],['--check'])
    main(bool(sys.argv[1:]))
