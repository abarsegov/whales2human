"""Challenge the four WLR29-04 leads. Arguments as for s07.py."""
from contextlib import redirect_stdout
from itertools import accumulate
from pathlib import Path
import io
import random
import runpy
import wave

import numpy as np

here = Path(__file__).resolve().parent
buf = io.StringIO()
with redirect_stdout(buf):
    pre = runpy.run_path(str(here/"s07.py"))
assert buf.getvalue().splitlines() == (here/"s07.txt").read_text(encoding="utf8").splitlines()
print("original search replay matched",flush=True)
audio, formats, train, template, rows, controls, orig, q, D = (
    pre[x] for x in ("audio","formats","train","template","rows","controls","original","q","D"))


def measure(i):
    hz,ch,n = formats[i]
    assert ch == 2
    with wave.open(str(audio/f"{i}.wav")) as f:
        y=np.frombuffer(f.readframes(n),dtype="<i2").reshape(n,ch).astype(float)
    h=np.fft.rfftfreq(n,1/hz)
    coeff=np.fft.rfft(y,axis=0)
    coeff[(h<2000)|(h>min(30000,.45*hz))]=0
    z=np.abs(np.fft.irfft(coeff,n=n,axis=0))
    z/=np.maximum(1,np.median(z,axis=0))
    bins=(np.arange(n,dtype="int64")*4000+hz)//(2*hz)
    peak=np.zeros((bins[-1]+1,ch))
    np.maximum.at(peak,bins,z)
    pad=np.pad(peak,((2,2),(0,0)))
    amp=np.maximum.reduce([pad[j:j+len(peak)] for j in range(5)])

    def search(pattern, center=False, verify=True):
        if pattern is None:
            return None
        last, parts=pattern
        lo=996 if center else 0
        hi=min(1005,len(amp)-last) if center else len(amp)-last
        if hi<=lo:
            return None
        scores=[]
        for marks in parts:
            response=np.stack([amp[lo+t:hi+t] for t in marks])
            scores.append(np.partition(response,1,axis=0)[1].min(axis=1))
        stats=np.minimum.reduce(scores)
        best=int(stats.argmax())
        if verify:
            vals=[]
            for group in parts:
                for channel in range(ch):
                    v=[]
                    for t in group:
                        cell=lo+best+t
                        a,b=np.searchsorted(bins,[cell-2,cell+3])
                        v.append(z[a:b,channel].max())
                    vals.append(sorted(v)[1])
            assert abs(min(vals)-stats[best])<1e-10
        return float(stats[best])
    return search


def single(scan,r):
    return [scan(template([train(r,k)]),True) for k in range(3)]


count=np.zeros(3,int)
eligible=0
for i,r in controls.items():
    n,gaps,t=q["ticks"](r)
    if n>=5 and len(t)==n and min(gaps)>=D(".015"):
        eligible+=1
        score=single(measure(i),r)
        count += np.array([s is not None and s>=10 for s in score])
print("control crops",eligible,"forward reverse rotated",*count,flush=True)
calibrated=count[0]>max(count[1:])
for i,clock,pair,line in ((496,"gaps","XZ",None),(697,"S01","BY",3899),
                          (1305,"gaps","BY",119),(1330,"gaps","BY",118)):
    scan=measure(i)
    targets=[rows[clock][x] for x in pair]
    a,b,c=[scan(template([train(r,k) for r in targets])) for k in range(3)]
    gen=random.Random(4592+i)
    shuffled=[]
    for rep in range(199):
        block=[]
        for r in targets:
            n,gaps,t=q["ticks"](r)
            intervals=list(gaps)
            gen.shuffle(intervals)
            block.append(tuple(accumulate(intervals,initial=t[0])))
        v=scan(template(block),verify=False)
        if v is not None:
            shuffled.append(v)
    at_least=sum(v>=a for v in shuffled)
    passed=(calibrated and i not in controls and len(shuffled)==199 and
            a>=10 and b is not None and c is not None and a>max(b,c) and not at_least)
    print(i,clock,pair,"stereo",*(None if x is None else round(x,3) for x in (a,b,c)),
          "shuffles >=",at_least,"of",len(shuffled),"retained",passed,flush=True)
    if line:
        alt=orig[line-2]
        v=single(scan,alt)
        print(i,"duration alternative",line,"near crop",*(None if x is None else round(x,3) for x in v))
