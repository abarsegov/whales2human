"""Independent audit of crossed feature cells from the original native and frame arrays."""
from pathlib import Path
import sys,math,time
from fractions import Fraction
import numpy as np
from scipy.signal import firwin
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s140_common import P,sha,read,checked


def clock(k):
    start = min(96, 14+math.floor(Fraction(k*441, 768)+Fraction(1, 2)))
    origin = Fraction(3, 2)-Fraction(k, 100)
    times = [(origin+Fraction(384+768*i, 44100))*1411200000
             for i in range(start, start+459)]
    assert all(t.denominator == 1 for t in times)
    ticks = np.array(times, dtype=np.int64)
    assert np.all(np.diff(ticks) == 24576000)
    return ticks


def vectors(frames, ticks, wh):
    delta = np.empty((len(wh), frames.shape[1]))
    total = np.empty_like(delta)
    for i, peak in enumerate(wh):
        use = np.flatnonzero(abs(ticks-peak) <= 63504000)
        assert len(use) > 0
        tau = (ticks[use]-peak)/1411200
        pair = []
        for mu in (-12, 12):
            weights = [math.exp(-((v-mu)**2)/200) for v in tau]
            pair.append(np.average(frames[use].astype(float), axis=0, weights=weights))
        left, right = pair
        delta[i] = right-left
        total[i] = right+left
    return delta, total


def acoustic(x,k,t):
    center=t//88200-24000+160*k
    y=x[center[:,None]+np.arange(-768,769)]
    q=[]
    for lo in (2500,3500,4500,5500):
        h=firwin(257,(lo,lo+1000),pass_zero=False,fs=16000)
        z=np.stack([np.convolve(part,h,mode='valid')**2 for part in y])
        q.append((z*np.arange(-640,641)).sum(1)/z.sum(1))
    f=np.stack(q,axis=1)
    return f-f.mean(1)[:,None]


def main():
    tic=time.process_time()
    checked()
    lock=read('s140-cell-lock.json')
    with np.load(P/'s140-cells.npz',allow_pickle=False) as data:
        bank={key:data[key] for key in data.files}
    worst=0.
    count=0
    for side,n in enumerate([131,135]):
        ids=np.random.Generator(np.random.PCG64([261231000+n,24,91])).permutation(288).reshape(24,3,2,2)
        for d in range(12,24):
            name=f's{n}-chunk-{d:02d}.npz'
            assert sha(name)==lock['chunks'][name]==read(f's{n}-seal.json')['files'][name]
            with np.load(P/name,allow_pickle=False) as z:
                for c,r in np.ndindex(2,2):
                    key=side,d-12,c,r
                    names=[str(i)+'_' for i in ids[d,c,:,r]]
                    wh,ac=[[z[stem+s] for stem in names] for s in ('wh','ac')]
                    assert np.array_equal(bank['peaks'][key],np.array([wh,ac]).transpose(2,0,1))
                    mid=np.array([(int(a)+int(b))//2 for a,b in zip(*ac)])
                    samples=[z[stem+'x'] for stem in names]
                    for t in wh+ac+[mid]:
                        ix=t[:,None]//88200-24000+np.arange(-768,769)
                        assert samples[0][ix].tobytes()==samples[1][ix+480].tobytes()
                    for i,k in enumerate((0,3)):
                        ticks=clock(k)
                        h=z[names[i]+'h']
                        codec=z[names[i]+'d']
                        for j,peak in enumerate(wh+[mid]):
                            use=np.abs(peak[:,None]-ticks[None,:])<=63504000
                            assert np.array_equal(np.packbits(use,axis=1),bank['masks'][key][:,i,j])
                            for m,raw in [('H',h),('D',codec)]:
                                ref=np.hstack(vectors(raw,ticks,peak))
                                err=np.max(abs(ref-bank[m][key][:,i,j]))
                                assert err<=1.e-7
                                worst=max(worst,float(err))
                            for m,t in [('U',(ac+[mid])[j]),('W',peak)]:
                                err=np.max(abs(acoustic(samples[i],k,t)-bank[m][key][:,i,j]))
                                assert err<=1.e-7
                                worst=max(worst,float(err))
                            count+=len(peak)
    assert count==17280
    print('PASS S140 raw clocks, masks, native support and 69120 vectors, max error',worst,
          'CPU',round(time.process_time()-tic,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main()
