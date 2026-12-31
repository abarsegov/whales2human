"""S91 CPU audit from frozen frame streams. No network, weights or supplied peak times."""
from pathlib import Path
import itertools,statistics,sys,json,csv,time,math,hashlib
import numpy as np
from scipy.spatial.distance import cdist
from scipy.special import betaincinv
from scipy.signal import firwin
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s91_source import panel,sha
from s91_checks import derive_clock,verify_layout
S=88200
NAMES=('Free','Held','Burst')


def gen(d,s):
    return np.random.Generator(np.random.PCG64([26123090 if d<20 or (d,s)==(24,91) else 26123191,d,s]))


def reconstruct(d):
    g=gen(d,1)
    parity=g.integers(2)
    slots=[]
    for sign in (-1,1):
        options=[(x,y) for x,y in itertools.product(range(2),repeat=2)]
        special=sign==2*parity-1
        keep=[pair for pair in options if (pair[0]==pair[1])==special]
        omit=keep[g.integers(2)]
        for x,y in options:
            for _ in range(3 if (x,y)==omit else 4):
                slots.append((sign,x,1-x,y,1-y))
    order=g.permutation(30)
    sign,*labels=np.array(slots)[order].T
    assert (labels[0]==labels[2]).sum()==15 and len(set(sign))==2
    for direction in (-1,1):
        assert sorted(sum((sign==direction)&(labels[0]==x)&(labels[2]==y)) for x,y in options)==[3,4,4,4]
    t=gen(d,2)
    times=[int(t.integers(35000,36501))]
    for interval in t.integers(2850,3251,29):
        times.append(times[-1]+int(interval))
    return dict(sign=sign.tolist(),roles=np.array(labels).tolist(),samples=times)


ARMS='HDJKULWA'
POS=(0,3)
MODES=('Same','Shift')
CLOCKS=('Own','Common')
SCORES=('Query','Assignment')


def check_native(x,k):
    ticks=derive_clock(k)[0]
    off=24000-160*k
    lo,hi=[round(ticks[i]/S)-off for i in [0,-1]]
    power=np.convolve(np.square(x),np.hanning(513),'same')[lo:hi+1]
    cand=np.flatnonzero(power>=power.mean()*4)
    keep=[]
    for i in cand[np.argsort(-power[cand],kind='stable')]:
        if all(abs(i-j)>800 for j in keep):
            keep.append(i)
    return (np.array(sorted(keep),int)+lo+off)*S


def acoustic(x,k,t):
    center=t//S-24000+160*k
    y=x[center[:,None]+np.arange(-768,769)]
    limits=[(2500,3500),(3500,4500),(4500,5500),(5500,6500),(2500,4500),(4500,6500)]
    q=[]
    for band in limits:
        h=firwin(257,band,pass_zero=False,fs=16000)
        z=np.stack([np.convolve(part,h,mode='valid')**2 for part in y])
        q.append((z*np.arange(-640,641)).sum(1)/z.sum(1))
    f=np.stack(q[:4],axis=1)
    return f-f.mean(1)[:,None],(q[-1]-q[-2])[:,None]


def alternate(x,k,t):
    ticks=np.asarray(derive_clock(k)[0])
    out=[]
    for center in t:
        nearby=abs(ticks-center)<=45*16*S
        local=x[nearby].astype(float)
        delta=(ticks[nearby]-center)/(16*S)
        def average(loc):
            w=np.exp(-np.square(delta-loc)/200)
            return np.sum(local*w[:,None],axis=0)/w.sum()
        out.append(average(12)-average(-12))
    return np.stack(out)


def check_numeric(x,base,integer):
    assert np.isfinite(x).all() and np.isfinite(base).all()
    gap=float(np.max(abs(x-base)))
    assert gap<=1e-10,gap
    q=np.rint(x*1e8).astype(np.int64)
    diff=q!=integer
    if diff.any():
        assert np.all(abs(q[diff]-integer[diff])==1)
        boundary=(q[diff]+integer[diff])/2e8
        assert np.all(abs(x[diff]-boundary)<=1.00001e-10)
        assert np.all(abs(base[diff]-boundary)<=1.00001e-10)
    return int(diff.sum()),gap


def independent(left,right):
    result=np.zeros((30,2,2))
    for i,j in itertools.product(range(2),repeat=2):
        delta=left[i].astype(float)-right[j].astype(float)
        result[:,i,j]=np.einsum('ij,ij->i',delta,delta)
    for x in result:
        if x.max():
            x/=x.max()
    return result


def check_rank(z,roles,mode,rows,ok,noise):
    pairs=[(0,0),(1,1)] if mode=='Same' else [(0,1),(1,0)]
    query=[]
    assign=[]
    for a,b in pairs:
        mat=z[a,b]
        for direction in (0,1):
            test=mat if direction==0 else mat.transpose(0,2,1)
            from1,to=(0,2) if direction==0 else (2,0)
            for j in range(2):
                choice=(roles[from1+j]!=roles[to]).astype(int)
                i=np.arange(30)
                query.append(np.sign(test[i,j,1-choice]-test[i,j,choice]))
        truth=roles[:2,None,:]==roles[None,2:,:]
        yes=truth.transpose(2,0,1)
        gain=(mat*~yes).sum((1,2))-(mat*yes).sum((1,2))
        assign.append(np.sign(gain))
    for row,votes in zip(rows,(query,assign)):
        assert int(row['complete'])==int(ok) and int(row['noise'])==noise
        scores=[int(row['q'+str(j)]) for j in range(len(votes))]
        if not ok:
            assert set(scores)=={-1} and int(row['same'])==int(row['ties'])==-1 and not int(row['passed'])
            continue
        data=np.array(votes)
        assert scores==list((data>0).sum(1)*2+(data==0).sum(1))
        same=int((data.min(0)==1).sum())
        assert int(row['same'])==same and int(row['ties'])==int((data==0).sum())
        assert int(row['passed'])==int(min(scores)/60>=.75 and same/30>=.5)


def verify_draw(d,meta,idx,z,pre,seal,rows):
    record0=reconstruct(d)
    assert record0==meta[d]
    labels=np.array(record0['roles'])
    path=ROOT/f's91-chunk-{d:02d}.npz'
    assert sha(path)==seal['files'][path.name]
    bank={}
    viable=[True,True]
    with np.load(path,allow_pickle=False) as f:
        projection=f['projection']
        for c,k,r in np.ndindex(4,2,4):
            j=idx[d,c,k,r]
            record={a:f[f'{j}_{a}'] for a in (['track','wh','ac','h','d','x'] if c<3 else ['track','wh','ac'])}
            bank[c,k,r]=record
            if c<3:
                assert pre['pairs'][j][0]==hashlib.sha256(record['x'].tobytes()).hexdigest()
                assert record['d'].shape==(459,32) and record['h'].shape==(459,1280)
                assert np.array_equal(record['ac'],check_native(record['x'],POS[k]))
                alt=np.einsum('ij,j->i',record['h'].astype(float),projection)
                assert np.max(abs(alt-record['track']))<1e-8
            for m,key in enumerate(['wh','ac']):
                ts=record[key]
                assert np.all(np.diff(ts)>0) and len(ts)==z['counts'][d,m,c,k,r]
                if c<3 and (len(ts)!=30 or any(abs(int(v)-S*t)>560*S for v,t in zip(ts,record0['samples']))):
                    viable[m]=False
    errors=0
    worst=0.
    for m,key in enumerate(('wh','ac')):
        noise=int(z['counts'][d,m,3].min()>=30)
        ready=(z['counts'][d,m,:3]==30).all()
        for c,case in enumerate(NAMES):
            data={}
            if ready:
                t0=np.median(np.array([bank[c,0,r][key] for r in range(4)]),axis=0).astype('int64')
                for k,r in np.ndindex(2,4):
                    v=bank[c,k,r]
                    for w,t in enumerate((v[key],t0)):
                        if viable[m]:
                            ticks=derive_clock(POS[k])[0]
                            assert ticks[0]<=t.min()-720*S and ticks[-1]>=t.max()+720*S
                        feat=[alternate(v[a],POS[k],t) for a in ('h','d')]
                        if m:
                            feat.extend(acoustic(v['x'],POS[k],t))
                        data[k,r,w]=feat+[v[key][:,None]]
            for n,arm in enumerate('HDW' if not m else 'JKULA'):
                a=ARMS.index(arm)
                for w,clock in enumerate(CLOCKS if a<6 else CLOCKS[:1]):
                    score=np.zeros((2,2,30,2,2))
                    if ready:
                        for k,l in np.ndindex(2,2):
                            left=[data[k,j,w][n] for j in [0,1]]
                            right=[data[l,j,w][n] for j in [2,3]]
                            score[k,l]=independent(left,right)
                    q=z['q'][d,a,w,c]
                    err,delta=check_numeric(score,z['val'][d,a,w,c],q)
                    errors+=err
                    worst=max(delta,worst)
                    for mode in MODES:
                        rec=[rows[d,arm,clock,case,mode,kind] for kind in SCORES]
                        check_rank(q,labels,mode,rec,viable[m],noise)
    return errors,worst


def load(n):
    return json.loads((ROOT/('s91-'+n+'.json')).read_text())


def csvdata(n):
    with (ROOT/('s91-'+n+'.csv')).open(newline='') as f:
        return list(csv.DictReader(f))


def bound(n):
    return float(betaincinv(n,25-n,.05)) if n else 0.


def audit_decisions(rows):
    out=load('decisions')
    report=out['arms']
    lines=csvdata('summary')
    assert len(lines)==168
    passed={}
    margins={}
    sets={}
    for row in lines:
        key=tuple(row[n] for n in ['arm','clock','case','mode','score'])
        assert key not in passed
        group=[rows[(d,)+key] for d in range(24)]
        hit={d for d,g in enumerate(group) if g['passed']=='1'}
        valid=[g for g in group if g['complete']=='1']
        assert int(row['complete'])==len(valid) and int(row['noise'])==sum(int(g['noise']) for g in group)
        assert int(row['passed'])==len(hit) and abs(bound(len(hit))-float(row['lower']))<1e-12
        if valid:
            assert abs(float(row['joint'])-statistics.mean(int(g['same'])/30 for g in valid))<1e-12
            q=[int(n)/60 for g in valid for field,n in g.items() if field.startswith('q')]
            assert abs(float(row['rate'])-statistics.mean(q))<1e-12
        else:
            assert not row['joint'] and not row['rate']
        passed[key]=hit
    for arm in ARMS:
        rep=report[arm]
        clocks=CLOCKS if arm not in 'WA' else CLOCKS[:1]
        under=[r for r in lines if r['arm']==arm]
        assert rep['noise']==int(under[0]['noise']) and rep['complete']==int(under[0]['complete'])
        clean=rep['noise']<2 and all(int(r['passed'])<=1 for r in under if r['case']=='Burst')
        assert clean==rep['clean']
        for case,mode in itertools.product(NAMES,MODES):
            group=[passed[arm,clock,case,mode,test] for clock,test in itertools.product(clocks,SCORES)]
            sets[arm,case,mode]=set.intersection(*group)
            assert len(sets[arm,case,mode])==rep['counts'][case+mode]
        allfour=set.intersection(*(sets[arm,c,p] for c,p in itertools.product(NAMES[:2],MODES)))
        assert rep['every']==len(allfour)
        gains=set()
        for d in sets[arm,'Held','Same']:
            def rate(clock,case,test):
                item=rows[d,arm,clock,case,'Same',test]
                return statistics.mean(int(v) for k,v in item.items() if k.startswith('q'))/60
            if min(rate(w,'Held',s)-rate(w,'Free',s) for w,s in itertools.product(clocks,SCORES))>=.15-1e-12:
                gains.add(d)
        assert rep['gain']==sorted(gains)
        margins[arm]=gains
        assert abs(rep['freeLower']-bound(len(sets[arm,'Free','Same'])))<1e-12
    cal=report['U']['clean'] and report['U']['every']>=20
    assert bound(20)>.5
    for arm in 'HDJKUL':
        timer='A' if arm in 'JKUL' else 'W'
        rep=report[arm]
        primary=sets[arm,'Free','Same']
        extra=primary-sets[timer,'Free','Same']
        robust=primary&sets[arm,'Free','Shift']
        candidates=margins[arm]-sets[timer,'Held','Same']
        assert (len(extra),len(robust),sorted(candidates))==(rep['unique'],rep['robust'],rep['qualified'])
        assert abs(rep['gainLower']-bound(len(candidates)))<1e-12
        base=rep['clean'] and cal
        assert rep['validated']==(base and len(primary)>=20)
        assert rep['specific']==(base and report[timer]['clean'] and len(extra)>=20)
        assert rep['transfer']==(base and len(robust)>=20)
        assert rep['carrier']==(base and report[timer]['clean'] and len(primary)<5 and len(candidates)>=20)
    for arm in ARMS:
        checks={c+p:sets[arm,c,p] for c,p in itertools.product(NAMES,MODES)}
        checks['Every']=set.intersection(*(sets[arm,c,p] for c,p in itertools.product(NAMES[:2],MODES)))
        checks['Gain']=margins[arm]
        if arm not in 'WA':
            checks['Qualified']=margins[arm]-sets['W' if arm in 'HD' else 'A','Held','Same']
        assert report[arm]['prefixSuffix']=={name:[sum(int(j<20) for j in v),sum(int(j>=20) for j in v)] for name,v in checks.items()}
    h=report['H']
    joint=len(set(h['qualified'])&set(report['D']['qualified']))
    assert [cal,h['validated'],h['transfer'],h['specific'],h['carrier'],h['carrier'] and report['D']['carrier'] and joint>=20,joint]==[
        out[k] for k in ['calibration','primary','robust','specific','carrier','shared','overlap']]


def main():
    start=time.process_time()
    seal,pre,lock,ledger=[load(n) for n in ['seal','preflight','lock','ledger']]
    assert seal['truth']==ledger['truth']==sha(ROOT/'s91-truth.json')
    assert seal['preflight']==lock['preflight']==sha(ROOT/'s91-preflight.json')
    assert lock['seal']==sha(ROOT/'s91-seal.json') and lock['scores']==sha(ROOT/'s91-scores.npz')
    assert ledger['lock']==sha(ROOT/'s91-lock.json')
    assert all(sha(ROOT/n)==v for n,v in {**pre['scripts'],**ledger['files']}.items())
    inv=json.loads((ROOT/'s90-stop.json').read_text())
    prior=json.loads((ROOT/'s90-preflight.json').read_text())
    assert sha(ROOT/'s90-stop.json')=='deb997d871c2a18df3fbb5531a10625c71c994498bc8cd7b782f829322056c96'
    assert sha(ROOT/'s90-preflight.json')==inv['preflight']
    assert len(inv['files'])==20
    for d,item in enumerate(inv['files']):
        assert item['path']==f's90-chunk-{d:02d}.npz'
        assert item['sha256']==seal['files'][f's91-chunk-{d:02d}.npz']
    idx=gen(24,91).permutation(768).reshape(24,4,2,4)
    assert all(pre['pairs'][j]==prior['pairs'][j] for j in idx[:20].ravel())
    for h in range(2):
        values={v[h] for v in prior['pairs']+prior['engineering']}
        assert all(pre['pairs'][i][h] not in values for i in idx[20:].ravel())
    truth=load('truth')
    assert np.array_equal(idx,truth['index'])
    with np.load(ROOT/'s91-scores.npz',allow_pickle=False) as f:
        z={k:f[k] for k in f.files}
    assert np.array_equal(z['q'],np.rint(z['val']*1.e8)) and not np.any(z['val'][:,6:,1])
    rows={}
    for kind in SCORES:
        for v in csvdata(kind.lower()):
            key=(int(v['draw']),v['arm'],v['clock'],v['case'],v['mode'],kind)
            assert key not in rows
            rows[key]=v
    assert len(rows)==4032
    diff=0
    worst=0.
    for d in range(24):
        n,err=verify_draw(d,truth['settings'],idx,z,pre,seal,rows)
        diff+=n
        worst=max(worst,err)
    audit_decisions(rows)
    print('PASS reconstructed distances and decisions. Boundary cases',diff,'max discrepancy',worst,'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()

