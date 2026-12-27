"""S59 waveform, clock and broadband decision checks after the blind lock."""
import sys,time,csv,json,hashlib
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s59_source import render,CASES,VIEWS,MAP,DEN,sha
from scipy.signal import fftconvolve
from s59_broadband import controls
import s56_source,s57_events


def geometry(d,w,info,extra):
    rad=192 if d%2==0 else 256
    # Verify independently seeded schedule lengths, phases and carrier energy.
    r=np.random.Generator(np.random.PCG64([26122759,d,0]))
    length=int(r.integers(436,480))*16
    before,after=map(int,r.integers(0,2,2))
    left,right=r.integers(140,321,2)*16
    first=int(r.integers(34400,38401))
    assert info[-1]==dict(samples=[],offset=-1,labels=[])
    pos=np.array([v['samples'] for v in info[:8]])
    assert pos.shape==(8,29+before+after)
    assert np.all(pos[:,0]==first) and pos.min()>32000+rad and pos.max()<160000-rad
    g=np.diff(pos,axis=1)
    assert (not before or (g[:,0]==left).all()) and (not after or (g[:,-1]==right).all())
    g=g[:,before:before+28]
    assert np.array_equal(np.sort(g[0]),np.sort(g[7]))
    assert np.all(g[:7,0::2]+g[:7,1::2]==length)
    assert all(q['offset']==before for q in info[:7])
    u=g[:7,0::2]/length-.5
    assert np.max(abs(np.sqrt(np.mean(u*u,1))-.14))<=.5/length+1e-12
    assert np.array_equal((u[:2]>=0).astype(int),[info[0]['labels'],info[1]['labels']])
    assert np.all((u[[1,3,4]]>=0)==(u[3]>=0))
    assert np.array_equal(np.sort(u[3]),np.sort(u[4])) and np.any(u[3]!=u[4])
    for sign in (True,False):
        take=(u[3]>=0)==sign
        assert np.array_equal(np.sort(u[3,take]),np.sort(u[4,take]))
    clock=np.random.default_rng([26122759,d,3])
    freq=clock.integers(2,6)
    phase=2*np.pi*clock.random()
    delta=clock.choice([-1,1])*clock.uniform(.10,.49)
    for index,k in ((5,freq),(3,freq+delta)):
        z=np.tanh(4*np.sin(2*np.pi*k*np.arange(14)/14+phase))
        assert abs(u[index]-.14*z/np.sqrt(np.mean(z*z))).max()<=.5/length+1e-12
    # Independent reconstruction in scalar radians, including both jitter representations.
    import math
    rr=np.random.default_rng([26122759,d,10])
    rate=rr.choice([3.37,3.63])
    delta=rr.uniform(-.02,.02)
    y=[math.tanh(4*math.sin(3*math.pi/4+math.pi*j/2+delta+
              2*math.pi*(rate-3.5)*(j-6.5)/14)) for j in range(14)]
    sign=[1 if t>0 else -1 for t in y]
    assert sum(sign)==0 and min(map(abs,y))>.90
    jitter=[.148*t-.14*s for t,s in zip(y,sign)]
    assert max(map(abs,jitter))<.01
    for raw in (y,[.14*s+e for s,e in zip(sign,jitter)]):
        rms=math.sqrt(math.fsum(t*t for t in raw)/14)
        assert np.array_equal(g[6,::2],[round(length*(.5+.14*t/rms)) for t in raw])
    assert np.max(abs(np.sum(w[8]**2,axis=1)-np.sum(w[0]**2,axis=1)))<1e-10
    # Recreate background and check clean areas and waveform identity by ordinal.
    p=np.random.default_rng([26122759,d,5])
    amp,sd=p.uniform(.60,.85),p.uniform(.003,.0044)
    from s59_source import TAPS
    for v in (0,1):
        bg=np.convolve(TAPS,np.random.default_rng([26122759,d,6+v]).standard_normal(176000)
                       *sd*(1+.1*v),'same')
        for c in range(8):
            clean=w[c,v]-bg
            snippets=clean[pos[c,:,None]+np.arange(-rad,rad+1)]
            assert abs(np.linalg.norm(snippets,axis=1)-amp).max()<1e-12
            assert abs(clean@clean-pos.shape[1]*amp**2)<1e-10
            if c==0:
                ref=snippets
            assert np.max(abs(snippets-ref))<1e-12


def signature(ticks):
    return hashlib.sha256(np.asarray(ticks,dtype='<i8').tobytes()).hexdigest()


def references():
    from s59_source import code
    assert code(ROOT/'s56_source.py')=='3df64c27929425a23906404be0220d3b5826fc4e35370cd37bfea6746356c8e5'
    assert code(ROOT/'s57_events.py')=='378fec61ce0053f2ecac26588652408bc9091917727f142764bdcc490efd586f'
    text=(ROOT/'s59_source.py').read_text()
    assert text.split('def schedule(d):')[1].split('def render')[0]==(
        (ROOT/'s56_source.py').read_text().split('def schedule(d):')[1].split('def render')[0])
    seen={signature(s56_source.schedule(d)[0]) for d in range(24)}
    seen.update(signature(s57_events.schedule(d)[0]) for d in range(384))
    assert len(seen)==408
    return seen


def independent(wave,ticks,origin):
    index=np.array([round(int(x)/DEN)-origin for x in ticks],dtype=int)
    # Compare the direct convolution against a separately constructed FFT convolution.
    window=(1.+np.cos(np.pi*np.arange(-256,257)/256))/2.
    e=fftconvolve(wave*wave,window,mode='same')
    part=e[index[0]:index[-1]+1]
    positions=np.flatnonzero(part>=np.mean(part)*4)
    candidates=positions[np.argsort(-part[positions],kind='stable')]
    blocked=np.zeros(len(part),dtype=bool)
    keep=[]
    for i in candidates:
        if not blocked[i]:
            keep.append((int(index[0])+int(i)+origin)*DEN)
            blocked[max(0,i-800):i+801]=True
    return e[index],sorted(keep)


def main():
    if sys.argv[1:]==['--toy']:
        w,info,extra=render(24)
        geometry(24,w,info,extra)
        from s58_verify import grid
        for c in (0,8):
            for j,v in enumerate(VIEWS):
                t=grid(v)
                origin=(16000,9000)[j//2]
                clip=w[c,j%2,origin:origin+160000]
                a,b=controls(clip,t,origin)
                z,p=independent(clip,t,origin)
                assert abs(z-a).max()<1e-10 and p==b
        print('PASS paired geometry, FFT and direct energy on engineering draw')
        return
    start=time.process_time()
    seen=references()
    stamp=json.loads((ROOT/'s59-seal.json').read_text())
    assert stamp['bank']==sha(ROOT/'s59-bank.npz')
    assert stamp['truth']==sha(ROOT/'s59-truth.json')
    assert stamp['native']==sha(ROOT/'s59-native.json')
    assert all(len({q[k] for q in stamp['inputs']})==864 for k in ('input','codec'))
    with np.load(ROOT/'s59-bank.npz',allow_pickle=False) as f:
        ticks,tracks=f['ticks'],f['tracks']
    truth=json.loads((ROOT/'s59-truth.json').read_text())
    b=json.loads((ROOT/'s59-native.json').read_text())
    by={(q['draw'],q['case'],q['view']):q for q in truth}
    assert len(by)==len(b)==864
    order=np.random.default_rng([26122759,24,59]).permutation(864)
    err=0.
    fall=[]
    for d in range(24):
        w,info,extra=render(d)
        geometry(d,w,info,extra)
        s=signature([q['samples'] for q in info[:-1]])
        assert s not in seen
        seen.add(s)
        fall.extend([d,k] for k in extra)
        for c,v in np.ndindex(9,4):
            q=by[d,CASES[c],VIEWS[v]]
            i=q['row']
            assert i==order[36*d+4*c+v] and all(q[k]==z for k,z in info[c].items())
            origin=(16000,9000)[v//2]
            x=w[c,v%2,origin:origin+160000]
            assert hashlib.sha256(x.tobytes()).hexdigest()==stamp['inputs'][i]['input']
            e,pk=independent(x,ticks[i],origin)
            assert pk==b[i]
            err=max(err,float(abs(e-tracks[i,1]).max()))
    assert len(seen)==432 and err<1e-10 and fall==stamp['fallback']
    print('PASS 864 waveform hashes and energy peaks, 432 scenes, max error',err,
          'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()
