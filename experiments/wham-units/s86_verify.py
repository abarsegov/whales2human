"""S86 CPU audit from compact contrasts. No network, weights or supplied peak times."""
from pathlib import Path
import sys,json,csv,time,math,hashlib
import numpy as np
from scipy.spatial.distance import cdist
from scipy.special import betaincinv
from scipy.signal import firwin
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s86_source import panel,sha
from s80_checks import derive_clock,verify_layout
S=88200
NAMES=('Probe','Binary','Burst','Noise')


def gen(d,s):
    return np.random.Generator(np.random.PCG64([26122986,d,s]))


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


def distances(z,stem,a):
    y=z[stem+'x'+a]
    d=z[stem+'d'+a]
    assert y.ndim==2 and np.all(np.isfinite(y))
    if len(y)<=1:
        assert d.size==0
        return d
    e=cdist(y,y,'sqeuclidean')
    g=-.5*(e-e.mean(axis=1)[:,None]-e.mean(axis=0)+e.mean())
    scale=np.sqrt(np.sum(g*g))
    if scale<1.e-12:
        assert d.size==0
        return d
    assert d.shape==e.shape
    assert np.max(abs(e/scale-d))<1.e-10
    return e/scale


def comparisons(y,t,m):
    if len(y)!=30 or len(t)!=30:
        return None
    if any(abs(int(x)-v*S)>560*S for x,v in zip(t,m['samples'])):
        return None
    ids=m['ids']
    u=[m['u'][i] for i in ids]
    passed=set()
    total=0
    for i,ui in enumerate(u):
        if abs(ui)!=1/1024:
            continue
        for j,uj in enumerate(u):
            if abs(uj)==1/1024 or ui*uj<0:
                continue
            for k,uk in enumerate(u):
                if uk*ui<0:
                    total+=1
                    if y[j,k]-y[i,k]>1.e-10:
                        passed.add((ids[i],ids[j],ids[k]))
    assert total==1680
    return passed


def verify_ears(z,stem,x,k):
    ticks=derive_clock(k)[0]
    guard=24000-160*k
    first,last=[round(ticks[i]/S)-guard for i in [0,-1]]
    energy=np.convolve(np.square(x),np.hanning(513),'same')[first:last+1]
    candidates=np.flatnonzero(energy>=4*np.mean(energy))
    peaks=[]
    for j in candidates[np.argsort(-energy[candidates],kind='stable')]:
        if all(abs(j-k0)>800 for k0 in peaks):
            peaks.append(j)
    positions=np.asarray(sorted(peaks),int)+first
    assert np.array_equal((positions+guard)*S,z[stem+'ac'])
    if not len(positions):
        return
    offset=np.arange(-640,641)
    signals=x[positions[:,None]+np.arange(-768,769)]
    bounds=[(i-500,i+500) for i in [3000,4000,5000,6000]]+[(2500,4500),(4500,6500)]
    out=[]
    for edges in bounds:
        h=firwin(257,edges,pass_zero=False,fs=16000)
        w=np.array([np.convolve(row,h,'valid')**2 for row in signals])
        out.append((w*offset).sum(axis=1)/w.sum(axis=1))
    u=np.array(out[:4]).T
    assert np.max(abs(u-u.mean(1)[:,None]-z[stem+'xU']))<1e-7
    assert np.max(abs(out[5]-out[4]-z[stem+'xB'][:,0]))<1e-7
    if len(positions)>1:
        d=cdist(positions[:,None],positions[:,None])
        np.fill_diagonal(d,np.inf)
        assert np.array_equal(d.min(1),z[stem+'xT'][:,0])


def check_row(row,responses,noise):
    a=row['arm']
    v={k:int(r) for k,r in row.items() if k!='arm'}
    assert v['noise']==sum(noise) and v['noiseAll']==int(all(noise))
    counts={}
    for c,views in zip(NAMES,responses):
        seq=[len(w) if w is not None else -1 for w in views]
        counts[c]=seq
        assert [v[c+str(k)] for k in range(4)]==seq
        ready=-1 not in seq
        same=len(set.intersection(*views)) if ready else -1
        assert v[c+'Full']==int(ready) and v[c+'Same']==same
        assert v[c+'Pass']==int(min(seq)>=1092 and same>=420)
    p,b=counts['Probe'],counts['Binary']
    dif=[x-y for x,y in zip(p,b)] if -1 not in p+b else [-3360]*4
    assert dif==[v['gain'+str(k)] for k in range(4)] and min(dif)==v['minimum']
    assert v['success']==int(min(dif)>=168 and v['ProbePass'])
    return v


def verify_summary(data):
    result=json.loads((ROOT/'s86-summary.json').read_text())
    success={}
    flags={}
    for arm,rows in data.items():
        z=result['arms'][arm]
        n=sum(v['success'] for v in rows)
        success[arm]={v['draw'] for v in rows if v['success']}
        bound=betaincinv(n,25-n,.05) if n else 0.
        assert abs(bound-z['lower'])<1e-12
        for k in ['success','noise','noiseAll']+[c+s for c in NAMES[:3] for s in ('Full','Pass')]:
            assert z[k]==sum(v[k] for v in rows)
        for c in NAMES[:3]:
            q=[v for v in rows if v[c+'Full']]
            for key,num,den in [('Mean',sum(sum(v[c+str(j)] for j in range(4)) for v in q),6720),
                                ('Same',sum(v[c+'Same'] for v in q),1680)]:
                assert (abs(z[c+key]-num/len(q)/den)<1e-14 if q else z[c+key] is None)
        q=[v for v in rows if v['minimum']>=-1680]
        assert z['paired']==len(q)
        assert (abs(z['meanMinimum']-sum(v['minimum'] for v in q)/len(q)/1680)<1.e-14 if q else z['meanMinimum'] is None)
        complete=all(z[c+'Full']>=20 for c in NAMES[:3])
        controls=complete and all(z[k]<20 for k in ('BinaryPass','BurstPass','noiseAll'))
        passed=controls and n>=20 and bound>.5
        assert (complete,controls,passed)==(z['complete'],z['controls'],z['passes'])
        flags[arm]=passed
    cal=flags['U'] and all(result['arms'][a]['complete'] and len(success[a])<20 for a in 'BT')
    shared=len(success['H']&success['D'])
    assert result['calibration']==cal and result['overlap']==shared
    assert result['primary']==(cal and flags['H'])
    assert result['shared']==(cal and flags['H'] and flags['D'] and shared>=20)


def main():
    start=time.process_time()
    ledger=json.loads((ROOT/'s86-ledger.json').read_text())
    for s,key in [('seal.json','seal'),('summary.json','summary'),('rows.csv','rows')]:
        assert ledger[key]==sha(ROOT/('s86-'+s))
    seal=json.loads((ROOT/'s86-seal.json').read_text())
    for f in ('truth','preflight'):
        assert seal[f]==sha(ROOT/('s86-'+f+'.json'))
    meta=json.loads((ROOT/'s86-truth.json').read_text())
    pre=json.loads((ROOT/'s86-preflight.json').read_text())
    assert all(sha(ROOT/n)==v for n,v in pre['scripts'].items())
    index=gen(24,91).permutation(384).reshape(24,4,2,2)
    assert np.array_equal(index,meta['index'])
    with (ROOT/'s86-rows.csv').open(newline='') as f:
        raw=list(csv.DictReader(f))
    lookup={(int(v['draw']),v['arm']):v for v in raw}
    assert len(raw)==len(lookup)==168
    data={a:[] for a in 'HDJKUBT'}
    for d in range(24):
        settings=[reconstruct(d,r) for r in (0,1)]
        waves,records,_=panel(d)
        assert records==settings==meta['settings'][d]
        f=ROOT/f's86-chunk-{d:02d}.npz'
        assert sha(f)==seal['files'][f.name]
        table={a:[[],[],[],[]] for a in data}
        with np.load(f,allow_pickle=False) as z:
            assert len(z.files)==16*17
            for c in range(4):
                for r in range(2):
                    verify_layout(waves[c,:,r],(0,192))
                for j,r in np.ndindex(2,2):
                    idx=index[d,c,j,r]
                    stem=f'{idx}_'
                    x=waves[c,j,r]
                    assert hashlib.sha256(x.tobytes()).hexdigest()==pre['pairs'][idx][0]
                    verify_ears(z,stem,x,192*j)
                    for a in data:
                        y=distances(z,stem,a)
                        t=z[stem+('wh' if a in 'HD' else 'ac')]
                        value=len(t)>=30 if c==3 else comparisons(y,t,settings[r])
                        table[a][c].append(value)
        for a in data:
            data[a].append(check_row(lookup[d,a],table[a][:3],table[a][-1]))
    verify_summary(data)
    print('PASS 384 native inputs, 2688 geometries, 168 rows and gates CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()
