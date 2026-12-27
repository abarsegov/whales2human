"""S61. Structural and label-dependent diagnostics after prediction lock."""
from pathlib import Path
import sys,json,csv,time
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s61_predict import load,part,center,vectors,LOCK,SEAL,PRED
from s61_source import sha,CASES,VIEWS,ARMS,DEN
TRUTH=ROOT/'s61-truth.json'
LEDGER=ROOT/'s61-ledger.json'


def score(q,p):
    t=np.array(p['times'],np.int64)
    x=np.asarray(q['samples'],np.int64)*DEN
    complete=len(t)==len(x) and np.all(abs(t-x)<=560*DEN)
    correct=-1
    if q['case'] in ('X','Y'):
        if complete and len(p['labels'])==30:
            alignment=abs(np.dot(q['labels'],p['labels']))
            correct=int((alignment+30)//2)
        ok=p['call'] and correct>=26
    else:
        ok=1-p['call']
    return dict(row=q['row'],draw=q['draw'],case=q['case'],view=q['view'],arm=p['arm'],
                complete=int(complete),correct=correct,call=p['call'],ok=int(ok))


def fraction(g,labels):
    y=np.asarray(labels,np.float64)
    assert g.shape==(30,30) and y.shape==(30,) and y.sum()==0
    a=center(g)
    trace=float(np.trace(a))
    value=0. if trace<=1e-16 else float(y@a@y)/(30*trace)
    # Cross-check with pairwise squared distances, no explicit centering.
    pairs=np.diag(g)[:,None]+np.diag(g)[None,:]-2*g
    total=pairs.sum()/60
    within=pairs[y[:,None]==y[None,:]].sum()/30
    alt=0. if total<=1e-16 else 1-within/total
    assert -1e-8<=value<=1+1e-8 and abs(alt-value)<1.e-7
    return value


def summarize(records,diagnostics,counts,draws):
    index={(r['draw'],r['arm'],r['case'],r['view']):r for r in records}
    assert len(index)==len(records)
    scenes=[]
    sensitivity=[]
    for d in draws:
        for a in ARMS:
            v={(c,k):index[d,a,c,k] for c in CASES for k in VIEWS}
            flag={c.lower():int(all(v[c,k]['ok'] for k in VIEWS)) for c in CASES}
            quiet=int(not any(counts[v['Noise',k]['row'],a] for k in VIEWS))
            scenes.append(dict(draw=d,arm=a,**flag,strict=int(all(flag.values())),
                               recovery=flag['x']*flag['y'],quiet=quiet))
            ids=[(v[c,k]['row'],a) for c in CASES[:2] for k in VIEWS]
            ok=all(diagnostics[i]['complete'] for i in ids)
            lowest=min(diagnostics[i]['fraction'] for i in ids)
            margin=min(diagnostics[i]['margin'] for i in ids)
            sensitivity.append(dict(draw=d,arm=a,complete=int(ok),minimum=lowest,advantage=margin,
                                    sensitive=int(ok and lowest>=.10 and margin>=.05)))
    return scenes,sensitivity


def main(check):
    start=time.process_time()
    assert json.loads(LOCK.read_text())==dict(seal=sha(SEAL),predictions=sha(PRED))
    assert sha(TRUTH)==json.loads(SEAL.read_text())['truth']
    data=load()
    truth=json.loads(TRUTH.read_text())
    pred=json.loads(PRED.read_text())
    assert len(truth)==672 and len(pred)==2688
    labels={(q['draw'],q['case'],q['view']):q['labels'] for q in truth}
    counts={}
    records=[]
    diagnostics={}
    for p in pred:
        i,a=p['row'],p['arm']
        q=truth[i]
        assert i==q['row'] and (i,a) not in counts
        counts[i,a]=len(p['times'])
        rec=score(q,p)
        records.append(rec)
        if q['case'] in ('X','Y'):
            other='X' if q['case']=='Y' else 'Y'
            alt=labels[q['draw'],other,q['view']]
            assert np.sum(np.array(alt)!=q['labels'])==14
            if rec['complete']:
                times,g=vectors(data,i)[a]
                assert times.tolist()==p['times']
                real,wrong=fraction(g,q['labels']),fraction(g,alt)
                margin=real-wrong
            else:
                real=wrong=margin=-1.
            diagnostics[i,a]=dict(row=i,draw=q['draw'],arm=a,case=q['case'],view=q['view'],
                                  complete=rec['complete'],fraction=real,other=wrong,margin=margin)
    scenes,sensitivity=summarize(records,diagnostics,counts,range(24))
    assert len(diagnostics)==768 and len(scenes)==len(sensitivity)==96
    out={}
    for a in ARMS:
        z=[v for v in scenes if v['arm']==a]
        t=[v for v in sensitivity if v['arm']==a]
        totals={k:sum(w[k] for w in z) for k in z[0] if k not in ('arm','draw')}
        totals.update({k:sum(w[k] for w in t) for k in ('sensitive','complete')})
        out[a]=totals
    h=out['H']
    gates=dict(sensitivity=h['sensitive']>=20,interval=out['T']['sensitive']<=1,
               recovery=h['recovery']>=20,strict=h['strict']>=20,quiet=h['quiet']>=20)
    result=dict(totals=out,gates=gates,beyond=gates['sensitivity'] and gates['interval'],passed=all(gates.values()))
    filenames={}
    for name,values in [('records',records),('diagnostics',list(diagnostics.values())),
                        ('scenes',scenes),('sensitivity',sensitivity)]:
        path=ROOT/('s61-'+name+'.csv')
        if check:
            with path.open(newline='') as f:
                assert list(csv.DictReader(f))==[{k:str(v) for k,v in w.items()} for w in values]
        else:
            with path.open('x',newline='') as f:
                writer=csv.DictWriter(f,list(values[0]),lineterminator='\n')
                writer.writeheader()
                writer.writerows(values)
        filenames[path.name]=sha(path)
    path=ROOT/'s61-results.json'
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
    print('PASS S61 structural and sensitivity decisions',sha(LEDGER),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    assert sys.argv[1:] in ([],['--check'])
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
