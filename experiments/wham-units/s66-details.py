"""S66 post-lock accounting only. No new predictions, fitted parameters or selected thresholds."""
import csv,json,time,sys
from pathlib import Path
from statistics import median
from collections import defaultdict
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s66_source import parameters,sha,CASES,ARMS,MODES,POSITIVES,NEGATIVES


def read(k):
    with (ROOT/('s66-'+k+'.csv')).open(newline='') as f:
        return list(csv.DictReader(f))


def describe(rows,index,totals,signs):
    summary={}
    for c in CASES:
        part=[x for x in rows if x['case']==c]
        assert len(part)==96
        calls=[x for x in part if int(x['call'])]
        valid=[x for x in calls if int(x['edge_valid'])]
        scores=[float(x['score']) for x in valid]
        summary[c]=dict(full=sum(int(x['complete']) for x in part),
                        incompatible=sum(1-int(x['ready']) for x in part),calls=len(calls),
                        valid=len(valid),veto=sum(int(x['veto']) for x in part),
                        retained=sum(int(x['kept']) for x in part),median=median(scores) if scores else None)
        assert summary[c]['retained']+summary[c]['veto']==len(calls)
        if c in ('Rank','Swap','Sat','Move','X','Bits','Scatter'):
            for stage in ('call','kept','veto'):
                known=exact=close=0
                for t in calls:
                    if int(t[stage]) and int(t['complete']):
                        b=index[int(t['base']),t['arm'],t['mode']]['labels']
                        known+=1
                        n=int(abs(signs[int(t['draw']),c]@b))
                        exact+=int(n==30)
                        close+=int(n>=22)
                summary[c][stage+'_complete']=known
                summary[c][stage+'_exact']=exact
                summary[c][stage+'_close']=close

    # Every individually recovered positive is protected. To preserve all of them
    # an inclusive veto threshold must exceed every valid score on those calls.
    # Derive an upper bound by comparing scores directly. Do not select a cutoff.
    pool=defaultdict(list)
    for t in rows:
        pool[int(t['draw']),t['case']].append(t)
    protected=[]
    for (d,c),part in pool.items():
        assert len(part)==4
        if c in POSITIVES and all(int(t['ok']) for t in part):
            protected.extend(float(t['score']) for t in part if int(t['edge_valid']))
    stats=dict(positive_calls_protected_with_score=len(protected))
    maximum=max(protected,default=-float('inf'))
    strict=sat=0
    for d in range(24):
        good={}
        for c in (*POSITIVES,*NEGATIVES):
            part=pool[d,c]
            if c in POSITIVES:
                good[c]=all(int(t['ok']) for t in part)
            else:
                good[c]=all(int(t['ready']) and
                            (not int(t['call']) or
                             (int(t['edge_valid']) and float(t['score'])>maximum)) for t in part)
        sat+=int(good['Sat'])
        strict+=int(all(good.values()))
    assert strict>=totals['raw_strict'] and sat>=totals['raw_sat']
    stats.update(strict_bound=strict,sat_bound=sat)
    if not any(totals['lost_'+c.lower()] for c in POSITIVES):
        assert strict>=totals['new_strict'] and sat>=totals['new_sat']
    return dict(cases=summary,no_loss=stats)


def main(check):
    start=time.process_time()
    ledger=json.loads((ROOT/'s66-ledger.json').read_text())
    lock=ROOT/'s66-locked.json'
    assert sha(lock)==ledger['lock'] and all(sha(ROOT/k)==v for k,v in ledger['files'].items())
    pred=ROOT/'s66-predictions.json'
    assert sha(pred)==json.loads(lock.read_text())['predictions']
    index={(p['base'],p['arm'],p['mode']):p for p in json.loads(pred.read_text())}
    rows=read('records')
    totals=json.loads((ROOT/'s66-results.json').read_text())['totals']
    signs={}
    for d in range(24):
        x,b,rank,swap,sat,move,flat,scatter=parameters(d)[1]
        assert np.all(np.sign(x)==np.sign(rank)) and np.all(np.sign(x)==np.sign(swap))
        assert all(np.all(np.sign(b)==np.sign(z)) for z in (sat,move,scatter))
        for c in ('X','Rank','Swap','Bits','Sat','Move','Scatter'):
            signs[d,c]=np.sign(x if c in ('X','Rank','Swap') else b).astype(int)
    report={a:{m:describe([q for q in rows if q['arm']==a and q['mode']==m],index,totals[a][m],signs)
               for m in MODES} for a in ARMS}
    # Unselected generator illustration for the figure. The draw index is fixed.
    z=parameters(0)[1]
    report['example']={c:z[j].tolist() for j,c in [(1,'Bits'),(7,'Scatter'),(4,'Sat'),(5,'Move')]}
    path=ROOT/'s66-details.json'
    if check:
        assert json.loads(path.read_text())==report
    else:
        with path.open('x') as f:
            json.dump(report,f,indent=2,allow_nan=False)
    print('PASS S66 descriptive accounting and monotone bounds',sha(path),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Use normal Python with optional --check')
    main(bool(sys.argv[1:]))
