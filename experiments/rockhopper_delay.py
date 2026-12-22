"""RH-03. Inspect two preselected loud groups. Never assign an animal."""
from itertools import combinations
from pathlib import Path
import sys

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

sys.path.insert(0,str(Path(__file__).resolve().parent))
import rockhopper_timing as rt

MS = rt.FS/1000


def centers(audio):
    loc,db = rt.detect(audio,*rt.BANDS[0])
    sets,_ = rt.runs(loc,db)
    early, = [r.loc for r in sets if r.tag=='L']
    faint, = [r.loc for r in sets if abs(r.t[0]-9.770125)<.001]
    loud = loc[(loc>=9.74*rt.FS)&(loc<=10.17*rt.FS)&(db>25)]
    assert len(early)==4 and abs(early[0]/rt.FS-3.969286)<1e-6
    assert np.max(abs(loud/rt.FS-[9.866498,9.967406,10.072084,10.142460]))<1e-6
    return early,loud,faint


def search(z,anchor,template,lag,width):
    h = round(width*MS/2)
    a,b = int(np.ceil((lag-.3)*MS)),int(np.floor((lag+.3)*MS))
    part = z[template-h:template+h+1]
    x = part-part.mean()
    windows = sliding_window_view(z[anchor+a-h:anchor+b+h+1],len(x))
    y = windows-windows.mean(axis=1)[:,None]
    dots = np.sum(x*y,axis=1)
    corr = dots / np.sqrt(np.sum(x*x)*np.sum(y*y,axis=1))
    k = np.argmax(abs(corr))
    return np.array([corr[k],(a+k)/MS,dots[k]/np.sum(x*x)])


def evaluate(label,anchors,z,width):
    def same(lag):
        return np.array([search(z,p,p,lag,width) for p in anchors])
    answer = same(12.3)
    values = np.abs(answer[:,0])
    score = np.median(values)
    offsets = [i+.3 for i in range(4,36)]
    controls = [x for x in offsets if x!=12.3]+[-x for x in offsets]
    vals = np.array([np.median(abs(same(lag)[:,0])) for lag in controls])
    assert len(vals)==63 and 12.3 not in controls
    agree = []
    for take in combinations(range(4),3):
        triplet = answer[list(take)]
        if ((min(triplet[:,0])>=.6 or max(triplet[:,0])<=-.6)
                and np.ptp(triplet[:,1])<=.25):
            agree.append(take)
    strongest = np.array([max(abs(search(z,p,t,12.3,width)[0]) for t in anchors if p!=t)
                           for p in anchors])
    print(label, 'width',width,'median %.4f rank %d/64 max control %.4f at %.1f'%
          (score,1+sum(vals>=score),max(vals),controls[np.argmax(vals)]),
          'coherent',bool(agree),'passes',bool(agree and score>max(vals)),
          'same wins',int(sum(values>strongest)))
    for i,((rho,lag,ratio),control) in enumerate(zip(answer,strongest)):
        print('  %d r %+.4f lag %.5f gain %+.5f other %.4f'%(i+1,rho,lag,ratio,control))
    return answer


def main(path):
    x = rt.read(path)
    early,loud,faint = centers(x)
    print('loud times',*('%.6f'%(p/rt.FS) for p in loud))
    for low,high,_ in rt.BANDS[:2]:
        z = rt.band(x,low,high)
        for width in [1,2]:
            print('band',low,high)
            late = evaluate('overlap',loud,z,width)
            evaluate('earlier',early,z,width)
            print('  best lag minus secondary energy peaks (ms)',
                  *('%+.5f'%v for v in late[[0,2,3],1]-np.array([12.287,12.378,12.276])))
            for j,p in enumerate(faint):
                pool = [(i,t) for i,t in enumerate(loud) if 4*MS <= p-t <= 35*MS]
                if not pool:
                    print('  F',j+1,'no prior loud anchor')
                for i,t in pool:
                    r,d,g = search(z,t,t,(p-t)/MS,width)
                    print('  F%d from loud %d gap %.4f r %+.4f lag %.5f gain %+.5f'%
                          (j+1,i+1,(p-t)/MS,r,d,g))


if __name__=='__main__':
    main(sys.argv[1])
