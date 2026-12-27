"""Independent integer timing, pressure reconstruction and spectral replay, S52."""
import hashlib,sys,json,time
from pathlib import Path
import numpy as np
from scipy import signal
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s45_fit import MAP,sha
import s52_source as src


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
    g=[np.random.Generator(np.random.PCG64([26122752,d,k])) for k in range(10)]
    targets=np.arange(48000,48000+5*24000,24000)+g[0].integers(-640,641,size=5)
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
    h=np.sinc(np.arange(-28224,28225,dtype=np.float64)/441)*np.kaiser(56449,8.6)
    h*=441/h.sum()
    poly=np.array([h[r::160].sum() for r in range(160)])
    correction=0.
    pulse_error=0.
    pressure=np.zeros((8,176000))
    event_times=np.zeros((8,5,6),np.int64)
    for idx in range(30):
        i,rank=divmod(idx,6)
        base=window*np.cos(carrier+phase[idx,:,None])
        x,y=[np.convolve(row,kernel) for row in base]
        x/=np.sqrt(x@x)
        y-=x*(x@y)
        y/=np.sqrt(y@y)
        raw=gain/np.sqrt(2.)*(np.sqrt(1+contrast[idx])*x+np.sqrt(1-contrast[idx])*y)
        assert abs(raw@raw-gain**2)<1e-12
        if rank<4:
            center=targets[i]+(rank-5)*1920+(int(offsets[2*i]) if rank==1 else 0)
            native=center+np.arange(-192,193)
            cols=np.stack([poly[(28224-441*((native-offset)%160))%160] for offset in (16000,9000)],axis=1)
            u,singular,_=np.linalg.svd(cols,full_matrices=False)
            assert singular[-1]>np.finfo(float).eps*singular[0]*max(cols.shape)
            projected=raw-u@(u.T@raw)
            projected*=np.linalg.norm(raw)/np.linalg.norm(projected)
            correction=max(correction,float(np.linalg.norm(projected-raw)/np.linalg.norm(raw)))
            raw=projected
        pulse_error=max(pulse_error,float(abs(raw@raw-gain**2)))
        for j in range(8):
            center=targets[i]+(rank-5)*1920
            if rank==1:
                center+=int(offsets[2*i])
            if rank==4:
                center+=int(offsets[2*i+1])*(-1 if j%2 else 1)
            state=j//2
            if rank<4:
                center += (0,-4800,18240,0)[state]
            if rank==5 or (state==3 and rank<4):
                event_times[j,i,rank]=-1
                continue
            event_times[j,i,rank]=center
            pressure[j,center-192:center+193]+=raw
    assert np.all(event_times[:,:,5]==-1)
    assert np.all(event_times[6:8,:,:4]==-1)
    for state,shift in enumerate((0,-4800,18240)):
        assert np.array_equal(event_times[2*state:2*state+2,:,:4],
                              event_times[:2,:,:4]+shift)
    assert np.all(event_times[2:,:,4]==np.tile(event_times[:2,:,4],(3,1)))
    assert np.max(abs(np.sum(pressure**2,axis=1)-np.repeat([25,25,25,5],2)*gain**2))<1e-10
    # Simultaneous least squares handles overlapping supports across contexts.
    basis=np.stack([pressure[1]-pressure[0],pressure[0]-pressure[6],
                    pressure[2]-pressure[6],pressure[4]-pressure[6]],axis=1)
    for k in (0,2,4,6):
        assert np.max(abs(pressure[k+1]-pressure[k]-basis[:,0]))<1e-13
    coef,_,rank,_=np.linalg.lstsq(basis,noise.T,rcond=None)
    assert rank==4
    projected=noise-(basis@coef).T
    waves=np.array([pressure[:,None,:]+v for v in (projected,noise)])
    waves[:,:,:,24000-128:24000+129]+=.40*kernel/kernel.max()
    assert correction<=.01
    return waves,targets,event_times,gain,correction,pulse_error


def check(d,ticks,w,ids=None,t=None,stored=None):
    waves,target,stats=src.render(d)
    expected,positions,loc,gain,correction,pulse_error=rebuild(d)
    assert np.array_equal(target,positions)
    error=float(abs(waves-expected).max())
    assert error<=1e-9
    omitted=np.array([0,0,0,20])*gain**2
    assert set(stats)=={'pulse','matched','raw','omitted_energy','correction'}
    assert abs(stats['pulse']-pulse_error)<1e-12
    assert abs(stats['correction']-correction)<=1e-9
    assert np.allclose(stats['omitted_energy'],omitted,rtol=0,atol=1e-11)
    spans=[]
    for v,start in enumerate((16000,9000)):
        for pol in range(2):
            x=waves[pol,:,v,start:start+160000]
            measured=np.array([y@y for y in x])
            measured+=np.repeat(omitted,2)
            spans.append(np.ptp(measured)/np.mean(measured))
    for name,reference in [('matched',max(spans[::2])),('raw',max(spans[1::2]))]:
        assert abs(reference-stats[name])<1e-11
    assert max(spans[::2])<1e-10
    active=np.zeros(176000,dtype=bool)
    for center in loc[:2,:,4].ravel():
        active[center-192:center+193]=True
    for j in [0,2,4,6]:
        assert np.array_equal(waves[:,j][:,:,~active],waves[:,j+1][:,:,~active])
    for p in positions:
        frame=np.argmin(abs(ticks.sum(0)-2*88200*p))
        assert 12<=frame and frame+26<len(ticks[0])
        for v in (0,1):
            left=round(int(ticks[v,frame])/88200)-256
            right=round(int(ticks[v,frame+14])/88200)+256
            assert np.array_equal(waves[:,0::2,v,left:right],waves[:,1::2,v,left:right])
            # Extended Tail predictor windows; test actual sample equality.
            for index in range(frame-12,frame+27):
                center=round(int(ticks[v,index])/88200)
                for j in (0,1):
                    for state in (2,4):
                        assert np.array_equal(waves[:,state+j,v,center-256:center+256],
                                              waves[:,6+j,v,center-256:center+256])
    if ids is None:
        return error,0.
    assert np.array_equal(positions,stored[d])
    worst=0.
    for c,p,v in np.ndindex(2,8,2):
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
    meta=json.loads((ROOT/'s52-seal.json').read_text())
    path=ROOT/'s52-tracks.npz'
    assert sha(path)==meta['tracks']
    ids={(r['draw'],r['c'],r['p'],r['v']):r['input'] for r in meta['ids']}
    assert len(ids)==len(set(ids.values()))==768
    with np.load(path,allow_pickle=False) as f:
        assert np.array_equal(f['ticks'],ticks)
        t=f['tracks']
        targets=f['targets']
    maxima=np.max([check(i,ticks,w,ids,t,targets) for i in range(24)],axis=0)
    print('PASS 768 inputs, edits, pressure and spectral maxima',*maxima,'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    with threadpool_limits(limits=1):
        main()
