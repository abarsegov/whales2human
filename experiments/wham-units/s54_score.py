"""S54. Unseal event geometry only after anonymous decisions are frozen."""
import csv,json,sys,time
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s54_predict import classify,BANK,LOCK,SEAL,PROP,sha
from s54_source import CASES,VIEWS,ARMS,DEN,code
TRUTH=ROOT/'s54-truth.json'
LEDGER=ROOT/'s54-ledger.json'


def load():
    lock=json.loads(LOCK.read_text())
    assert sha(PROP)==lock['predictions'] and sha(SEAL)==lock['seal']
    stamp=json.loads(SEAL.read_text())
    assert stamp['bank']==sha(BANK) and stamp['truth']==sha(TRUTH)
    assert stamp['projection_error']<1e-8 and stamp['seconds']<3600 and stamp['prior']==21298
    assert all(code(ROOT/n)==v for n,v in stamp['scripts'].items())
    truth=json.loads(TRUTH.read_text())
    predictions=json.loads(PROP.read_text())
    assert len(predictions)==len({(w['row'],w['arm']) for w in predictions})==1152
    assert [q['row'] for q in truth]==list(range(576))
    with np.load(BANK,allow_pickle=False) as f:
        return truth,predictions,f['ticks']


def score(row,p,t):
    a=np.asarray(row['samples'],dtype=np.int64)*DEN
    x=np.asarray(t,dtype=np.int64)
    hit=abs(x[:,None]-a[None,:])<=560*DEN
    assert (hit.sum(axis=1)<=1).all()
    hits=int(hit.any(0).sum())
    located=correct=recovered=0
    if row['case'] in CASES[:4] and p['period']:
        ii=p['phase']+2*np.arange(p['n'])[:,None]+np.arange(3)
        jj=row['offset']+2*np.arange(14)[:,None]+np.arange(3)
        linked=(abs(x[ii][:,None]-a[jj][None])<=560*DEN).all(-1)
        assert (linked.sum(1)<=1).all() and (linked.sum(0)<=1).all()
        located=int(linked.sum())
        if p['call'] and row['case']=='Binary':
            same=np.asarray(p['labels'])[:,None]==np.asarray(row['labels'])[None,:]
            correct=int((same&linked).sum())
            recovered=int(40*correct>=17*(14+p['n']))
    return dict(row=row['row'],draw=row['draw'],case=row['case'],view=row['view'],arm=p['arm'],
                events=len(a),hits=hits,peaks=len(x),period=p['period'],call=p['call'],
                n=p['n'],located=located,correct=correct,recovered=recovered)


def aggregate(scores,arms,views):
    by={(q['draw'],q['case'],q['view'],q['arm']):q for q in scores}
    assert len(scores)==len(by)==24*6*len(views)*len(arms)
    summary=[]
    decisions=[]
    totals={}
    for arm in arms:
        for case in CASES:
            for view in views:
                group=[by[d,case,view,arm] for d in range(24)]
                sums={k:sum(q[k] for q in group) for k in
                      ('events','hits','peaks','period','call','located','correct','recovered')}
                def ratio(x,y):
                    return '' if y==0 else x/y
                summary.append(dict(arm=arm,case=case,view=view,**sums,
                                    precision=ratio(sums['hits'],sums['peaks']),
                                    recall=ratio(sums['hits'],sums['events'])))
        rows=[]
        for d in range(24):
            positive=int(all(by[d,'Binary',v,arm]['recovered'] for v in views))
            flags={k.lower():int(not any(by[d,k,v,arm]['call'] for v in views)) for k in CASES[1:]}
            easy=int(positive and all(v for k,v in flags.items() if k!='saturated'))
            rows.append(dict(draw=d,arm=arm,positive=positive,**flags,
                             easy=easy,strict=easy*flags['saturated']))
        totals[arm]={k:sum(q[k] for q in rows) for k in list(rows[0])[2:]}
        decisions.extend(rows)
    return decisions,summary,totals


def evaluate(truth,pred,ticks):
    scores=[]
    oracle=[]
    for p in pred:
        i=p['row']
        scores.append(score(truth[i],p,ticks[i,p['peaks']]))
    for q in truth:
        if q['view']=='A':
            t=np.array(q['samples'],np.int64)*DEN
            p=dict(arm='Exact',**classify(t))
            oracle.append(score(q,p,t))
    draws,summary,totals=aggregate(scores,ARMS,VIEWS)
    ref,sm,base=aggregate(oracle,('Exact',),('A',))
    totals.update(base)
    valid=totals['Exact']['positive']>=20
    gates=dict(valid=valid,totals=totals,
               strict={k:valid and v['strict']>=20 for k,v in totals.items()},
               restricted={k:valid and v['easy']>=20 for k,v in totals.items()})
    return gates,dict(scores=scores,draws=draws,summary=summary+sm,oracle=oracle,exact=ref)


def toy():
    r=np.tile([2400,4800,4800,2400],7)
    ts=np.r_[0,np.cumsum(r)]
    row=dict(row=1,case='Binary',view='A',draw=2,samples=ts,offset=0,labels=[0,1]*7)
    p=dict(arm='Exact',**classify(ts))
    assert score(row,p,ts*DEN)['correct']==14
    assert score(row,p,ts*DEN+560*DEN)['recovered']==1
    assert score(row,p,ts*DEN+560*DEN+1)['located']==0
    print('PASS inclusive tolerance and classification')


def main():
    if sys.argv[1:]==['--toy']:
        toy()
        return
    check=sys.argv[1:]==['--check']
    assert check or not LEDGER.exists()
    start=time.process_time()
    gates,tables=evaluate(*load())
    assert list(map(len,tables.values()))==[1152,48,54,144,24]
    files={}
    for name,rows in tables.items():
        p=ROOT/('s54-'+name+'.csv')
        if check:
            with p.open(newline='') as f:
                assert list(csv.DictReader(f))==[{k:str(v) for k,v in w.items()} for w in rows]
        else:
            with p.open('x',newline='') as f:
                out=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
                out.writeheader()
                out.writerows(rows)
        files[p.name]=sha(p)
    path=ROOT/'s54-gates.json'
    if check:
        assert gates==json.loads(path.read_text())
    else:
        with path.open('x') as f:
            json.dump(gates,f,indent=2)
    files[path.name]=sha(path)
    if check:
        ledger=json.loads(LEDGER.read_text())
        assert ledger['files']==files and ledger['lock']==sha(LOCK)
        print('PASS S54 summaries and decisions replay')
        return
    with LEDGER.open('x') as f:
        json.dump(dict(lock=sha(LOCK),files=files,cpu=time.process_time()-start),f,indent=2)
    print('Sealed S54 decisions',sha(LEDGER),'valid',gates['valid'])


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    main()
