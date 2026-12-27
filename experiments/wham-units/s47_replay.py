"""Independent integer timing, pressure reconstruction and spectral replay, S47."""
import hashlib,sys,json,time
from pathlib import Path
import numpy as np
from scipy import signal
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s45_fit import MAP,sha
import s47_source as src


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


def rebuild(d):
    g=[np.random.Generator(np.random.PCG64([26122747,d,k])) for k in range(10)]
    targets=np.arange(49920,49920+5*24000,24000)+g[0].integers(-1920,1921,size=5)
    offsets=g[1].integers(320,641,10)*np.where(g[9].integers(0,2,10)>0,1,-1)
    contrast=np.where(g[2].integers(0,2,30)>0,1.,-1.)*g[3].uniform(0,.9,30)
    phase=g[4].uniform(0.,np.pi*2,(30,2))
    gain=g[5].uniform(.60,.85)
    sigma=g[6].uniform(.003,.0044)
    kernel=signal.firwin(257,[2000.,7500.],fs=16000.,pass_zero=False)
    t=np.arange(-64,65)
    window=.5+.5*np.cos(np.pi*t/64)
    carrier=2*np.pi*np.outer([2700.,6800.],(t+64)/16000)
    noise=np.array([signal.fftconvolve(q.normal(0,scale*sigma,176000),kernel,'same')
                    for q,scale in zip(g[7:],[1.1,1.])])
    pressure=np.zeros((4,176000))
    event_times=np.zeros((4,5,6),np.int64)
    for idx in range(30):
        i,rank=divmod(idx,6)
        base=window*np.cos(carrier+phase[idx,:,None])
        x,y=[np.convolve(row,kernel) for row in base]
        x/=np.sqrt(x@x)
        y-=x*(x@y)
        y/=np.sqrt(y@y)
        raw=gain/np.sqrt(2.)*(np.sqrt(1+contrast[idx])*x+np.sqrt(1-contrast[idx])*y)
        assert abs(raw@raw-gain**2)<1e-12
        for j in range(4):
            start=targets[i]-9600
            if rank==1:
                start+=int(offsets[2*i])*(-1 if j in (2,3) else 1)
            if rank==4:
                start+=int(offsets[2*i+1])*(-1 if j in (1,3) else 1)
            center=start+1920*rank
            event_times[j,i,rank]=center
            pressure[j,center-192:center+193]+=raw
    gaps=np.diff(event_times,axis=2)
    assert np.all(event_times[:,:,-1]==targets) and np.all(event_times[:,:,0]==targets-9600)
    assert np.all(np.sort(gaps)==np.sort(gaps[0]))
    assert np.array_equal(gaps[0,:,:2],gaps[2,:,1::-1]) and np.array_equal(gaps[0,:,3:],gaps[1,:,5:2:-1])
    assert np.max(abs(np.sum(pressure**2,axis=1)-30*gain**2))<1e-10
    basis=np.array([pressure[3]-pressure[1],pressure[3]-pressure[2]]).T
    assert not np.any(basis[:,0]*basis[:,1])
    assert np.max(abs(pressure[3]-pressure[2]-pressure[1]+pressure[0]))<1e-13
    # Simultaneous least squares on two differences. The generator instead
    # projects the two orthogonal vectors one at a time.
    coef,_,rank,_=np.linalg.lstsq(basis,noise.T,rcond=None)
    assert rank==2
    projected=noise-(basis@coef).T
    return np.array([pressure[:,None,:]+v for v in (projected,noise)]),targets,event_times


def check(d,ticks,w,ids=None,t=None,stored=None):
    waves,target,stats=src.render(d)
    expected,positions,loc=rebuild(d)
    assert np.array_equal(target,positions)
    error=float(abs(waves-expected).max())
    assert error<1e-11
    for v,start in enumerate((16000,9000)):
        measured=waves[0,:,v,start:start+160000]
        energy=np.array([y@y for y in measured])
        assert 1-min(energy)/max(energy)<1e-10
    for j,q,rank in [(0,2,1),(1,3,1),(0,1,4),(2,3,4)]:
        active=np.zeros(176000,dtype=bool)
        for center in loc[[j,q],:,rank].ravel():
            active[center-192:center+193]=True
        assert np.array_equal(waves[:,j][:,:,~active],waves[:,q][:,:,~active])
    for u,p in enumerate(positions):
        center=np.argmin(abs(ticks.sum(0)-2*88200*p))
        for v in (0,1):
            left=round(int(ticks[v,center-12])/88200)-256
            right=round(int(ticks[v,center+14+12])/88200)+256
            assert np.array_equal(waves[:,0,v,left:right],waves[:,2,v,left:right])
            left=round(int(ticks[v,center])/88200)-256
            right=round(int(ticks[v,center+14])/88200)+256
            assert np.all(waves[:,:,v,left:right]==waves[:,:1,v,left:right])
    if ids is None:
        return error,0.
    assert np.array_equal(positions,stored[d])
    worst=0.
    for c,p,v in np.ndindex(2,4,2):
        start=[16000,9000][v]
        x=waves[c,p,v,start:start+160000]
        assert hashlib.sha256(x.tobytes()).hexdigest()==ids[d,c,p,v]
        centers=np.array([round(int(mark)/88200)-start for mark in ticks[v]])
        y=abs(np.fft.fft(x[centers[:,None]+np.arange(-256,256)],axis=1)[:,:257])**2
        spec=(y@w).T
        worst=max(worst,float(abs(spec-t[d,c,p,v,[5,3],:]).max()))
    assert worst<1.e-9
    return error,worst


def main():
    if not __debug__:
        raise ValueError('Assertions required')
    start=time.process_time()
    ticks=grid()
    assert sha(ROOT/'s44-acoustic.npz')==MAP
    with np.load(ROOT/'s44-acoustic.npz',allow_pickle=False) as f:
        w=f['A']
    if sys.argv[1:]==['--toy']:
        print('PASS manufactured swaps and clocks',check(24,ticks,w))
        return
    assert not sys.argv[1:]
    meta=json.loads((ROOT/'s47-seal.json').read_text())
    path=ROOT/'s47-tracks.npz'
    assert sha(path)==meta['tracks']
    ids={(r['draw'],r['c'],r['p'],r['v']):r['input'] for r in meta['ids']}
    assert len(ids)==len(set(ids.values()))==384
    with np.load(path,allow_pickle=False) as f:
        assert np.array_equal(f['ticks'],ticks)
        t=f['tracks']
        targets=f['targets']
    maxima=np.max([check(i,ticks,w,ids,t,targets) for i in range(24)],axis=0)
    print('PASS 384 inputs, edits, pressure and spectral maxima',*maxima,'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    with threadpool_limits(limits=1):
        main()
