"""GF-05 | python -IB gulf_views.py TABLE_DIR PRIVATE_CACHE/s6.npy"""
from pathlib import Path
import sys

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.signal import hilbert

sys.path.insert(0,str(Path(__file__).resolve().parent))
from gulf_combination import MARKS,recover
from gulf_fourth import FS,read,band,power,ms
from gulf_echo import EARLY,GROUPS,anchors
from gulf_precursor import feature,unit


def contrast(grid,values):
    g = np.rint(100*grid).astype(int)
    short = (290<=g)&(g<=305)
    long = (310<=g)&(g<=325)
    return values[...,long].max(axis=-1)-values[...,short].max(axis=-1)


def separate(g,F,order):
    """Reconstruct the published components, including edge trimming and the lead rule."""
    total = g.laid(F,list(order)).sum(axis=0)
    time = np.fft.irfft(total,n=g.N)[:g.LEN+g.SHIFT]
    time[-200:] *= np.hanning(400)[-200:]
    freq = np.fft.rfftfreq(32768,1/g.Q)
    spectrum = abs(np.fft.rfft(time,32768))**2
    step = freq[1]
    scale = np.fft.rfftfreq(16384,step)*1000
    parts = []
    for lo,hi in [(2500,16000),(3000,9000)]:
        p = spectrum[(freq>lo)&(freq<hi)]
        logp = np.log(p/p.sum()+1.e-9)
        width = int(800/step)
        residual = logp-np.convolve(logp,np.full(width,1/width),'same')
        cap = 3*np.std(residual)
        r = np.clip(residual,-cap,cap)*np.hanning(len(p))
        parts.append(np.interp(g.GRID,scale,abs(np.fft.rfft(r,16384))))
    ft = np.fft.fft(time,8192)
    ft[0] = 0
    ft[4096:] = 0
    env = 2*abs(np.fft.ifft(ft)[:len(time)])
    env -= env.mean()
    ac = np.correlate(env,env,'full')[len(env)-1:]
    parts.append(np.interp(g.GRID,1000*np.arange(len(env))/g.Q,ac))
    smoothed = gaussian_filter1d(np.array(parts),5,axis=-1,mode='constant',radius=15)
    curves = (smoothed-smoothed.mean(1,keepdims=True))/smoothed.std(1,keepdims=True)
    curves = np.vstack([curves,curves.sum(0)])[:,8:-8]
    grid = g.GRID[8:-8]
    score = curves[-1]
    i = score.argmax()
    lead = score[i]-max(score[abs(grid-grid[i])>=.15])
    np.testing.assert_allclose([grid[i],lead],g.spacing(total),atol=1e-6,rtol=0)
    return grid[i],lead,contrast(grid,curves)


def detector(g,groups):
    count = 0
    for tag,f in zip(MARKS,groups):
        indices = list(range(len(f)))
        pieces = [('all',indices)]
        if len(f)==5:
            pieces.extend([('first2',indices[:2]),('last3',indices[2:])])
        pieces.extend((str(i+1),[i]) for i in indices)
        for name,order in pieces:
            lag,lead,d = separate(g,f,order)
            print('view',tag,name,'winner lead',f'{lag:.2f}',f'{lead:.3f}',
                  'long-short wide narrow envelope total',*(f'{v:+.4f}' for v in d))
            if name=='first2':
                print('decision',tag,'components disagree',bool(min(d[:3])<0<max(d[:3])))
            count += 1
    assert count==38
    print('check peak and lead match',count)


GRID = np.arange(240,381)/100


def envelope(v):
    e = abs(hilbert(v))
    r = []
    for lag in GRID:
        k = ms(lag)
        tail,head = e[k:],e[:-k]
        r.append((tail@head)/np.sqrt((tail@tail)*(head@head)))
    return gaussian_filter1d(r,5,radius=20,mode='reflect')


def plant(x,i,expected):
    h = ms(.5)
    snippet = x[i-h:i+h+1]*np.hanning(2*h+1)
    y = np.zeros(ms(1)+ms(11))
    for delay,weight in [(0,1.),(expected,.5)]:
        k = ms(1)+ms(delay)
        y[k-h:k+h+1] += weight*snippet
    return abs(GRID[envelope(y).argmax()]-expected)<=.05+1e-12


def native(raw):
    groups = [v for pair in zip(EARLY,GROUPS) for v in pair]
    accepted = []
    passed = True
    for lo,hi in [(3000,16000),(5000,20000)]:
        x = band(raw,lo,hi)
        p = power(x)
        marks = [anchors(row,p) for row in groups]
        for delay in [2.98,3.18]:
            hits = sum(plant(x,i,delay) for i in np.concatenate(marks))
            print('control',lo,hi,delay,hits,'of 26')
            passed &= hits>=24
        for shift in ([0,-.5,.5] if lo==3000 else [0]):
            patterns = []
            for tag,ix in zip(MARKS,marks):
                ac = np.array([envelope(x[k-ms(1):k+ms(11)]) for k in ix+ms(shift)])
                if lo==3000 and shift==0:
                    for k,v in zip(ix,ac):
                        np.testing.assert_allclose(unit(v-v.mean()),feature(x,k),atol=1e-10,rtol=0)
                lag = np.rint(100*GRID[ac.argmax(1)]).astype(int)
                print('native',lo,shift,tag,'peaks',*(f'{v/100:.2f}' for v in lag),
                      'long-short',*(f'{v:+.5f}' for v in contrast(GRID,ac)))
                if len(ix)==5:
                    patterns.append(all(310<=k<=325 for k in lag[:2]) and all(290<=k<=305 for k in lag[2:]))
            accepted.append(patterns)
            print('summary',lo,shift,'first2 long last3 short',*patterns)
    print('check 26 primary curves against GF-03')
    print('decision native calibrated',bool(passed),'stable by group',*np.all(accepted,axis=0))


if __name__=='__main__':
    folder,record = map(Path,sys.argv[1:])
    g,groups = recover(folder,record)
    detector(g,groups)
    native(read(record))
