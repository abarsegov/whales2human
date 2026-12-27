"""S63 descriptive crop and receiver sensitivity. No decision or threshold changes."""
import json,csv,sys,hashlib
from collections import Counter
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s63_source import ARMS,CASES,VIEWS,crop,render,sha


def failures(axis):
    a=np.sort(np.asarray(axis,float))
    n=len(a)
    if n<10 or np.ptp(a)<=1e-10:
        return ['short_or_constant']
    dif=np.diff(a)
    j=int(np.argmax(dif))+1
    # Between-group share equals one minus within-group share.
    within=sum(np.sum((u-u.mean())**2) for u in (a[:j],a[j:]))
    total=np.sum((a-a.mean())**2)
    return [label for label,bad in (
        ('support',4*min(j,n-j)<n),
        ('gap',4*dif[j-1]<a[-1]-a[0]),
        ('spread',4*within>total)) if bad]


def main():
    assert VIEWS==('A','B','E','F')
    ledger=json.loads((ROOT/'s63-ledger.json').read_text())
    lock=json.loads((ROOT/'s63-locked.json').read_text())
    fp=ROOT/'s63-predictions.json'
    assert sha(fp)==lock['predictions']
    assert sha(ROOT/'s63-records.csv')==ledger['files']['s63-records.csv']
    with (ROOT/'s63-records.csv').open(newline='') as f:
        rows={(int(t['draw']),t['arm'],t['case'],t['view']):t for t in csv.DictReader(f)}
    pred={(t['row'],t['arm']):t for t in json.loads(fp.read_text())}
    with np.load(ROOT/'s63-bank.npz',allow_pickle=False) as f:
        ticks=f['ticks']
    seal=json.loads((ROOT/'s63-seal.json').read_text())
    assert sha(ROOT/'s63-bank.npz')==seal['bank']
    tables={a:{k:Counter() for k in (*CASES,'any','negative','positive')} for a in ARMS}
    fails={a:Counter() for a in ARMS}
    for d in range(24):
        wave,_,_=render(d)
        for c,k in enumerate(CASES):
            for v in (0,1):
                x,y=crop(wave,c,v),crop(wave,c,v+2)
                assert np.array_equal(x[:-7000],y[7000:])
                ids=[int(rows[d,'H',k,VIEWS[i]]['row']) for i in (v,v+2)]
                for i,t in zip(ids,(x,y)):
                    assert hashlib.sha256(t.tobytes()).hexdigest()==seal['inputs'][i]['input']
                assert np.all(ticks[ids[0]]-ticks[ids[1]]==3000000)
        for a in ARMS:
            events={}
            joint=[]
            for case in CASES:
                group=[rows[d,a,case,v] for v in VIEWS]
                calls=[int(t['raw']) for t in group]
                if case in CASES[:2]:
                    joint.extend(group)
                for rec in group:
                    reasons=failures(pred[int(rec['row']),a]['axis'])
                    assert bool(reasons)==(int(rec['raw'])==0)
                    if not int(rec['raw']) and case in CASES[:2]:
                        fails[a]['uncalled_tracks']+=1
                        for reason in reasons:
                            fails[a]['track_'+reason]+=1
                crop_flip=(calls[0]!=calls[2] or calls[1]!=calls[3])
                receiver_flip=(calls[0]!=calls[1] or calls[2]!=calls[3])
                assert (crop_flip or receiver_flip)==(0<sum(calls)<4)
                events[case]=dict(crop=crop_flip,receiver=receiver_flip,
                                  mixed=crop_flip or receiver_flip,
                                  incomplete=any(not int(t['complete']) for t in group),
                                  called=any(calls))
            if not all(int(t['complete']) for t in joint):
                fails[a]['incomplete']+=1
            elif not all(int(t['raw']) for t in joint):
                fails[a]['missing_call']+=1
            elif any(int(t['correct'])<26 for t in joint):
                fails[a]['bad_labels']+=1
            else:
                fails[a]['recovered']+=1
            for label,cases in [('any',CASES),('positive',CASES[:2]),('negative',CASES[2:])]:
                events[label]={k:any(events[t][k] for t in cases) for k in events['X']}
            for key,metrics in events.items():
                tables[a][key].update({n:int(b) for n,b in metrics.items()})
    assert all(sum(f[k] for k in ('incomplete','missing_call','bad_labels','recovered'))==24
               for f in fails.values())
    assert all(x['mixed']<=x['crop']+x['receiver'] for t in tables.values() for x in t.values())
    result=dict(scenes=tables,positive_failures=fails,overlap_samples=153000,grid_delta_ticks=3000000)
    path=ROOT/'s63-views.json'
    if sys.argv[1:]==['--check']:
        assert json.loads(path.read_text())==result
    else:
        assert not sys.argv[1:]
        with path.open('x') as f:
            json.dump(result,f,indent=2)
    print('PASS 384 crop overlap checks, 3072 decision factors, four view comparisons per track group')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()
