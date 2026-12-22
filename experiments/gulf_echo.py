"""GF-02: predict the later clicks of a possible delayed arrival."""
from pathlib import Path
import sys

import numpy as np
from scipy.signal import fftconvolve

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gulf_fourth import FS, GROUPS, PRE, POST, ms, center, power, band, read


EARLY = [(279.8733,96.8,149.6,87.8,79.8),
         (284.6353,101.5,130.8,92.3,72.5),
         (288.8572,108.7,131.4,88.3,84.2)]
SLOPES = np.arange(-10,11)/1000
STEPS = np.r_[np.arange(-330,-39,10), np.arange(40,331,10)]
Q = ms(.75)
NEIGHBOR = ms(12)


def anchors(record,p):
    t, *g = record
    return np.array([center(p,t+u/1000) for u in np.cumsum([0]+[v for v in g if v is not None])])


def candidate(x,template,delay,origin,late,noise,masked,plant):
    # Compute all slopes at once within a small piece of the record.
    predicted = origin+np.rint(delay*(1+SLOPES)).astype(int)
    lo, hi = predicted[0]-Q, predicted[-1]+Q
    start = lo-PRE
    w = x[start:hi+POST].copy()
    if plant is not None:
        slope, db, sign = plant
        loc = origin+round(delay*(1+slope))-start
        w[loc-PRE:loc+POST] += sign*(10**(db/20))*template
    # The four template centers are separated by >70 ms and shift by
    # <5 ms, so a different injected click cannot reach this piece.
    dot = fftconvolve(w,template[::-1],mode='valid')
    length = len(template)
    sums = np.r_[0.,np.cumsum(w*w)]
    energy = sums[length:]-sums[:-length]
    scores = np.abs(dot)/(np.linalg.norm(template)*np.sqrt(np.maximum(1e-30,energy)))
    assert len(scores)==hi-lo+1 and scores.max() <= 1.000001
    peak = int(scores.argmax())
    check = w[peak:peak+length]
    direct = abs(check@template)/(np.linalg.norm(template)*np.linalg.norm(check))
    assert abs(scores[peak]-direct)<1e-7
    allowed = np.ones(len(scores),bool)
    if masked:
        times = np.arange(lo,hi+1)
        for k in late:
            allowed &= np.abs(times-k)>NEIGHBOR
    ok = allowed & (power(w)[PRE:PRE+len(scores)]>=noise*10**.8)
    index = predicted[:,None]-lo+np.arange(-Q,Q+1)
    return np.where(ok,scores,0.)[index].max(axis=1),allowed[index].any(axis=1)


def scan(x,early,late,noise,shift=0,*,masked=True,plant=None):
    curves = [candidate(x,x[k-PRE:k+POST],int(k-early[0]),late[0]+ms(shift),late,
                        noise,masked,plant) for k in early[1:]]
    scores,available = (np.stack(z) for z in zip(*curves))
    metric = np.sort(scores,axis=0)[-2]
    i = int(np.argmax(metric))
    return metric[i],SLOPES[i],scores[:,i],available[:,i].sum()


def describe(name,result):
    value,slope,peaks,count = result
    print(name,'score %.5f slope %.3f available %d peaks' % (value,slope,count),
          ' '.join('%.5f' % a for a in peaks))


def run(wave,low,high,primary):
    x = band(wave,low,high)
    p = power(x)
    noise = np.median(p)
    print('band',low,high)
    supported,failed = [],[]
    for i,(one,two) in enumerate(zip(EARLY,GROUPS),1):
        a = anchors(one,p)
        b = anchors(two,p)
        assert min(p[np.r_[a,b]]) >= noise*10**1.1
        assert min(np.diff(a))>ms(70)
        args = x,a,b,noise
        print('pair',i,'delay_ms %.5f' % (1000*(b[0]-a[0])/FS))
        real = scan(*args)
        describe('real',real)
        describe('unmasked',scan(*args,masked=False))
        ref = np.array([scan(*args,shift=s)[0] for s in STEPS])
        assert len(ref) == 60
        at_least = (ref>=real[0]).sum()
        print('controls reaching score',at_least,'passing',(ref>=.60).sum(),'max %.5f' % ref.max())
        supported.append(real[0]>=.60 and at_least<=1)
        if primary:
            counts = []
            for db in [-6,-12,-18]:
                test = [scan(*args,plant=(s,db,sign))[0] for s in [-.005,0.,.005] for sign in [-1,1]]
                counts.append(sum(v>=.60 for v in test))
            displaced = sum(scan(*args,shift=s,plant=(.005,-12,-1))[0]>=.60 for s in STEPS)
            print('recovered of six at -6 -12 -18 dB',*counts,'displaced at -12 of 60',displaced)
            failed.append(real[0]<.60 and counts[1]==6 and displaced>=48)
    if primary:
        print('no simple copy prediction',
              'challenged' if any(supported) else 'supported at -12 dB' if all(failed) else 'inconclusive')


if __name__ == '__main__':
    wave = read(Path(sys.argv[1]))
    run(wave,3000,16000,True)
    run(wave,5000,20000,False)
