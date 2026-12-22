"""GF-03. Withhold each pair before comparing click-envelope structure."""
from pathlib import Path
import sys
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.signal import hilbert

sys.path.insert(0,str(Path(__file__).resolve().parent))
from gulf_echo import EARLY, GROUPS, anchors
from gulf_fourth import FS, ms, power, read, band

GRID = np.arange(240,381)/100


def unit(x):
    z = np.linalg.norm(x)
    assert np.isfinite(z) and z>0
    return x/z


def feature(x,i):
    envelope = np.abs(hilbert(x[i-ms(1):i+ms(11)]))
    lag = [ms(g) for g in GRID]
    score = np.array([unit(envelope[k:])@unit(envelope[:-k]) for k in lag])
    smooth = gaussian_filter1d(score, sigma=5, mode='reflect', truncate=4.)
    return unit(smooth-smooth.mean())


def run(wave,low,high):
    print('band',low,high)
    x = band(wave,low,high)
    p = power(x)
    noise = np.median(p)
    features,positions,protos = {},{},{}
    for i,groups in enumerate(zip(EARLY,GROUPS)):
        for cls,g in enumerate(groups):
            t = anchors(g,p)
            assert p[t].min() >= 10**1.1*noise
            positions[i,cls] = t
            features[i,cls] = a = np.stack([feature(x,k) for k in t])
            protos[i,cls] = unit(a.mean(axis=0))
    counts = np.zeros(2,dtype=int)
    minimum = []
    group_ok = []
    for i in range(3):
        tests = [j for j in range(3) if j != i]
        v = np.stack([protos[j,1]-protos[j,0] for j in tests])
        for cls in (0,1):
            a = features[i,cls]
            margins = (a@v.T).mean(axis=1)
            right = np.sum(margins*(2*cls-1)>0)
            counts[cls] += right
            group_ok.append(2*right>=len(a))
            if cls:
                minimum.append(margins[0])
            print(i+1,'late' if cls else 'early','correct',right,'of',len(a),
                  'peaks',' '.join('%.2f' % q for q in GRID[a.argmax(axis=1)]),
                  'margins',' '.join('%.4f' % q for q in margins))
        first = positions[i,1][0]
        lo = first-ms(112)
        k = lo+int(np.argmax(p[lo:first-ms(82)+1]))
        u = feature(x,k)
        diff = v@u
        level = 10*np.log10(p[k]/noise)
        print('precursor',i+1,'dB %.3f before_ms %.3f hypothetical_ms %.3f' %
              (level,1000*(first-k)/FS,1000*(k-positions[i,0][0])/FS),
              'peak %.2f by pair %.5f %.5f mean %.5f' % (GRID[u.argmax()],*diff,diff.mean()))
        if i==2:
            target,db = diff,level
    ok = bool(counts[0]>=12 and counts[1]>=9 and all(group_ok) and min(minimum)>0)
    print('correct early/15 late/11',*counts,'first min %.5f' % min(minimum),'calibrated',ok)
    if not ok or db < 20:
        print('inconclusive')
    else:
        print('match',bool(target.min()>0 and target.mean()>=min(minimum)))


if __name__ == '__main__':
    wave = read(Path(sys.argv[1]))
    run(wave,3000,16000)
    run(wave,5000,20000)
