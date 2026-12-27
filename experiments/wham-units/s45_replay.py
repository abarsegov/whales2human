"""Independent integer timing, pressure reconstruction and spectral replay, S45."""
import hashlib,sys,json,time
from pathlib import Path
import numpy as np
from scipy import signal
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s45_fit import MAP,sha
import s45_source as src


def grid():
    clocks=[]
    for offset in (16000,9000):
        seq=[offset*88200+768*16000*(2*j+1) for j in range(575)]
        clocks.append([t for t in seq if 32000*88200<=t<160000*88200])
    assert list(map(len,clocks))==[460,459]
    other=np.asarray(clocks[1])
    match=[]
    for t in clocks[0]:
        found=other[abs(t-other)<=12288000]
        if len(found):
            assert len(found)==1
            match.append([t,found.item()])
    ticks=np.array(match).T
    assert np.array_equal(ticks[0],clocks[0][1:]) and np.array_equal(ticks[1],other)
    assert np.all(ticks[0]-ticks[1]==3000000)
    return ticks


def generate(d):
    # Independent construction in a different loop order. Compare exact native
    # inputs via their digests and reference arrays to numerical precision.
    g=[np.random.Generator(np.random.PCG64([26122745,d,k])) for k in range(12)]
    n=144
    schedules=[]
    for q in g[:2]:
        sched=[int(q.integers(640,1920))]
        for step in q.integers(1280,2561,n-1):
            sched.append(sched[-1]+int(step))
        schedules.append(sched)
    levels=[np.where(g[k+2].integers(0,2,n)>0,1.,-1.)*g[k+4].uniform(0,.9,n) for k in range(2)]
    phases=[q.uniform(0.,np.pi*2,(n,2)) for q in g[6:8]]
    gain=g[8].uniform(.60,.85)
    sigma=g[9].uniform(.003,.0044)
    kernel=signal.firwin(257,[2000.,7500.],fs=16000.,pass_zero=False)
    t=np.arange(-64,65)
    window=.5+.5*np.cos(np.pi*t/64)
    carrier=2*np.pi*np.outer([2700.,6800.],(t+64)/16000)
    noise=np.array([signal.fftconvolve(q.normal(0,scale*sigma,176000),kernel,'same')
                    for q,scale in zip(g[10:],[1.1,1.])])
    ref=np.broadcast_to(noise,(9,2,176000)).copy()
    for t,sched in enumerate(schedules):
        for k,center in enumerate(sched):
            left=center-192
            if left>=176000:
                break
            count=min(385,176000-left)
            for p in range(2):
                base=window*np.cos(carrier+phases[p][k,:,None])
                x,y=[np.convolve(row,kernel) for row in base]
                x/=np.sqrt(x@x)
                y-=x*(x@y)
                y/=np.sqrt(y@y)
                for c,level in enumerate(levels):
                    signed=level[k]
                    raw=gain/np.sqrt(2.)*(np.sqrt(1+signed)*x+np.sqrt(1-signed)*y)
                    assert abs(raw@raw-gain**2)<1e-12
                    ref[4*t+2*c+p,:,left:left+count]+=raw[:count]
    return ref


def check_one(d,ticks,weights,data=None,ids=None):
    waves,_=src.render(d)
    worst=float(abs(generate(d)-waves).max())
    assert worst<1e-11
    spec=0.
    for j in range(9):
        for v,start in enumerate([16000,9000]):
            x=waves[j,v,start:start+160000]
            if ids is not None:
                assert hashlib.sha256(x.tobytes()).hexdigest()==ids[d,j,v]
            if data is None:
                continue
            loc=np.array([round(int(t)/88200)-start for t in ticks[v]])
            win=x[loc[:,None]+np.arange(-256,256)]
            y=abs(np.fft.fft(win,axis=1)[:,:257])**2
            diff=abs((y@weights).T-data[d,j,v,[5,3],:])
            spec=max(spec,float(diff.max()))
            assert spec<1e-9
    return worst,spec


def main():
    begin=time.process_time()
    if not __debug__:
        raise ValueError('Assertions required')
    clock=grid()
    assert sha(ROOT/'s44-acoustic.npz')==MAP
    with np.load(ROOT/'s44-acoustic.npz',allow_pickle=False) as w:
        weights=w['A']
    if sys.argv[1:]==['--toy']:
        print('PASS separate engineering signals',check_one(24,clock,weights))
        return
    assert not sys.argv[1:]
    meta=json.loads((ROOT/'s45-seal.json').read_text())
    path=ROOT/'s45-tracks.npz'
    assert sha(path)==meta['tracks']
    ids={(r['draw'],r['j'],r['v']):r['input'] for r in meta['ids']}
    assert len(ids)==len(set(ids.values()))==432
    with np.load(path,allow_pickle=False) as ar:
        assert np.array_equal(ar['ticks'],clock)
        tracks=ar['tracks']
    maxima=np.max([check_one(d,clock,weights,tracks,ids) for d in range(24)],axis=0)
    print('PASS 432 inputs, pressure and spectral maxima',*maxima,'CPU',round(time.process_time()-begin,3))


if __name__=='__main__':
    with threadpool_limits(limits=1):
        main()
