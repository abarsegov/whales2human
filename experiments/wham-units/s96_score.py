"""S96 post-lock scoring, collision table and bound."""
from pathlib import Path
import csv
import io
import math
import sys
import numpy as np
from scipy.stats import beta
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s96_gap import ARMS,MODES,TICK,DATA,LOCK,indices,sha,read,save,encode,binding,decision,center

PANELS='GRFN'


def targets(d,r):
    def gen(j):
        return np.random.Generator(np.random.PCG64([26123196,d,100*r+j]))
    a=gen(1)
    pol=2*a.integers(2,size=30)-1
    g=pol*(4+a.random(30))
    b=a.random(30)<.05
    alt=-4.+8.*a.random(30)
    dense=-5.+10.*a.random(30)
    clock=gen(3)
    t=[int(clock.integers(35000,36501))]
    for step in clock.integers(2850,3251,29):
        t.append(t[-1]+int(step))
    return dict(delays=[g.tolist(),np.where(b,alt,g).tolist(),dense.tolist()],bridge=b.tolist(),samples=t)


def interval(k,n=24):
    lo=beta.ppf(.025,k,n-k+1) if k else 0.
    hi=beta.ppf(.975,k+1,n-k) if k<n else 1.
    return [round(float(v),7) for v in (lo,hi)]


def planning():
    result=[]
    for p in (.001,.005,.01,.02,.05,.1):
        for n in (30,60):
            miss=(1-p)**n
            result.append(dict(p=p,n=n,miss=round(miss,10),power_max=round(min(1.,.05/miss),10),
                fp_min_at_80=round(.80*miss,10),necessary_n=math.ceil(math.log(.05/.8)/math.log1p(-p)),
                n_miss_05=math.ceil(math.log(.05)/math.log1p(-p))))
    return result


def as_csv(records):
    o=io.StringIO()
    w=csv.DictWriter(o,fieldnames=list(records[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(records)
    return o.getvalue().encode()


def latent_probe(meta,c):
    x=[np.asarray(v['delays'][c])[:,None] for v in meta]
    rec=decision(center(x[0]),center(x[1]))
    both=np.concatenate(x).ravel()
    hits=-1
    if c==0 and rec['call']:
        hits=min(max(t,60-t) for t in [int((np.asarray(g)==(both>0)).sum()) for g in rec['labels']])
    return dict(call=rec['call'],worst_hits=hits,recovery=int(hits>=54),
                support_gap=int(np.min(np.abs(both))>=4),
                cand0=rec['candidates'][0],cand1=rec['candidates'][1],
                tran0=rec['transfer'][0],tran1=rec['transfer'][1],agree=rec['agree'])


def compare_latent(raw,probes):
    refs={(r['draw'],r['panel']):r for r in raw if r['arm']=='U' and r['view']=='Pooled'}
    out={}
    for p in 'GRF':
        group=[v for v in probes if v['panel']==p]
        assert len(group)==24
        metric='recovery' if p=='G' else 'call'
        a=np.array([v[metric] for v in group])
        b=np.array([refs[v['draw'],p][metric] for v in group])
        out[p]=dict(success=int(a.sum()),both=int((a*b).sum()),neither=int(((1-a)*(1-b)).sum()),
                    only_latent=int((a*(1-b)).sum()),only_U=int((b*(1-a)).sum()),
                    support_gap=sum(v['support_gap'] for v in group),
                    calls_with_middle=sum(v['call']*(1-v['support_gap']) for v in group))
    out['calibrated']=out['G']['success']>=20 and max(out['R']['success'],out['F']['success'])<=1
    return out


def evaluate():
    assert binding()==read(LOCK.name)
    truth_path=ROOT/'s96-truth.json'
    assert sha(truth_path)==read('s96-seal.json')['truth']
    idx=indices()
    truth=read(truth_path.name)
    assert np.array_equal(truth['index'],idx)
    data=read('s96-blind.json')
    assert len(data)==1728
    probes=[]
    raw=[]
    noise=[]
    j=0
    with np.load(DATA,allow_pickle=False) as z:
        for d in range(24):
            meta=[targets(d,r) for r in range(2)]
            assert meta==truth['settings'][d]
            b=sum(sum(v['bridge']) for v in meta)
            signs=np.concatenate([v['delays'][0] for v in meta])>0
            for c,p in enumerate(PANELS):
                if c<3:
                    q=latent_probe(meta,c)
                    if c==1:
                        assert q['support_gap']==int(b==0)
                        if not b:
                            assert q['call']==probes[-1]['call']
                    probes.append(dict(draw=d,panel=p,bridges=b,**q))
                timing={}
                for det in ('wh','ac'):
                    flags=[]
                    counts=[]
                    for r in range(2):
                        t=np.array(meta[r]['samples'])*88200
                        for i in idx[d,c,:,r]:
                            y=z[f'{i}_{det}']
                            counts.append(len(y))
                            flags.append(c<3 and len(y)==30 and bool(np.max(abs(t-y))<=35*TICK))
                    timing[det]=[int(all(flags)),int(all(flags[::2])),int(all(flags[1::2]))]
                    if c==3:
                        noise.append(dict(draw=d,detector=det,r0base=counts[0],r0shift=counts[1],
                                          r1base=counts[2],r1shift=counts[3]))
                for arm in ARMS:
                    for mode,name in enumerate(MODES):
                        item=data[j]
                        if c==1 and b==0:
                            assert item==data[j-18]
                        j+=1
                        cov=timing['wh' if arm in 'HD' else 'ac'][mode]
                        correct=-1
                        if c==0 and cov and item['call']:
                            hits=[int(np.sum(np.asarray(y)==signs)) for y in item['labels']]
                            correct=min(max(t,60-t) for t in hits)
                        raw.append(dict(draw=d,arm=arm,view=name,panel=p,bridges=b,covered=cov,
                            usable=item['usable'],cand0=item['candidates'][0],cand1=item['candidates'][1],
                            tran0=item['transfer'][0],tran1=item['transfer'][1],agree=item['agree'],
                            call=item['call'],worst_hits=correct,recovery=int(correct>=54)))
    assert j==1728
    summaries=[]
    paired=[]
    gates={}
    for arm in ARMS:
        for mode in MODES:
            sub=[v for v in raw if v['arm']==arm and v['view']==mode]
            groups={p:[r for r in sub if r['panel']==p] for p in PANELS}
            for p,group in groups.items():
                assert len(group)==24
                def total(k):
                    return sum(v[k] for v in group)
                success=total('recovery' if p=='G' else 'call')
                lo,hi=interval(success)
                summaries.append(dict(arm=arm,view=mode,panel=p,covered=total('covered'),
                    usable=total('usable'),candidates=total('cand0')+total('cand1'),
                    one_source=sum((v['cand0']==1)^(v['cand1']==1) for v in group),
                    two_sources=sum(v['cand0']==v['cand1']==1 for v in group),
                    one_direction=sum(v['tran0']+v['tran1']==1 for v in group),
                    calls=total('call'),recovery=total('recovery'),lo=lo,hi=hi))
            pairs=list(zip(groups['G'],groups['R']))
            for b in sorted(set(v['bridges'] for v in groups['G'])):
                subset=[(v,w) for v,w in pairs if v['bridges']==b]
                assert all(v['draw']==w['draw'] and v['bridges']==w['bridges'] for v,w in subset)
                paired.append(dict(arm=arm,view=mode,bridges=b,draws=len(subset),
                    both=sum(v['call']*w['call'] for v,w in subset),
                    neither=sum((1-v['call'])*(1-w['call']) for v,w in subset),
                    only_G=sum(v['call']*(1-w['call']) for v,w in subset),
                    only_R=sum((1-v['call'])*w['call'] for v,w in subset)))
            if mode=='Pooled':
                calls=[sum(v['call'] for v in groups[p]) for p in PANELS]
                recover=sum(v['recovery'] for v in groups['G'])
                basic=recover>=20 and max(calls[2:])<=1
                gates[arm]=dict(calls=calls,recovery=recover,basic=basic,full=basic and calls[1]<=1)
    calibrated=gates['U']['basic'] and max(gates['T']['calls'])<=1
    bound=next(v for v in planning() if v['p']==.05 and v['n']==60)
    basic=calibrated and gates['H']['basic']
    full=calibrated and gates['H']['full']
    probe=compare_latent(raw,probes)
    result=dict(arms=gates,latent=probe,calibrated=calibrated,basic=basic,full=full,
        sampling_bound_allows=bool(bound['power_max']>=.8),
        supported=bool(full and probe['calibrated'] and bound['power_max']>=.8))
    return {'s96-'+k+'.csv':as_csv(v) for k,v in
        [('draws',raw),('latent',probes),('noise',noise),('summary',summaries),('paired',paired),('bound',planning())]}|{'s96-gates.json':encode(result)}


def main(check):
    reports=evaluate()
    for k,b in reports.items():
        save(ROOT/k,b,check)
    row=dict(lock=sha(LOCK),truth=sha(ROOT/'s96-truth.json'),files={v:sha(ROOT/v) for v in reports})
    save(ROOT/'s96-ledger.json',encode(row),check)
    print('PASS S96 scored 1728 rows',sha(ROOT/'s96-ledger.json'))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Use assertions and optional --check')
    main(len(sys.argv)>1)
