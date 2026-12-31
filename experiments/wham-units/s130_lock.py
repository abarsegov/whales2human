"""S130. Input integrity and counts only. No response values enter support."""
from pathlib import Path
import sys,time
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s112_common import ROOT,read,output,tab,encode,digest,index
from threadpoolctl import threadpool_limits

SOURCE='572babb784eed8d510a6497cdf98c3c80ed66b296e9b2e66320059146ba41265'
CUTS=(125,250,1000,3000,5000)
CODE=['s130-plan.md','s130-inputs.json','s130_lock.py','s130_score.py','s130_examples.py','s130_verify.py']


def provenance():
    assert digest('s130-inputs.json')==SOURCE
    inputs=read('s130-inputs.json')
    assert len(inputs)==21 and all(digest(k)==v for k,v in inputs.items())
    for k in ['raw','ranks']:
        name=f's121-{k}.npy'
        assert read('s121-lock.json')[k]==inputs[name]
        name=f's122-{k}.npy'
        assert read('s122-lock.json')['files'][name]==inputs[name]
    assert not read('s127-gates.json')['primary']
    assert read('s128-ledger.json')['prior']==inputs['s127-ledger.json']
    assert read('s128-gates.json')['controls']
    assert read('s129-ledger.json')['sha256']['s129-values.json']==inputs['s129-values.json']
    assert read('s129-values.json')['words']==5460
    aligned=read('s126-lock.json')['alignment']
    assert (aligned['central'],aligned['shift_samples'],aligned['rate'])==(240,480,16000)
    seen=[set(),set()]
    for bank in [99,102]:
        log=read(f's{bank}-preflight.json')
        assert len(log['pairs'])==240*(2 if bank==99 else 4)
        for pair in log['pairs']+log['engineering']:
            for k,h in enumerate(pair):
                assert h not in seen[k]
                seen[k].add(h)
    return {n:digest(n) for n in CODE}


def archive():
    src=read('s99-truth.json')
    ids=index(99)
    assert ids.tolist()==src['index']
    with np.load(ROOT/'s112-blind.npz',allow_pickle=False) as masks:
        assert masks['keep99'][ids[:,:4]].all() and not masks['keep99'][ids[:,4]].any()
        assert (masks['counts99'][ids[:,:4]]==30).all()
        assert masks['keep102'].sum()==768
        ticks=masks['times99'][ids[:,3]]
        expected=np.array([[r['samples'] for r in d] for d in src['settings']])*88200
        assert np.max(abs(ticks[...,:30]-expected[:,None,:,None,:]))<=49392000
    val=np.array([[r['delays'][3] for r in d] for d in src['settings']])*1000.
    assert val.shape==(24,2,30) and abs(val).min()>0 and abs(val).max()<=5000
    return val,ids[:,3].transpose(0,2,1)


def cells(x):
    return np.searchsorted(CUTS,abs(x),side='left')+5*(x>0).astype(int)


def match(x,k):
    code=cells(x)
    ii,jj=np.triu_indices(len(x),k=1)
    keep=(code[ii]%5==k)&(code[ii]==code[jj])
    distinct=abs(x[ii])!=abs(x[jj])
    return ii[keep&distinct],jj[keep&distinct],int((keep&~distinct).sum())


def support(x):
    report=[]
    for k,upper in enumerate(CUTS):
        pairs=events=rec=ties=0
        where=set()
        for d,r in np.ndindex(24,2):
            i,j,t=match(x[d,r],k)
            if i.size:
                where.add(d)
                rec+=1
                pairs+=len(i)
                events+=len(np.union1d(i,j))
            ties+=t
        raw=int((cells(x)%5==k).sum())
        early=sum(int(i<12) for i in where)
        late=len(where)-early
        report.append(dict(upper_us=upper,events=raw,paired=events,pairs=pairs,excluded=ties,
                         records=rec,draws=len(where),early=early,late=late,
                         eligible=int(len(where)>=16 and min(early,late)>=6)))
    assert sum(q['events'] for q in report)==1440
    return report


def lock(check):
    code=provenance()
    x,_=archive()
    rows=support(x)
    output('s130-support.csv',tab(rows),check)
    seal=dict(code=code,support=digest('s130-support.csv'))
    output('s130-lock.json',encode(seal),check)
    return rows


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Enable assertions')
    start=time.process_time()
    with threadpool_limits(1):
        lock('--check' in sys.argv)
    print('PASS S130 support',digest('s130-lock.json'),'CPU',round(time.process_time()-start,3))
