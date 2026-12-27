"""S56. Unseal event geometry only after anonymous decisions are frozen."""
import csv,json,sys,time
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s56_predict import timing,classify,BANK,LOCK,SEAL,PROP,sha
from s56_source import CASES,VIEWS,ARMS,DEN,code
TRUTH=ROOT/'s56-truth.json'
LEDGER=ROOT/'s56-ledger.json'


def load():
    lock=json.loads(LOCK.read_text())
    assert sha(PROP)==lock['predictions'] and sha(SEAL)==lock['seal']
    stamp=json.loads(SEAL.read_text())
    assert stamp['bank']==sha(BANK) and stamp['truth']==sha(TRUTH)
    assert stamp['projection_error']<1e-8 and stamp['seconds']<3600 and stamp['prior']==22642
    assert all(code(ROOT/n)==v for n,v in stamp['scripts'].items())
    truth=json.loads(TRUTH.read_text())
    predictions=json.loads(PROP.read_text())
    assert len(predictions)==len({(w['row'],w['arm']) for w in predictions})==1728
    assert [q['row'] for q in truth]==list(range(864))
    with np.load(BANK,allow_pickle=False) as f:
        return truth,predictions,f['ticks']


RULES={'Gap':'call','Integer':'guardcall','Fractional':'fcall'}
NEG=('Uniform','Oscillator','OnGrid','Shuffle','Noise')
ORACLE=ROOT/'s56-oracle.json'


def check_pairs(truth):
    cases={(q['draw'],q['case'],q['view']):q for q in truth}
    assert len(cases)==864
    for d,v in np.ndindex(24,4):
        def positions(k):
            q=cases[d,k,VIEWS[v]]
            return np.diff(q['samples'])[q['offset']:q['offset']+28].reshape(14,2)
        x=positions('Oscillator')
        p=positions('Permuted')
        y=positions('PhaseBits')
        assert len(set(x.sum(1)))==1 and not np.array_equal(x,p)
        assert sorted(map(tuple,x))==sorted(map(tuple,p))
        assert np.all(np.signbit(x[:,0]-x[:,1])==np.signbit(p[:,0]-p[:,1]))
        assert np.all((x[:,0]>=x[:,1])==(y[:,0]>=y[:,1]))


def score(row,p,t,rule='Gap'):
    p=dict(p,call=p[RULES[rule]])
    a=np.asarray(row['samples'],dtype=np.int64)*DEN
    x=np.asarray(t,dtype=np.int64)
    hit=abs(x[:,None]-a[None,:])<=560*DEN
    assert (hit.sum(axis=1)<=1).all()
    hits=int(hit.any(0).sum())
    located=correct=recovered=0
    if row['case'] in CASES[:7] and p['period']:
        ii=p['phase']+2*np.arange(p['n'])[:,None]+np.arange(3)
        jj=row['offset']+2*np.arange(14)[:,None]+np.arange(3)
        linked=(abs(x[ii][:,None]-a[jj][None])<=560*DEN).all(-1)
        assert (linked.sum(1)<=1).all() and (linked.sum(0)<=1).all()
        located=int(linked.sum())
        if p['call'] and row['case'] in CASES[:2]:
            same=np.asarray(p['labels'])[:,None]==np.asarray(row['labels'])[None,:]
            correct=int((same&linked).sum())
            recovered=int(40*correct>=17*(14+p['n']))
    return dict(row=row['row'],draw=row['draw'],case=row['case'],view=row['view'],arm=p['arm'],rule=rule,
                events=len(a),hits=hits,peaks=len(x),period=p['period'],call=p['call'],
                n=p['n'],located=located,correct=correct,recovered=recovered)


def aggregate(scores,props,truth,arms,views):
    by={(q['draw'],q['case'],q['view'],q['arm'],q['rule']):q for q in scores}
    assert len(by)==len(scores)==24*9*len(views)*len(arms)*3
    preds={}
    for w in props:
        r=truth[w['row']]
        preds[r['draw'],r['case'],r['view'],w['arm']]=w
    summary,decisions,pairs=[],[],[]
    totals={}
    for arm in arms:
        joint=[]
        for draw in range(24):
            flags=[]
            for v in views:
                a,b=[preds[draw,k,v,arm] for k in ('Oscillator','Permuted')]
                margin=a['fs']-b['fs']
                good=int(a['period'] and b['period'] and margin>=.10)
                flags.append(good)
                pairs.append(dict(draw=draw,arm=arm,view=v,osc=a['fs'],perm=b['fs'],
                                  difference=margin,both=int(a['period'] and b['period']),paired=good))
            joint.append(int(all(flags)))
        totals[arm]={}
        for rule in RULES:
            rows=[]
            for case in CASES:
                for v in views:
                    group=[by[d,case,v,arm,rule] for d in range(24)]
                    sums={k:sum(q[k] for q in group) for k in
                          ('events','hits','peaks','period','call','located','correct','recovered')}
                    summary.append(dict(arm=arm,rule=rule,case=case,view=v,**sums))
            for d in range(24):
                w={k.lower():int(all(by[d,k,v,arm,rule]['recovered'] for v in views)) for k in CASES[:2]}
                w.update({k.lower():int(not any(by[d,k,v,arm,rule]['call'] for v in views)) for k in NEG})
                safe=int(not any(by[d,'Ambiguous',v,arm,rule]['call'] for v in views))
                rows.append(dict(draw=d,arm=arm,rule=rule,**w,strict=int(all(w.values())),
                                 paired=joint[d],safe=safe))
            totals[arm][rule]={k:sum(q[k] for q in rows) for k in list(rows[0])[3:]}
            decisions.extend(rows)
    return decisions,summary,totals,pairs


def evaluate(truth,pred,ticks):
    check_pairs(truth)
    scores,oracle,ref=[],[],[]
    for p in pred:
        i=p['row']
        for rule in RULES:
            scores.append(score(truth[i],p,ticks[i,p['peaks']],rule))
    for q in truth:
        if q['view']=='A':
            t=np.array(q['samples'],np.int64)*DEN
            p=dict(row=q['row'],arm='Exact',peaks=list(range(len(t))),**timing(t))
            oracle.append(p)
            for rule in RULES:
                ref.append(score(q,p,t,rule))
    draws,summary,totals,pairs=aggregate(scores,pred,truth,ARMS,VIEWS)
    exact,sm,base,other=aggregate(ref,oracle,truth,('Exact',),('A',))
    totals.update(base)
    ceiling=sum(w['binary']*w['phasebits'] for w in exact if w['rule']=='Gap')
    valid=ceiling>=20
    results={}
    for arm in (*ARMS,'Exact'):
        def passes(rule):
            return {w['draw'] for w in draws+exact if w['rule']==rule and w['arm']==arm and w['strict']}
        a,b=passes('Integer'),passes('Fractional')
        frac=totals[arm]['Fractional']
        results[arm]=dict(strict=valid and len(b)>=20,order=valid and frac['paired']>=20,
                          safety=valid and frac['safe']==24,improvement=valid and len(b)>=20 and len(b)>len(a),
                          gained=len(b-a),lost=len(a-b))
    gates=dict(valid=valid,ceiling=ceiling,totals=totals,decisions=results)
    return gates,dict(scores=scores,draws=draws,summary=summary+sm,reference=ref,
                      exact=exact,pairs=pairs+other),oracle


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
    gates,tables,oracle=evaluate(*load())
    assert list(map(len,tables.values()))==[5184,144,243,648,72,216]
    assert len(oracle)==216
    if check:
        assert oracle==json.loads(ORACLE.read_text())
    else:
        with ORACLE.open('x') as f:
            json.dump(oracle,f,separators=(',',':'),allow_nan=False)
    files={ORACLE.name:sha(ORACLE)}
    for name,rows in tables.items():
        p=ROOT/('s56-'+name+'.csv')
        if check:
            with p.open(newline='') as f:
                assert list(csv.DictReader(f))==[{k:str(v) for k,v in w.items()} for w in rows]
        else:
            with p.open('x',newline='') as f:
                out=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
                out.writeheader()
                out.writerows(rows)
        files[p.name]=sha(p)
    path=ROOT/'s56-gates.json'
    if check:
        assert gates==json.loads(path.read_text())
    else:
        with path.open('x') as f:
            json.dump(gates,f,indent=2)
    files[path.name]=sha(path)
    if check:
        ledger=json.loads(LEDGER.read_text())
        assert ledger['files']==files and ledger['lock']==sha(LOCK)
        print('PASS S56 summaries and decisions replay')
        return
    with LEDGER.open('x') as f:
        json.dump(dict(lock=sha(LOCK),files=files,cpu=time.process_time()-start),f,indent=2)
    print('Sealed S56 decisions',sha(LEDGER),'valid',gates['valid'])


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    main()
