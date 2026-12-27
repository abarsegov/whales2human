"""S76 descriptive audit after scoring. Count existing decision stops only."""
from pathlib import Path
import sys,json
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s76_source import ARMS,CASES,sha


def explain(g):
    if g is None:
        return 'missing',None,None
    vals,u=np.linalg.eigh((g+g.T)/2)
    share=vals[-1]**2/np.dot(vals,vals)
    v=np.sort(u[:,-1])
    width=v[-1]-v[0]
    delta=np.diff(v)
    j=int(np.argmax(delta))
    gap=float(delta[j]/width) if width>1.e-10 else 0.
    if vals[-1]-vals[-2]<=1.e-8:
        reason='eigentied'
    elif share<.50:
        reason='share'
    elif width<=1.e-10:
        reason='constant'
    elif np.sum(delta>=delta[j]-1.e-10)!=1:
        reason='tied'
    elif gap<.40:
        reason='gap'
    elif min(j+1,len(v)-1-j)<len(v)/5:
        reason='size'
    else:
        reason='call'
    return reason,float(share),gap


def main(check):
    lock=ROOT/'s76-locked.json'
    seal=ROOT/'s76-seal.json'
    path=ROOT/'s76-predictions.npz'
    truth=ROOT/'s76-truth.json'
    assert json.loads(lock.read_text())==dict(seal=sha(seal),predictions=sha(path))
    assert json.loads((ROOT/'s76-ledger.json').read_text())['lock']==sha(lock)
    assert json.loads(seal.read_text())['truth']==sha(truth)
    truth=json.loads(truth.read_text())
    with np.load(path,allow_pickle=False) as f:
        z={k:f[k] for k in f.files}
    totals={}
    calls=[]
    missing=[]
    for arm in ('H','D','U'):
        j=ARMS.index(arm)
        for case in CASES[:-1]:
            for slot,name in ((0,'K4'),(1,'V4')):
                counts={}
                shares=[]
                gaps=[]
                for i,group in enumerate(z['groups']):
                    t=truth[group[0,0]]
                    if t['case']!=case:
                        continue
                    def matrix(k):
                        a,b=z['ptr'][14*i+2*j+k:14*i+2*j+k+2]
                        if a==b:
                            return None
                        n=int(np.sqrt(b-a))
                        return z['g'][a:b].reshape(n,n)
                    g=matrix(slot)
                    reason,share,gap=explain(g)
                    u,v=z['cuts'][14*i+2*j+slot:14*i+2*j+slot+2]
                    assert (reason=='call')==(u<v)
                    counts[reason]=counts.get(reason,0)+1
                    if share is not None:
                        shares.append(share)
                        gaps.append(gap)
                    if arm=='H' and slot==1:
                        d,r=t['draw'],t['receiver']
                        if g is None or len(g)!=30:
                            missing.append([d,r,case,z['counts'][i,j].tolist()])
                        if u<v and case in ('X','Match') and v-u==30:
                            signs=np.array(t['labels'])
                            assert len(signs)==v-u==30
                            score=int(np.sum(signs==z['calls'][u:v]))
                            calls.append([case,d,r,max(score,30-score)])
                assert sum(counts.values())==48
                totals['-'.join((arm,case,name))]=dict(counts=counts,
                    median_share=round(float(np.median(shares)),7) if shares else None,
                    median_gap=round(float(np.median(gaps)),7) if gaps else None)
    report=dict(scope='After scoring. Descriptive group counts, no selection.',stops=totals,
                H_missing=sorted(missing),H_binary_V4_calls=sorted(calls))
    out=ROOT/'s76-stops.json'
    if check:
        assert json.loads(out.read_text())==report
    else:
        with out.open('x') as f:
            json.dump(report,f,indent=2,allow_nan=False)
    print('PASS S76 descriptive decision stops',sha(out))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Require assertions and optional --check')
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
