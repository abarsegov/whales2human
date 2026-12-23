"""CY-04 | python -IB canyon_delay.py PRIVATE_CACHE"""
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from canyon_weak import analyze
from canyon_rhythm import RATE,band,read

FROZEN = 'c758d53d38088582943fffa95c2c3df4b1730870369984e129422934814e2ac3'
MS = 1000/RATE


def samples(ms):
    return round(ms/MS)


def power(x):
    return np.convolve(x*x,np.ones(39)/39,mode='same')


def center(e,i,radius=0):
    # Each pick includes a local background window, including source picks.
    r = samples(radius)
    k = i-r+np.argmax(e[i-r:i+r+1]) if r else i
    offsets = np.arange(-samples(8),samples(8)+1)
    noise = np.median(e[i-samples(70):i+samples(70)+1])
    w = np.maximum(e[k+offsets]-noise,0.)
    if w.sum()<=0:
        raise ValueError('no positive centroid weight')
    return k,k+float(w@offsets)/w.sum()


def pick(e,anchors,r=0):
    peaks,times = zip(*(center(e,i,r) for i in anchors))
    return np.array(peaks),np.array(times)-anchors


def measure(e,ix,source,r=70):
    peaks,offsets = pick(e,ix,r)
    delay = (offsets-source)*MS
    duo = delay.reshape(2,4)
    med = np.median(duo,axis=1)
    err = abs(duo-med[:,None])
    scale = max(MS,1.4826*np.median(err))
    change = med[1]-med[0]
    consistent = (err<=4).sum(1)
    conflicts = int((np.diff(np.sort(peaks))<=samples(8)).sum())
    score = change/scale
    split = int(np.sign(score)) if abs(score)>=5 and min(consistent)>=3 and not conflicts else 0
    return delay,split,(med[0],med[1],change,scale,score,*consistent,conflicts)


def calibrate(y,ix,source):
    radius = samples(12)
    assert np.diff(ix).min()>2*radius
    n = 0
    ok = 0
    # Keep the original background on each side and never splice pulses together.
    for scenario in ['different','shared']:
        truth = np.repeat([samples(8),samples(16)] if scenario=='different' else [samples(12)]*2,4)
        results = []
        for start in range(1,90,2):
            a = ix-ix[0]+RATE//2
            origin = start*RATE-RATE//2
            v = y[origin:origin+2*RATE,3].copy()
            assert len(v)==2*RATE and a[-1]+samples(100)<len(v)
            for i,j in zip(ix,a+truth):
                v[j-radius:j+radius+1] += y[i-radius:i+radius+1,0]
            lags,sign,_ = measure(power(v),a,source)
            results.append((sign,int((abs(lags-truth*MS)<=1).sum())))
        signs,counts = np.asarray(results).T
        print('control',scenario,'within1',sum(counts),'of',8*len(results),
              'splits +/0/-',*(sum(signs==v) for v in (1,0,-1)))
        ok += sum(counts)
        n += 8*len(results)
        if scenario=='different':
            positive = np.mean(signs==1)
        else:
            false_split = np.mean(signs!=0)
    return bool(ok/n>=.80 and positive>=.80 and false_split<=.10)


def run(root):
    a,strong,stable = analyze(root,False)
    assert sha256(a.tobytes()).hexdigest()==FROZEN
    assert (strong[1:]&stable[1:]).all() and not (strong[0]&stable[0]).all()
    x = read(root)
    signs = []
    controls = []
    print('check columns A_ms B_ms B-A_ms scatter_ms ratio nA nB collisions split_sign')
    for lo,hi,r in [(1800,4200,70),(1800,4200,30),(1200,3600,70)]:
        y = band(x,lo,hi)
        e = [power(t) for t in y.T]
        for num,ix in enumerate(a[1:],2):
            source = pick(e[0],ix)[1]
            print('pair',num,lo,hi,r)
            for ch in [4,2,3]:
                delay,sign,fields = measure(e[ch-1],ix,source,r)
                print('clicks',ch,*(f'{v:+.4f}' for v in delay))
                print('summary',ch,*(f'{v:+.4f}' for v in fields[:5]),*fields[5:],sign)
                signs.append(sign)
            if (lo,r)==(1800,70):
                controls.append(calibrate(y,ix,source))
    reference = signs[::3]
    same = abs(sum(reference))==len(reference)
    opposite = same and -reference[0] in signs
    passed = same and not opposite and all(controls)
    print('decision',passed,'controls',*controls,'ch4 splits',*reference,'opposite',opposite)


if __name__=='__main__':
    run(Path(sys.argv[1]))
