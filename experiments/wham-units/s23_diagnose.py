"""Retrospective S23 boundary diagnosis. No refitting or rescoring the blind bank."""
from pathlib import Path
from statistics import median
import sys
import csv
import json
import time
import numpy as np
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s22_fit import sha
from s22_score import load, save_csv, ARMS, SUFFIX, TEST
from s15_score import direct, stat, prefix, squares, span_energy, norms

STAGES = ('fixed','slide','both','blind')
HASHES = {
    's22_cache/complete.json':'d63b1c2c53a50280695ded2e06bef6ba6fe02b2fda26de909a7580a24ef17557',
    's22-axes.npz':'30e7dffe58be411cbfaf49641f3c06268827e58d37d741563c2b53b2225191ff',
    's22-picks.csv':'090403afb4bffe286946814b676f07d3a9feec74cd231e3e93178121974b0175',
    's22-limits.json':'2bfc107af519713b8fa5d042dc12e2cfb294b6ab3c738d096a994cb74441a703',
    's22-table.csv':'2eebc26ecb51276446963c7bde5f4adfa5633d597449ea693d200e627752f119',
    's22_score.py':'565c767446149ccae3b64312ace11f76390b1b1d08deb97386cae77a0004cad5',
}
TOL = 1e-7


def truth(i):
    rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence([26122722,i,0])))
    n = int(rng.integers(16,25))
    q,t = map(int,rng.integers(1,40-n,2))
    return q,t,n


def exact(x,y,q,t,n):
    r = direct(x[q:q+n],y[t:t+n])
    return r,stat(n,r)


def legal(nominal, length, n):
    low = max(0,nominal-2,nominal+length-n-2)
    high = min(40-n,nominal+2,nominal+length-n+2)
    return range(low,high+1)


def near_score(x,y,q,t,n):
    # Endpoints must independently lie within the original two-bin tolerance.
    return max(exact(x,y,i,j,k)[1] for k in range(12,29)
               for i in legal(q,n,k) for j in legal(t,n,k))


def fixed_length(x,y,px,py,n):
    size = 41-n
    gram = x@y.T
    diag = sum(gram[k:k+size,k:k+size] for k in range(n))
    numerator = diag - squares(prefix(gram),n)/n
    nx,ny = norms(px,n),norms(py,n)
    valid = (nx[:,None]>1e-12) & (ny[None,:]>1e-12)
    corr = np.divide(numerator,np.outer(nx,ny),out=np.zeros_like(numerator),where=valid)
    assert np.max(abs(corr)) <= 1+1e-8
    return np.sqrt(n-3)*np.arctanh(np.clip(corr,-.999999,.999999))


def measure(z,picks,old,limit,a,i,v,prep):
    q,t,n = truth(i)
    suffix = SUFFIX[v]
    c = 'forward'+suffix
    x = z[i,'query'][a]
    y = z[i,c][a]
    meta = dict(arm=a,draw=i,view=v)
    rows = []
    for j in TEST:
        target = z[j,c][a]
        scores = fixed_length(x,target,prep[i,'query'],prep[j,c],n)
        fixed = float(scores[q,t])
        slide = float(scores[q,:].max())
        both = float(scores.max())
        blind = float(picks[a,i,c,j]['score'])
        assert fixed<=slide<=both<=blind+TOL
        rows.append(dict(**meta,target=j,fixed=fixed,slide=slide,both=both,blind=blind))
    d = meta.copy()
    for k in STAGES:
        own = rows[i-24][k]
        other = [r[k] for r in rows if r['target']!=i]
        top = max([own]+other)
        d[k+'_own'] = own
        d[k+'_other'] = max(other)
        d[k+'_margin'] = own-max(other)
        d[k+'_rank'] = 1+sum(s>=own for s in other)
        d[k+'_tie'] = int(sum(r[k]==top for r in rows)>1)
    d['r'], planted = exact(x,y,q,t,n)
    assert abs(planted-d['fixed_own']) < TOL
    d['reverse_score'] = exact(x,z[i,'reverse'+suffix][a],q,t,n)[1]
    d['null_score'] = exact(x,z[i,'null'][a],q,t,n)[1] if v=='A' else ''
    d['noise_r'] = exact(z[i,'qnoise'][a],z[i,'tnoise'][a],q,t,n)[0] if v=='A' else ''
    best = picks[a,i,c,i]
    b,e,k = map(int,(best['q'],best['t'],best['length']))
    d['near_score'] = near_score(x,y,q,t,n)
    assert planted-TOL<=d['near_score']<=d['blind_own']+TOL
    d['within'] = int(max(abs(b-q),abs(e-t),abs(b+k-q-n),abs(e+k-t-n))>2)
    d['outside'] = int(d['near_score']<=d['blind_other'])
    d['threshold'] = int(d['near_score']<=limit)
    d['local'] = int(not (d['within'] or d['outside']))
    d['declared_local'] = d['local']*(1-d['threshold'])
    prior = old[a,i,v]
    assert d['blind_rank']==int(prior['rank'])
    assert all(d[k]==int(prior[k]) for k in ('local','declared_local'))
    return rows,d


def summarize(diag):
    summary = []
    index = {(r['arm'],r['draw'],r['view']):r for r in diag}
    for a in ARMS:
        sets = {}
        for v in SUFFIX:
            block = [index[a,i,v] for i in TEST]
            r = dict(arm=a,view=v)
            groups = {}
            for k in STAGES:
                r[k+'_rank'] = median(x[k+'_rank'] for x in block)
                r[k+'_margin'] = median(x[k+'_margin'] for x in block)
                groups[k] = {x['draw'] for x in block if x[k+'_margin']>0}
            r['r'] = median(x['r'] for x in block)
            r['noise_r'] = median(x['noise_r'] for x in block) if v=='A' else ''
            r['null_win'] = sum(x['fixed_own']>x['null_score'] for x in block) if v=='A' else ''
            groups['order'] = {x['draw'] for x in block if x['fixed_own']>x['reverse_score']}
            for flag in ('within','outside','threshold','local','declared_local'):
                groups[flag] = {x['draw'] for x in block if x[flag]}
            sets[v] = groups
            r.update({k:len(ids) for k,ids in groups.items()})
            summary.append(r)
        shared = {k:set.intersection(*(sets[v][k] for v in SUFFIX)) for k in groups}
        common = {k:'' for k in r}
        common.update(arm=a,view='all')
        common.update({k:len(s) for k,s in shared.items()})
        for last,k in zip(STAGES,STAGES[1:]):
            common[k+'_loss'] = len(shared[last]-shared[k])
            common[k+'_gain'] = len(shared[k]-shared[last])
        summary.append(common)
    return [{k:row.get(k,'') for k in summary[-1]} for row in summary]


def main():
    start = time.process_time()
    paths = [ROOT/f's23-{n}.csv' for n in ('banks','diagnostics','summary')]
    assert not any(p.exists() for p in paths)
    for name,h in HASHES.items():
        assert sha(ROOT/name)==h, name
    z,_,_ = load()
    limits = json.loads((ROOT/'s22-limits.json').read_text())
    with (ROOT/'s22-picks.csv').open(newline='') as f:
        picks = {(x['arm'],int(x['draw']),x['case'],int(x['target'])):x for x in csv.DictReader(f)}
    with (ROOT/'s22-table.csv').open(newline='') as f:
        old = {(x['arm'],int(x['draw']),x['view']):x for x in csv.DictReader(f)}
    assert len(picks)==20832 and len(old)==504
    banks,diag = [],[]
    for a in ARMS:
        prep = {(i,c):span_energy(z[i,c][a]) for i in TEST for c in
                ('query','forward','forward_B','forward_early')}
        for i in TEST:
            for v in SUFFIX:
                rows,d = measure(z,picks,old,limits[a],a,i,v,prep)
                banks.extend(rows)
                diag.append(d)
    summary = summarize(diag)
    assert (len(banks),len(diag),len(summary))==(12096,504,28)
    for p,rows in zip(paths,(banks,diag,summary)):
        save_csv(p,rows)
    cpu = time.process_time()-start
    assert cpu<600 and sum(p.stat().st_size for p in paths)<20*2**20
    print('Checked 12096 bank entries and 504 decisions. CPU seconds',round(cpu,3))
    print('Nonunique top scores by stage', {k:sum(r[k+'_tie'] for r in diag) for k in STAGES})


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    with threadpool_limits(limits=1),np.errstate(divide='raise',over='raise',invalid='raise'):
        main()
