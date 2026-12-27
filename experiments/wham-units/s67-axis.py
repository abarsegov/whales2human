"""S67 post-lock accounting of the existing first axis. No new decisions or threshold search."""
from pathlib import Path
from statistics import median
from collections import Counter
import json,sys,time,csv
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s67_predict import load,LOCK,PRED,SEAL,sha,matrices,combine
from s67_source import ARMS,MODES


def table(name,ledger):
    path=ROOT/('s67-'+name+'.csv')
    assert sha(path)==ledger['files'][path.name]
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def analyze(p,q,rec,g):
    signs=np.asarray(q['labels'],float)
    assert len(signs)==30 and signs.sum()==0 and rec['complete']=='1'
    y=signs/np.sqrt(30.)
    x=np.array(p['axis'])
    z=np.sort(x)
    split=int(np.argmax(np.diff(z)))+1
    gap=(z[split]-z[split-1])/(z[-1]-z[0])
    total=((z-z.mean())**2).sum()
    residual=((z[:split]-z[:split].mean())**2).sum()+((z[split:]-z[split:].mean())**2).sum()
    balance=min(split,len(z)-split)/30
    passed=[balance>=.25,gap>=.25,1-residual/total>=.75]
    assert all(passed)==p['call']
    exact=abs(signs@p['labels'])
    n=int((30+exact)/2)
    assert n==int(rec['correct'])
    whole=float(y@g@y)
    first=float((x@y)**2)
    assert -1.e-8<=first<=whole+1e-8
    share=first/whole if whole>1e-10 else None
    return dict(call=p['call'],correct=n,gap=float(gap),balance=bool(passed[0]),
                separation=bool(passed[1]),variance=bool(passed[2]),energy=whole,share=share,
                corr2=first/total)


def summarize(group,tests):
    assert len(group)==24 and all(len(rows)==4 for rows in group)
    rows=[t for a in group for t in a]
    counts=Counter()
    for row in rows:
        counts['calls']+=row['call']
        counts['correct_if_called']+=int(row['call'] and row['correct']>=26)
        counts['existing_partition_26']+=int(row['correct']>=26)
        counts['existing_partition_exact']+=int(row['correct']==30)
        for k in ('balance','separation','variance'):
            counts['fail_'+k]+=int(not row[k])
            counts['fail_only_'+k]+=int(not row[k] and sum(row[t] for t in ('balance','separation','variance'))==2)
    minima=[min(t['energy'] for t in r) for r in group]
    np.testing.assert_allclose(minima,[float(row['minimum']) for row in tests],atol=1e-8)
    out=dict(counts=counts,draws_with_call=sum(any(x['call'] for x in g) for g in group),
             draws_all_partition_26=sum(all(x['correct']>=26 for x in g) for g in group),
             median_minimum=median(minima),smallest_minimum=min(minima),largest_reach=max(int(t['reach']) for t in tests))
    for k in ('corr2','share','gap'):
        values=[median(v[k] for v in r) for r in group if all(v[k] is not None for v in r)]
        out['median_of_draw_medians_'+k]=median(values) if values else None
        out['available_'+k]=len(values)
    return out


def main(check):
    start=time.process_time()
    ledger=json.loads((ROOT/'s67-ledger.json').read_text())
    assert sha(LOCK)==ledger['lock']
    assert json.loads(LOCK.read_text())==dict(seal=sha(SEAL),predictions=sha(PRED))
    path=ROOT/'s67-truth.json'
    assert sha(path)==json.loads(SEAL.read_text())['truth']
    truth=json.loads(path.read_text())
    data=load()
    predictions={(p['base'],p['arm'],p['mode']):p for p in json.loads(PRED.read_text())}
    records=table('records',ledger)
    tests=table('tests',ledger)
    result={}
    for a in ARMS:
        result[a]={}
        for c in ('Ref','X'):
            group=[[] for i in range(24)]
            matching=[t for t in tests if (t['arm'],t['mode'],t['case'])==(a,'Half',c)]
            if any(t['valid']!='1' for t in matching):
                result[a][c]=dict(incomplete=True)
                continue
            for row in records:
                if (row['arm'],row['mode'],row['case'])!=(a,'Half',c):
                    continue
                b=int(row['base'])
                p=predictions[b,a,'Half']
                ready,g=combine([matrices(data,i)[a] for i in p['rows']])
                assert ready and g is not None and truth[b]['case']==c
                group[int(row['draw'])].append(analyze(p,truth[b],row,g))
            result[a][c]=summarize(group,sorted(matching,key=lambda t:int(t['draw'])))
    out=ROOT/'s67-axis.json'
    if check:
        assert json.loads(out.read_text())==result
    else:
        with out.open('x') as f:
            json.dump(result,f,indent=2,allow_nan=False)
    print('PASS S67 original axis accounting',sha(out),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Require assertions and optional --check')
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
