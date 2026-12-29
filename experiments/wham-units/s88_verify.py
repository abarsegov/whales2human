"""S88 CPU audit from frozen frame streams. No network, weights or supplied peak times."""
from pathlib import Path
import itertools,statistics,sys,json,csv,time,math,hashlib
import numpy as np
from scipy.spatial.distance import cdist
from scipy.special import betaincinv
from scipy.signal import firwin
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s88_source import panel,sha
from s80_checks import derive_clock,verify_layout
S=88200
NAMES=('Probe','Binary','Burst','Noise')


def gen(d,s):
    return np.random.Generator(np.random.PCG64([26122988,d,s]))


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
TAGS=('Total','FixedB','FixedP','TimeB','TimeP','Cross','CrossFixed','NullTotal','NullFixed','NullTime')
SOLO=('Single','OneBinary','OneBurst')
SETS=[('pp','bb'),('pb','bb'),('pp','bp'),('bp','bb'),('pp','pb'),
      ('pp','oo'),('po','oo'),('ss','bb'),('sb','bb'),('bs','bb')]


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


def effect(z):
    # Simple effects evaluated at both donor times. Columns are squared norms and cross term.
    x=z['pp']-z['bb']
    y=z['pb']-z['bp']
    f=(x+y)/2
    t=(x-y)/2
    i=(z['pp']-z['pb'])-(z['bp']-z['bb'])
    def norm(a):
        return np.einsum('ij,ij->i',a,a)
    return np.array([norm(f),norm(t),norm(i),2*np.einsum('ij,ij->i',f,t),norm(x)]).T


def values(z):
    distances={name:cdist(x,x) for name,x in z.items()}
    result=[]
    for left,right in SETS:
        x,y=z[left],z[right]
        d,e=distances[left],distances[right]
        mx=max(d.max(),e.max()) or 1.
        rel=np.sort(abs(d-e),axis=1)[:,15]/mx
        norm=lambda x:np.sqrt((x*x).sum(axis=1))
        direct=norm(x-y)/(max(norm(x).max(),norm(y).max()) or 1.)
        result.extend((rel,direct))
    for key in ('pp','bb','ss'):
        a=distances[key]
        result.append(-np.sum(a*a,axis=0)/(29*(a.max()**2 or 1.)))
    return np.stack(result),effect(z)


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


def row_check(v,u,ids,eligible,z):
    assert int(z['complete'])==int(eligible)
    if not eligible:
        assert all(int(z[t])==-1 for t in ('q0','q1','q2','q3','same','ties')) and int(z['passed'])==0
        return
    wins=[]
    credited=[]
    tied=0
    for j,scores in enumerate(v):
        scores=dict(zip(ids[j%2],scores))
        correct=set()
        ties=0
        n=0
        for i,j0 in itertools.permutations(range(30),2):
            if abs(u[i])==1/1024 and abs(u[j0])>1/1024 and u[i]*u[j0]>0:
                n+=1
                if scores[i]>scores[j0]:
                    correct.add((i,j0))
                elif scores[i]==scores[j0]:
                    ties+=1
        assert n==112
        tied+=ties
        wins.append(correct)
        credit=2*len(correct)+ties
        assert credit==int(z['q'+str(j)])
        credited.append(credit)
    same=len(set.intersection(*wins))
    assert same==int(z['same']) and tied==int(z['ties'])
    assert int(z['passed'])==int(min(credited)/224>=.75 and same/112>=.5)


def close(x,y):
    if y is None:
        assert x=='' or x is None
    else:
        assert math.isclose(float(x),float(y),abs_tol=1e-9,rel_tol=1e-8),(x,y)


def component_check(p,mask,row):
    f,t,i,d,tot=[math.fsum(a) for a in p[mask].T]
    n=int(mask.sum())
    close(row['F'],math.sqrt(f/n))
    close(row['T'],math.sqrt(t/n))
    close(row['total'],math.sqrt(tot/n))
    for name,y in [('ratio',f),('interaction',i),('cross',d)]:
        value=None if f+t==0 else y/(f+t)
        close(row[name],math.sqrt(value) if value is not None and name=='interaction' else value)

def verify_draw(d,meta,idx,z,pre,seal,rows,comp):
    records=[reconstruct(d,r) for r in (0,1)]
    assert records==meta[d]
    u=records[0]['u']
    ids=[rec['ids'] for rec in records]
    path=ROOT/f's88-chunk-{d:02d}.npz'
    assert sha(path)==seal['files'][path.name]
    bank={}
    viable=[True,True]
    with np.load(path,allow_pickle=False) as f:
        projection=f['projection']
        for c,k,r in np.ndindex(4,2,2):
            j=idx[d,c,k,r]
            record={a:f[f'{j}_{a}'] for a in (['track','wh','ac','h','d','x'] if c<3 else ['track','wh','ac'])}
            bank[c,k,r]=record
            if c<3:
                assert pre['pairs'][j][0]==hashlib.sha256(record['x'].tobytes()).hexdigest()
                assert record['d'].shape==(459,32) and record['h'].shape==(459,1280)
                assert np.array_equal(record['ac'],check_native(record['x'],192*k))
                alt=np.einsum('ij,j->i',record['h'].astype(float),projection)
                assert np.max(abs(alt-record['track']))<1e-8
            for m,key in enumerate(['wh','ac']):
                ts=record[key]
                assert np.all(np.diff(ts)>0) and len(ts)==z['counts'][d,m,c,k*2+r]
                if c<3 and (len(ts)!=30 or any(abs(int(v)-S*t)>560*S for v,t in zip(ts,records[r]['samples']))):
                    viable[m]=False
    errors=0
    worst=0.
    for a,arm in enumerate(ARMS+'WA'):
        m=0 if arm in ('H','D','W') else 1
        noise=int(min(z['counts'][d,m,3])>=30)
        eligible=viable[m]
        if arm in 'WA':
            row=rows[d,arm,'Movement','Timing']
            assert int(row['noise'])==noise
            row_check(z['moves'][d,m],u,ids,eligible,row)
            continue
        for n,tag in enumerate(TAGS+SOLO):
            for h,kind in enumerate(('Rel','Direct') if n<10 else ('Centrality',)):
                row=rows[d,arm,tag,kind]
                assert int(row['noise'])==noise
                row_check(z['q'][d,a,:,n*2+h if n<10 else n+10],u,ids,eligible,row)
        if eligible:
            for j in range(4):
                for group in ['edited','anchor']:
                    assert (d,arm,j,group) in comp
    for m,key in enumerate(['wh','ac']):
        if not np.all(z['counts'][d,m,:3]==30):
            assert not z['moves'][d,m].any()
            continue
        for k,r in np.ndindex(2,2):
            j=k*2+r
            at={'p':(0,k,r),'b':(1,k,r),'s':(2,k,r),'o':(1,1-k,r)}
            shift=abs(bank[0,k,r][key]-bank[1,k,r][key])
            assert np.array_equal(shift,z['moves'][d,m,j])
            recon={name:{} for name in ('JKUL' if m else 'HD')}
            for code in sorted(set(itertools.chain.from_iterable(SETS))):
                pos=at[code[0]]
                wave=bank[pos]
                t=bank[at[code[1]]][key]
                slot=192*pos[1]
                first,second='JK' if m else 'HD'
                recon[first][code]=alternate(wave['h'],slot,t)
                recon[second][code]=alternate(wave['d'],slot,t)
                if m:
                    recon['U'][code],recon['L'][code]=acoustic(wave['x'],slot,t)
            for arm,items in recon.items():
                a=ARMS.index(arm)
                scores,p=values(items)
                count,err=check_numeric(scores,z['val'][d,a,j],z['q'][d,a,j])
                errors+=count
                worst=max(worst,err)
                np.testing.assert_allclose(p,z['powers'][d,a,j],atol=1e-9,rtol=1e-9)
                if viable[m]:
                    mask=np.abs(np.asarray(u)[ids[r]])==1/1024
                    for lab,keep in [('edited',mask),('anchor',~mask)]:
                        component_check(p,keep,comp.pop((d,arm,j,lab)))
    return errors,worst


def load(n):
    return json.loads((ROOT/('s88-'+n+'.json')).read_text())


def csvdata(n):
    with (ROOT/('s88-'+n+'.csv')).open(newline='') as f:
        return list(csv.DictReader(f))


def bound(n):
    return float(betaincinv(n,25-n,.05)) if n else 0.


def audit_decisions(rows,components):
    summary=csvdata('summary')
    assert len(summary)==140
    hits={}
    for z in summary:
        code=z['arm'],z['case'],z['kind']
        assert code not in hits
        pool=[rows[(d,*code)] for d in range(24)]
        yes={d for d,v in enumerate(pool) if int(v['passed'])}
        hits[code]=yes
        valid=[v for v in pool if int(v['complete'])]
        n=len(valid)
        assert len(yes)==int(z['hits']) and n==int(z['complete']) and sum(int(v['noise']) for v in pool)==int(z['noise'])
        close(z['lower'],bound(len(yes)))
        q=[[int(v[f'q{j}']) for v in valid] for j in range(4)]
        for j in range(4):
            close(z['view'+str(j)],sum(q[j])/(224*n) if n else None)
        close(z['mean'],sum(map(sum,q))/(896*n) if n else None)
        close(z['joint'],sum(int(v['same']) for v in valid)/(112*n) if n else None)
        close(z['ties'],sum(int(v['ties']) for v in valid)/(448*n) if n else None)
    result=load('decisions')
    report=result['arms']
    joint={(a,k):hits[a,k,'Rel'].intersection(hits[a,k,'Direct']) for a in ARMS for k in TAGS}
    for a in ARMS:
        v=report[a]
        cover=sum(int(rows[d,a,'Total','Rel']['complete']) for d in range(24))
        noise=sum(int(rows[d,a,'Total','Rel']['noise']) for d in range(24))
        ok=cover>=20 and noise<20
        clean=ok and all(len(hits[a,t,k])<20 for t in TAGS[-3:] for k in ('Rel','Direct'))
        sing=ok and all(len(hits[a,t,'Centrality'])<20 for t in SOLO[1:])
        assert (cover,noise,clean,sing)==(v['complete'],v['noise'],v['controls'],v['singleControls'])
        assert v['single']==(sing and len(hits[a,'Single','Centrality'])>=20)
        cases=v['cases']
        for tag in TAGS:
            n=len(joint[a,tag])
            assert cases[tag]['n']==n and cases[tag]['passed']==(clean and n>=20 and bound(n)>.5)
            close(cases[tag]['lower'],bound(n))
        for lab,gate,tag in [('donors','consistent','FixedP'),('cross','robust','CrossFixed')]:
            n=len(joint[a,'FixedB']&joint[a,tag])
            assert n==v[lab] and v[gate]==(n>=20 and clean)
        for g in ('anchor','edited'):
            for k in ['F','T','ratio','interaction','cross','total']:
                arr=[float(t[k]) for t in components if t['arm']==a and t['group']==g and t[k]!='']
                close(v['medians'][g][k],statistics.median(arr) if arr else None)
        ratios=[]
        for d in range(24):
            z=[float(t['ratio']) for t in components if t['arm']==a and t['group']=='edited' and int(t['draw'])==d and t['ratio']!='']
            if len(z)==4:
                ratios.append(min(z))
        assert v['ratiosDefined']==len(ratios) and v['magnitude']==sum(y>=.75 for y in ratios)
        close(v['minRatioMedian'],statistics.median(ratios) if ratios else None)
    cal=report['U']['single'] and all(report['U']['cases'][t]['passed'] for t in ('Total','FixedB','FixedP','CrossFixed'))
    base=cal and report['H']['cases']['FixedB']['passed']
    n=len(joint['H','FixedB']&joint['D','FixedB'])
    assert (cal,base,n,base and n>=20 and report['D']['controls'])==(result['calibration'],result['primary'],result['overlap'],result['shared'])


def main():
    start=time.process_time()
    seal,pre,lock,ledger=[load(n) for n in ['seal','preflight','lock','ledger']]
    assert seal['truth']==ledger['truth']==sha(ROOT/'s88-truth.json')
    assert seal['preflight']==lock['preflight']==sha(ROOT/'s88-preflight.json')
    assert lock['seal']==sha(ROOT/'s88-seal.json') and lock['scores']==sha(ROOT/'s88-scores.npz')
    assert ledger['lock']==sha(ROOT/'s88-lock.json')
    assert all(sha(ROOT/n)==v for n,v in {**pre['scripts'],**ledger['files']}.items())
    idx=gen(24,91).permutation(384).reshape(24,4,2,2)
    truth=load('truth')
    assert np.array_equal(idx,truth['index'])
    with np.load(ROOT/'s88-scores.npz',allow_pickle=False) as f:
        z={k:f[k] for k in f.files}
    assert np.array_equal(z['q'],np.rint(z['val']*1.e8))
    dr=csvdata('draws')
    rows={(int(v['draw']),v['arm'],v['case'],v['kind']):v for v in dr}
    raw=csvdata('components')
    comp={(int(v['draw']),v['arm'],int(v['view']),v['group']):v for v in raw}
    assert len(rows)==len(dr)==3360 and len(raw)==len(comp)
    diff=0
    worst=0.
    for d in range(24):
        n,err=verify_draw(d,truth['settings'],idx,z,pre,seal,rows,comp)
        diff+=n
        worst=max(worst,err)
    assert not comp
    audit_decisions(rows,raw)
    print('PASS reconstructed contrasts and decisions. Boundary cases',diff,'max discrepancy',worst,'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()
