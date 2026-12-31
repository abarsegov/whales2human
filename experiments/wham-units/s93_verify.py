"""Independent S93 compact replay. No imports from the primary pipeline."""
from pathlib import Path
import csv
import hashlib
import json
import math
import numpy as np
ROOT=Path(__file__).resolve().parent
ARMS='HDJKUEWA'
SETS='PBS'
POSITIONS=(0,3,256,259)


def sha(n):
    return hashlib.sha256((ROOT/n).read_bytes()).hexdigest()


def obj(n):
    return json.loads((ROOT/n).read_bytes())


def table(n):
    with (ROOT/n).open('r',encoding='utf8') as f:
        return list(csv.DictReader(f))


def check_hashes():
    gate=obj('s93-ledger.json')
    lock=obj('s93-lock.json')
    assert sha('s93-lock.json')==gate['lock']
    assert sha('s93-moments.npz')==lock['moments']
    assert sha('s89-truth.json')==gate['truth']==obj('s89-seal.json')['truth']
    assert sha('s89-ledger.json')=='47e5b862490105ec328d28f3bd5ba1eeb16e679b8274f554ad4d71af33d0919b'
    for n,h in {**gate['files'],**lock['sources'],**lock['code']}.items():
        assert sha(n)==h,n


def rebuild(p,z,t,q):
    # Weighted variance via half of the pairwise mean squared difference
    out=np.zeros(q.shape,dtype=float)
    total=p.sum(-1)
    for i in range(5):
        for j in range(i):
            out[:,:4]+=p[...,i]*p[...,j]*(i-j)**2
    out[:,:4]=np.sqrt(out[:,:4])/np.where(total>0,total,1)*(2560/147)
    for i in range(4):
        for j in range(i):
            out[:,4]+=(z[...,i]-z[...,j])**2
    out[:,4]=np.sqrt(out[:,4])/64
    out[:,5]=np.sqrt(z[...,5]/256)
    for v in range(8):
        residual=(t[:,:,:,v]+(POSITIONS[v//2]*160-24000)*88200)%24576000
        out[:,6:,:,v]=np.minimum(residual,24576000-residual)/1411200
    err=abs(out*1e6-q).max()
    assert err<=.500001 and np.isfinite(out).all()
    return err


def independently_count(x,ids,roles):
    # Construct each comparison in chronological order and accumulate sets.
    sets=[{},{}]
    stats=dict.fromkeys(('all','diagonal','whole','fractional','cross','k0','k3','k256','k259','ties'),0)
    minpoints=[1<<30]*2
    perfect=True
    for v in range(8):
        for w in range(8):
            i=ids[v%2]
            j=ids[w%2]
            left=np.flatnonzero(abs(roles[i])<.01)
            right=np.flatnonzero(abs(roles[j])>.01)
            diff=x[w,right][None,:]-x[v,left][:,None]
            signs=(np.sign(roles[i[left]])[:,None]==np.sign(roles[j[right]])[None,:])
            assert diff.size==224 and signs.sum()==112
            perfect=perfect and bool(diff.min()>0)
            key=(i[left,None]*30+j[right][None,:])
            twice=np.sign(diff)+1
            val=int(twice[signs].sum())
            stats['ties']+=int((twice[signs]==1).sum())
            stats['all']+=val
            if v==w:
                mode='diagonal'
                stats['k'+str(POSITIONS[v//2])]+=val
            elif (v-w)%2:
                mode='cross'
            elif abs(v-w)==4:
                mode='whole'
            else:
                mode='fractional'
            stats[mode]+=val
            for b in range(2):
                sel=(diff>0) & signs if b==0 else diff>0
                ok=set(key[sel].tolist())
                if v==w:
                    sets[b]['diag']=ok if v==0 else sets[b]['diag'] & ok
                    sets[b]['worst']=min(sets[b].get('worst',999),val)
                sets[b]['full']=ok if v==w==0 else sets[b]['full'] & ok
                minpoints[b]=min(minpoints[b],val if b==0 else int(twice.sum()))
    return dict(**stats,perfect=int(perfect),min2=minpoints[0],strict=len(sets[0]['full']),
                passed=int(minpoints[0]>=168 and len(sets[0]['full'])>=56),
                diag_pass=int(sets[0]['worst']>=168 and len(sets[0]['diag'])>=56),
                all_signs=int(minpoints[1]>=336 and len(sets[1]['full'])>=112))


def lower(p):
    if p==0:
        return 0.
    a,b=0.,1.
    for _ in range(65):
        f=(a+b)/2
        tail=sum(math.comb(24,j)*f**j*(1-f)**(24-j) for j in range(p,25))
        if tail<.05:
            a=f
        else:
            b=f
    return round((a+b)/2,9)


def main():
    check_hashes()
    truth=obj('s89-truth.json')['settings']
    with np.load(ROOT/'s93-moments.npz',allow_pickle=False) as z:
        p,q,t,n=[z[k] for k in ('powers','q','peaks','counts')]
        err=rebuild(p,z['native'],t,q)
    assert q.shape==(24,8,3,8,30) and (n[:,:,:3]==30).all()
    report=obj('s93-gates.json')
    for m,det in enumerate(('wh','ac')):
        vals=n[:,m,3].ravel().tolist()
        assert report['noise'][det]==dict(minimum=min(vals),maximum=max(vals),total=sum(vals),
            views30=sum(v>=30 for v in vals),draws=sum(min(v)>=30 for v in n[:,m,3].tolist()))
    rows=table('s93-draws.csv')
    summaries=table('s93-summary.csv')
    assert len(rows)==576 and len(summaries)==24
    for d in range(24):
        for r in (0,1):
            delta=t[d,:,:,r::2]/88200-truth[d][r]['samples']
            assert np.max(abs(delta))<=560
        assert truth[d][0]['u']==truth[d][1]['u']
        ids=[np.array(v['ids']) for v in truth[d]]
        roles=np.array(truth[d][0]['u'])
        for i,a in enumerate(ARMS):
            for j,c in enumerate(SETS):
                row=rows[d*24+3*i+j]
                ref=independently_count(q[d,i,j],ids,roles)
                assert row==dict(draw=str(d),arm=a,panel=c,**{k:str(v) for k,v in ref.items()}),(d,a,c)
    passed={}
    for i,a in enumerate(ARMS):
        for j,c in enumerate(SETS):
            rec=summaries[i*3+j]
            block=rows[i*3+j::24]
            assert rec['arm']==a and rec['panel']==c
            def total(k):
                return sum(int(r[k]) for r in block)
            for k in ('passed','diag_pass','all_signs','perfect','ties'):
                assert total(k)==int(rec[k])
            assert int(rec['strict_pass'])==sum(int(r['strict'])>=56 for r in block)
            assert int(rec['auc_pass'])==sum(int(r['min2'])>=168 for r in block)
            assert int(rec['zero_weights'])==(int((~p[:,i,j].any(-1)).sum()) if i<4 else 0)
            for key,size in [('all',64),('diagonal',8),('whole',8),('fractional',16),('cross',32),
                             ('k0',2),('k3',2),('k256',2),('k259',2)]:
                assert abs(float(rec[key])-total(key)/(5376*size))<5.1e-9
            assert abs(float(rec['reverse'])+total('all')/(5376*64)-1)<5.1e-9
            assert abs(float(rec['mean_min'])-total('min2')/5376)<5.1e-9
            assert abs(float(rec['mean_strict'])-total('strict')/24)<5.1e-7
        p0,b0,s0=[int(y['passed']) for y in summaries[3*i:3*i+3]]
        n0=report['noise']['wh' if a in 'HDW' else 'ac']['draws']
        lo=lower(p0)
        passed[a]=dict(P=p0,B=b0,S=s0,N=n0,lower95=lo,numerical=p0>=20 and lo>.5 and max(b0,s0,n0)<2)
    assert passed==report['arms']
    phase=all(passed[a]['P']<20 for a in 'WA')
    assert report['phase_safeguard']==phase and report['calibration']==passed['U']['numerical']
    assert report['supported']==(phase and all(passed[a]['numerical'] for a in 'UH'))
    print('PASS S93 independent 138240 widths, 576 rows, 24 summaries and gates. Max rounding residual',err)


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Use assertions')
    main()
