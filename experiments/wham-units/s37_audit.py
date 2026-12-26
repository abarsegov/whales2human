"""S37 retrospective numerical audit. Never writes the original or any substitute study result."""
from pathlib import Path
import math,sys,time
from functools import lru_cache
import numpy as np
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
import s37_check as ck
from s37_forecast_check import _calculate
from s37_forecast import circular,EMIT,kernel,CHOICES,PHASES

@lru_cache(maxsize=1024)
def direct(signs,bridge):
    # Same kernel as the sealed forecast. Fold the linear convolution on the circle.
    prior=np.full(PHASES,1/PHASES)
    w=kernel/kernel.sum()
    contributions=[]
    for j,x in enumerate(signs):
        obs=EMIT if x==1 else 1-EMIT
        joint=prior*obs
        p=float(np.sum(joint))
        if j>=bridge:
            contributions.append(math.log(p))
        full=np.convolve(joint/p,w)
        prior=full[:PHASES].copy()
        prior[:-1]+=full[PHASES:]
        assert np.all(prior>=0) and abs(prior.sum()-1)<1e-12
    return math.fsum(contributions)


def audit(items,rows):
    maximum=np.zeros(21)
    failures=np.zeros(21,int)
    max_direct=0.
    changed={'vs_wave':0,'margin':0,'transfer':0}
    temporary={}
    threshold=math.log(100.)
    for key,ts,ss,left,right,rec,tail,x,b in items:
        r=rows[key]
        L=len(ss)
        original=np.array(list(map(float,r['scores'].split())))
        reference=np.array(_calculate(x,b,L))
        error=abs(original-reference)
        assert np.isfinite(error).all()
        maximum=np.maximum(maximum,error)
        failures+=(error>1e-8)
        original_curve=circular(x)
        fft=np.log(np.where(np.array(x)>0,original_curve,1-original_curve))[b:].sum()
        assert abs(original[-1]-fft)<1e-11
        stable=direct(x,b)
        max_direct=max(max_direct,abs(stable-reference[-1]))
        # Only replace the Wave score in a separate diagnostic object in memory.
        values=original.copy()
        values[-1]=stable
        d=dict(r,scores=' '.join(map(str,values)))
        if int(r['k']):
            idx=CHOICES.index(tuple(int(r[col]) for col in ('k','a','q')))
            for scores,is_new in [(original,False),(values,True)]:
                wave=scores[idx]-scores[-1]
                margin=scores[idx]-max(np.delete(scores,idx))
                passed=int(len(tail)>=48 and margin>=threshold)
                if not is_new:
                    assert abs(wave-float(r['vs_wave']))<1e-12 and abs(margin-float(r['margin']))<1e-12
                    assert passed==int(r['transfer'])
                else:
                    changed['vs_wave']+=int((wave>=threshold)!=(float(r['vs_wave'])>=threshold))
                    changed['margin']+=int((margin>=threshold)!=(float(r['margin'])>=threshold))
                    changed['transfer']+=int(passed!=int(r['transfer']))
                    d.update(vs_wave=str(wave),margin=str(margin),transfer=str(passed),
                             detected=str(passed*int(r['aligned'])))
        temporary[key]=d
    print('Original FFT rows over tolerance',int(failures[-1]),'max',maximum[-1],
          'other predictors over tolerance',int(sum(failures[:-1])),'max',max(maximum[:-1]),flush=True)
    print('Direct convolution vs matrix max',max_direct,'changed flags',changed,flush=True)
    assert max_direct<=1e-8 and not sum(failures[:-1]) and failures[-1]>0
    assert not any(changed.values())
    return temporary


def main():
    start=time.process_time()
    assert ck.toy()
    raw,pred,keep,ticks,tracks=ck.inspect_frames()
    truth=ck.read('s37-truth.csv',('draw','case','region'))
    continuation=ck.read('s37-continuation.csv',('draw','case','receiver'))
    quality=ck.read('s37-quality.csv',('draw','case','receiver','region'))
    results=ck.read('s37-results.csv',('draw','case','arm','view'))
    summary=ck.read('s37-summary.csv',('arm','case'))
    gates=ck.read('s37-gates.csv',('arm',))
    assert tuple(map(len,[truth,continuation,quality,results,summary,gates]))==(720,480,960,4080,50,5)
    ck.archive(results,raw,pred,keep,tracks)
    data=ck.source_and_targets(truth,continuation,quality)
    items=list(ck.tasks(data,ticks,pred,keep,tracks))
    assert len(items)==len(results)
    diagnostic=audit(items,results)
    ck.decisions(diagnostic,items)
    # Check unmodified aggregate outputs against unmodified results.
    ck.summaries(results,summary,gates)
    elapsed=time.process_time()-start
    assert elapsed<900
    print('DIAGNOSTIC ONLY. Original S37 stopped. All 4080 categorical decisions unchanged. CPU',round(elapsed,3))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    with threadpool_limits(limits=1):
        main()
