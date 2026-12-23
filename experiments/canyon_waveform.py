"""CY-05 | python -IB canyon_waveform.py PRIVATE_CACHE"""
from pathlib import Path
from hashlib import sha256
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from canyon_delay import FROZEN,MS,RATE,analyze,band,read,samples


def delays(templates,receiver,anchors,r=70,verify=False):
    width = samples(10)
    span = samples(r)
    lags = []
    scores = []
    for template,i in zip(templates,anchors):
        v = receiver[i-width-span:i+width+span+1]
        dot = np.correlate(v,template,'valid')
        energy = np.r_[0.,np.cumsum(v*v)]
        norm = (energy[len(template):]-energy[:-len(template)])*(template@template)
        assert np.min(norm)>0 and len(norm)==2*span+1
        curve = abs(dot)/np.sqrt(norm)
        best = np.argmax(curve)
        if verify:
            blocks = np.lib.stride_tricks.sliding_window_view(v,len(template))
            unit = blocks/np.linalg.norm(blocks,axis=1)[:,None]
            direct = abs((unit*(template/np.linalg.norm(template))).sum(1))
            np.testing.assert_allclose(curve,direct,atol=1.e-8,rtol=0)
            assert best==np.argmax(direct)
        lags.append(best-span)
        scores.append(curve[best])
    return np.asarray(lags),np.asarray(scores)


def summarize(anchors,lags):
    values = lags.reshape(2,4)*MS
    medians = np.median(values,axis=1)
    change = medians[1]-medians[0]
    errors = abs(values-medians[:,None])
    scatter = max(MS,1.4826*np.median(errors))
    ratio = change/scatter
    prediction = np.stack([np.median(np.delete(values,j,axis=1),axis=1) for j in range(4)],axis=1)
    success = (abs(prediction-values)<=2).sum(1)
    support = bool(min(success)>=3)
    collisions = sum(np.diff(np.sort(anchors+lags))<=samples(8))
    passed = support and min((errors<=4).sum(1))>=3 and abs(ratio)>=5 and not collisions
    return (int(np.sign(change)) if passed else 0),support,(*medians,change,scatter,ratio,*success,collisions)


def challenge(y,ix,templates):
    a = ix-ix[0]+RATE//2
    h = samples(12)
    results = []
    for condition,amplitude in [('copy',1.),('stress',.5),('blank',0.)]:
        n = 0
        within = 0
        for case in (['different','shared'] if amplitude else ['none']):
            counts = []
            truth = np.repeat([samples(8),samples(16)] if case=='different' else [samples(12)]*2,4)
            for m,start in enumerate(range(1,90,2)):
                first = start*RATE-RATE//2
                z = y[first:first+2*RATE,3].copy()
                shift = truth.copy()
                if condition=='stress':
                    shift += np.tile(np.roll([-6,-2,2,6],m),2)
                if amplitude:
                    for i,j in zip(ix,a+shift):
                        z[j-h:j+h+1] += amplitude*y[i-h:i+h+1,0]
                lag,_ = delays(templates,z,a)
                sign,support,_ = summarize(a,lag)
                counts.append((sign,support,int(sum(abs(lag-shift)*MS<=1)) if amplitude else 0))
            signs,held,hits = np.asarray(counts).T
            print('control',condition,case,'within1',sum(hits) if amplitude else '-',
                  'supported',sum(held),'splits +/0/-',*(sum(signs==i) for i in (1,0,-1)))
            n += len(signs)*8
            within += sum(hits)
            if case=='different':
                positive = np.mean(signs==1)
            else:
                false = np.mean(signs!=0)
        results.append(bool(false<=.1 and (not amplitude or (within/n>=.8 and positive>=.8))))
    return results


def run(root):
    a,strong,stable = analyze(root,False)
    assert sha256(a.tobytes()).hexdigest()==FROZEN and (strong[1:]&stable[1:]).all()
    x = read(root)
    signs = []
    calibration = []
    support = []
    print('check columns A_ms B_ms B-A_ms scatter_ms ratio heldA heldB collisions split_sign')
    for lo,hi,r in [(1800,4200,70),(1800,4200,30),(1200,3600,70)]:
        y = band(x,lo,hi)
        for num,ix in enumerate(a[1:],2):
            templates = [y[i-samples(10):i+samples(10)+1,0] for i in ix]
            print('pair',num,lo,hi,r)
            for ch in [4,2,3]:
                lag,peaks = delays(templates,y[:,ch-1],ix,r,ch==4)
                sign,held,fields = summarize(ix,lag)
                signs.append(sign)
                support.append(held)
                print('clicks',ch,*(f'{v:+.4f}' for v in lag*MS))
                print('correlation',ch,*(f'{v:.4f}' for v in peaks))
                print('summary',ch,*(f'{v:+.4f}' for v in fields[:5]),*fields[5:],sign)
            if (lo,r)==(1800,70):
                calibration.append(challenge(y,ix,templates))
    valid,stress,blank = np.all(calibration,axis=0)
    same = abs(sum(signs[::3]))==6 and -signs[0] not in signs
    decision = 'inconclusive'
    if valid and blank and support[0] and support[3]:
        if not same:
            decision = 'no robust split'
        elif stress:
            decision = 'split'
    print('check all 48 real channel 4 correlations vs direct window norms and inner products')
    print('decision',decision,'copy stress blank',calibration,'primary support',support[0],support[3])


if __name__=='__main__':
    run(Path(sys.argv[1]))
