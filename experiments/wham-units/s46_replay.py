"""Independent integer timing, pressure reconstruction and spectral replay, S46."""
import hashlib,sys,json,time
from pathlib import Path
import numpy as np
from scipy import signal
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s45_fit import MAP,sha
import s46_source as src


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
    g=[np.random.Generator(np.random.PCG64([26122746,d,k])) for k in range(9)]
    targets=np.arange(49920,49920+5*24000,24000)+g[0].integers(-1920,1921,size=5)
    intervals=g[1].integers(1280,2561,size=25).reshape(5,5)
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
    ref=np.broadcast_to(noise,(5,2,2,176000)).copy()
    locations=[[[] for _ in range(5)] for _ in range(5)]
    for idx in range(30):
        i,rank=divmod(idx,6)
        base=window*np.cos(carrier+phase[idx,:,None])
        x,y=[np.convolve(row,kernel) for row in base]
        x/=np.sqrt(x@x)
        y-=x*(x@y)
        y/=np.sqrt(y@y)
        raw=gain/np.sqrt(2.)*(np.sqrt(1+contrast[idx])*x+np.sqrt(1-contrast[idx])*y)
        assert abs(raw@raw-gain**2)<1e-12
        for c,step in enumerate([0,1120,1920,2800,None]):
            if rank<5 and c==0:
                continue
            delay=sum(intervals[i,:5-rank]) if c==4 else step*(5-rank)
            center=targets[i]-delay
            locations[c][i].append(center)
            ref[c,int(rank==5):,:,center-192:center+193]+=raw
    for c,packets in enumerate(locations):
        assert np.asarray(packets).size==(5 if c==0 else 30)
        for k,packet in enumerate(packets):
            assert packet[-1]==targets[k] and packet[0]-192>=32000
            if k:
                assert packet[0]-192-targets[k-1]>15*768*16000/44100
    return ref,targets


def check(d,ticks,w,ids=None,t=None,stored=None):
    waves,target,_=src.render(d)
    expected,positions=rebuild(d)
    assert np.array_equal(target,positions)
    error=float(abs(waves-expected).max())
    assert error<1.e-11
    active=np.zeros(176000,dtype=bool)
    for p in positions:
        active[p-192:p+193]=True
    assert not np.any((waves[:,1]-waves[:,0])[:,:,~active])
    assert np.all(np.ptp((waves[:,1]-waves[:,0])[:,:,active],axis=0)==0)
    if ids is None:
        return error,0.
    assert np.array_equal(positions,stored[d])
    worst=0.
    for c,p,v in np.ndindex(5,2,2):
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
        print('PASS manufactured edit and clock',check(24,ticks,w))
        return
    assert not sys.argv[1:]
    meta=json.loads((ROOT/'s46-seal.json').read_text())
    path=ROOT/'s46-tracks.npz'
    assert sha(path)==meta['tracks']
    ids={(r['draw'],r['c'],r['p'],r['v']):r['input'] for r in meta['ids']}
    assert len(ids)==len(set(ids.values()))==480
    with np.load(path,allow_pickle=False) as f:
        assert np.array_equal(f['ticks'],ticks)
        t=f['tracks']
        targets=f['targets']
    maxima=np.max([check(i,ticks,w,ids,t,targets) for i in range(24)],axis=0)
    print('PASS 480 inputs, edits, pressure and spectral maxima',*maxima,'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    with threadpool_limits(limits=1):
        main()
