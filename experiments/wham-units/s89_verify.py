"""S89 CPU audit from frozen frame streams. No network, weights or supplied peak times."""
from pathlib import Path
import itertools,statistics,sys,json,csv,time,math,hashlib
import numpy as np
from scipy.spatial.distance import cdist
from scipy.special import betaincinv
from scipy.signal import firwin
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s89_source import panel,sha
from s89_checks import derive_clock,verify_layout
S=88200
NAMES=('Probe','Binary','Burst','Noise')


def gen(d,s):
    return np.random.Generator(np.random.PCG64([26123089,d,s]))


def reconstruct(d,r):
    u=np.concatenate([np.array([sign*b for b in [1/1024]*7+[i/30 for i in range(1,16,2)]]) for sign in (-1,1)])
    v=gen(d,1).permutation(u)
    ids=gen(d,2).permutation(np.arange(30)) if r else np.arange(30)
    g=gen(d,3+r*100)
    start=int(g.integers(35000,36501))
    times=[start]
    for gap in g.integers(2850,3251,size=29):
        times.append(times[-1]+int(gap))
    return dict(u=v.tolist(),ids=ids.tolist(),samples=times)



ARMS='HDJKUL'
POS=(0,3,256,259)
ORDER=('Same','Short','Whole','Long')
TARGET=((0,1,2,3),(1,0,3,2),(2,3,0,1),(3,2,1,0))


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


def localization(a,b):
    left,right=cdist(a,a),cdist(b,b)
    z=np.sort(abs(left-right),axis=1)
    rel=z[:,15]/(max(left.max(),right.max()) or 1.)
    norm=lambda x: np.sqrt((x*x).sum(1))
    direct=norm(a-b)/(max(norm(a).max(),norm(b).max()) or 1.)
    return np.array([rel,direct])


def neighbors(a,b):
    values=np.array([np.sqrt(((b-x)**2).sum(1)) for x in a])
    return values/(np.max(values) or 1.)


def verify_row(row,q,truth,ids,ok,noise):
    assert (int(row['noise']),int(row['complete']))==(noise,int(ok))
    near=q.ndim==3
    n=1680 if near else 112
    actual=[int(row['q'+str(j)]) for j in range(8)]
    if not ok:
        assert actual==[-1]*8 and row['same']==row['ties']=='-1' and row['passed']=='0'
        return
    u=np.array(truth)
    same=np.sign(u)
    probe=np.abs(u)<.01
    hits=[]
    for j,scores in enumerate(q):
        one=ids[j%2]
        other=ids[1-j%2]
        source=np.empty(30,int)
        source[one]=np.arange(30)
        target=np.empty(30,int)
        target[other]=np.arange(30)
        win=[]
        for x in range(30):
            group=same==same[x]
            if near:
                candidates=scores[source[x],target]
                close=candidates[group&(probe==probe[x])]
                far=candidates[group&(probe!=probe[x])]
                win.extend((far[:,None]-close).ravel())
            elif probe[x]:
                win.extend(scores[source[x]]-scores[source[group&~probe]])
        hits.append(np.sign(win))
    y=np.array(hits)
    assert y.shape==(8,n)
    wins=2*(y>0).sum(1)+(y==0).sum(1)
    joint=int((y.min(0)==1).sum())
    assert actual==list(wins)
    assert joint==int(row['same']) and int(row['ties'])==int((y==0).sum())
    assert int(row['passed'])==int(min(wins)>=1.5*n and joint>=n/2)


def verify_draw(d,meta,idx,z,pre,seal,rows):
    records=[reconstruct(d,r) for r in (0,1)]
    assert records==meta[d]
    u=records[0]['u']
    ids=[rec['ids'] for rec in records]
    path=ROOT/f's89-chunk-{d:02d}.npz'
    assert sha(path)==seal['files'][path.name]
    bank={}
    viable=[True,True]
    with np.load(path,allow_pickle=False) as f:
        projection=f['projection']
        for c,k,r in np.ndindex(4,4,2):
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
                assert np.all(np.diff(ts)>0) and len(ts)==z['counts'][d,m,c,k*2+r]
                if c<3 and (len(ts)!=30 or any(abs(int(v)-S*t)>560*S for v,t in zip(ts,records[r]['samples']))):
                    viable[m]=False
    errors=0
    worst=0.
    for m,key in enumerate(('wh','ac')):
        fixed,free={},{}
        if np.all(z['counts'][d,m,:3]==30):
            for c,k,r in np.ndindex(3,4,2):
                entry=bank[c,k,r]
                for output,t in [(fixed,bank[1,0,r][key]),(free,entry[key])]:
                    if viable[m]:
                        ticks=derive_clock(POS[k])[0]
                        assert ticks[0]<=t.min()-720*S and ticks[-1]>=t.max()+720*S
                    parts=[alternate(entry[a],POS[k],t) for a in ['h','d']]
                    if m:
                        parts.extend(acoustic(entry['x'],POS[k],t))
                    output[c,k,r]=parts
        for a in ([0,1] if not m else [2,3,4,5]):
            arm=ARMS[a]
            noise=int(all(v>=30 for v in z['counts'][d,m,3]))
            for p,mode in enumerate(ORDER):
                loc=np.zeros((2,2,8,30))
                rer=np.zeros((3,8,30,30))
                for i,j in enumerate(TARGET[p]):
                    if not fixed:
                        break
                    for r in range(2):
                        ix=i*2+r
                        f=a-2*m
                        for n,c in enumerate([0,2]):
                            loc[n,:,ix]=localization(fixed[c,i,r][f],fixed[1,j,r][f])
                        for c in range(3):
                            rer[c,ix]=neighbors(free[c,i,r][f],free[c,j,1-r][f])
                x=z['localq'][d,a,:,p]
                y=z['foreignq'][d,a,:,p]
                for z0,z1,z2 in [(loc,z['pair'][d,a,:,p],x),(rer,z['cross'][d,a,:,p],y)]:
                    num,gap=check_numeric(z0,z1,z2)
                    worst=max(worst,gap)
                    errors+=num
                for n,case in enumerate(('Edit','Null')):
                    for b,kind in enumerate(('Rel','Direct')):
                        verify_row(rows[d,arm,mode,case,kind],x[n,b],u,ids,viable[m],noise)
                for n,case in enumerate('PBS'):
                    verify_row(rows[d,arm,mode,case,'Near'],y[n],u,ids,viable[m],noise)
    return errors,worst


def load(n):
    return json.loads((ROOT/('s89-'+n+'.json')).read_text())


def csvdata(n):
    with (ROOT/('s89-'+n+'.csv')).open(newline='') as f:
        return list(csv.DictReader(f))


def bound(n):
    return float(betaincinv(n,25-n,.05)) if n else 0.


def audit_decisions(rows):
    summaries=csvdata('summary')
    result=load('decisions')
    assert len(summaries)==168
    keys=set()
    for s in summaries:
        key=tuple(s[x] for x in ['arm','mode','case','score'])
        assert key not in keys
        keys.add(key)
        records=[rows[(d,)+key] for d in range(24)]
        complete=[v for v in records if v['complete']=='1']
        successes=sum(int(v['passed']) for v in records)
        assert successes==int(s['passed']) and abs(bound(successes)-float(s['lower']))<=1e-12
        assert int(s['noise'])==sum(int(v['noise']) for v in records)
        assert len(complete)==int(s['complete'])
        for stat,js in [('auc',range(8)),('middle',range(2,6)),('outer',[0,1,6,7]),('joint',None)]:
            if not complete:
                assert not s[stat]
                continue
            n=1680 if key[-1]=='Near' else 112
            entries=[int(r['q'+str(k)])/(2*n) for r in complete for k in js] if js else [int(r['same'])/n for r in complete]
            assert abs(statistics.mean(entries)-float(s[stat]))<1e-12
    report={}
    for arm in ARMS:
        group=[s for s in summaries if s['arm']==arm]
        n=int(group[0]['noise'])
        clean=not (n>1 or any(int(s['passed'])>1 for s in group if s['case'] in ['B','S','Null']))
        state=result['arms'][arm]
        assert state['complete']==int(group[0]['complete']) and state['noise']==n and state['clean']==clean
        tally=np.zeros(4,int)
        both=unpaired=every=0
        core=[]
        for d in range(24):
            def get(m,case='P',kind='Near'):
                return rows[d,arm,m,case,kind]
            unpaired+=int(all(get(m)['passed']=='1' for m in ORDER))
            passed=[all(get(m,'Edit',k)['passed']=='1' for k in ['Rel','Direct']) for m in ORDER]
            tally+=passed
            every+=int(all(passed))
            if not (passed[0] and passed[2]):
                continue
            both+=1
            gaps=[]
            for k in ('Rel','Direct'):
                def auc(m,ix):
                    return sum(int(get(m,'Edit',k)['q'+str(j)]) for j in ix)/(224*len(ix))
                for m,ix in [('Short',range(8)),('Long',[0,1,6,7]),('Long',[2,3,4,5])]:
                    gaps.append(auc('Whole',ix)-auc(m,ix))
            if min(gaps)>=.15-1e-12:
                core.append(d)
        assert state['paired']==dict(zip(ORDER,tally)) and both==state['both'] and every==state['allFour']
        assert state['core']==core and state['unpaired']==unpaired
        assert abs(bound(len(core))-state['lower'])<1e-12 and abs(bound(unpaired)-state['unpairedLower'])<1e-12
        phase=clean and len(core)>=20 and max(tally[1],tally[3])<=4
        assert phase==state['phase']
        report[arm]=state
    assert bound(20)>.5
    h,u,d=[report[a] for a in 'HUD']
    cal=u['clean'] and u['allFour']>=20
    base=cal and h['clean'] and h['paired']['Same']>=20
    primary=base and h['phase']
    shared=len(set(h['core']).intersection(d['core']))
    c=cal and u['unpaired']>=20
    assert [cal,base,primary,shared,primary and d['phase'] and shared>=20,c,c and h['clean'] and h['unpaired']>=20]==[
        result[k] for k in ['calibration','baseline','primary','common','shared','crossCalibration','crossH']]


def main():
    start=time.process_time()
    seal,pre,lock,ledger=[load(n) for n in ['seal','preflight','lock','ledger']]
    assert seal['truth']==ledger['truth']==sha(ROOT/'s89-truth.json')
    assert seal['preflight']==lock['preflight']==sha(ROOT/'s89-preflight.json')
    assert lock['seal']==sha(ROOT/'s89-seal.json') and lock['scores']==sha(ROOT/'s89-scores.npz')
    assert ledger['lock']==sha(ROOT/'s89-lock.json')
    assert all(sha(ROOT/n)==v for n,v in {**pre['scripts'],**ledger['files']}.items())
    idx=gen(24,91).permutation(768).reshape(24,4,4,2)
    truth=load('truth')
    assert np.array_equal(idx,truth['index'])
    with np.load(ROOT/'s89-scores.npz',allow_pickle=False) as f:
        z={k:f[k] for k in f.files}
    assert np.array_equal(z['localq'],np.rint(z['pair']*1.e8))
    assert np.array_equal(z['foreignq'],np.rint(z['cross']*1.e8))
    dr=csvdata('draws')+csvdata('cross')
    rows={(int(v['draw']),v['arm'],v['mode'],v['case'],v['score']):v for v in dr}
    assert len(rows)==len(dr)==4032
    diff=0
    worst=0.
    for d in range(24):
        n,err=verify_draw(d,truth['settings'],idx,z,pre,seal,rows)
        diff+=n
        worst=max(worst,err)
    audit_decisions(rows)
    print('PASS reconstructed contrasts and decisions. Boundary cases',diff,'max discrepancy',worst,'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()
