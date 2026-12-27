"""S44 manufactured stress tests. No panel data or network used."""
from pathlib import Path
import sys
import numpy as np
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
import s44_forecast as model
import s44_forecast_check as check
import s44_check,s44_replay,s44_score


def main():
    if not __debug__:
        raise RuntimeError('Assertions required')
    from s44_handoff import toy as handoff_toy
    handoff_toy()
    model.toy()
    import s44_acoustic as acoustic
    frozen=acoustic.frozen()
    silent=np.zeros(336000)
    for times,marks in (acoustic.continuation(silent,frozen),model.known_detector(silent)):
        assert not len(times) and not len(marks)
    assert frozen[0].shape==(257,2)
    assert check.toy()
    r=np.random.default_rng(7843371)
    paths=[(),(1,),(-1,1),(-1,)*100,(1,)*100,(-1,1)*50,(1,1,-1)*34,
           (-1,1,-1)*32+(1,1,-1)*32,(1,)*32+(-1,)*33+(1,)*34,
           (-1,1,-1,1,1,-1,-1,-1)*32]
    paths.extend(tuple(map(int,r.choice([-1,1],n))) for n in (10,47,48,65,90,96,147,232))
    for d,x in enumerate(paths):
        for b in {0,min(18,len(x)),len(x)}:
            for k,a,q in [(0,0,0),*model.CHOICES]:
                result=model.forecast(x,b,50+d,k,a,q)
                assert check.check_forecast(x,b,50+d,k,a,q,{t:str(y) for t,y in result.items()})
    print('PASS manufactured lists',len(paths),'comparisons',len(check.DIFFERENCES),
          'max score difference',max(check.DIFFERENCES))


if __name__=='__main__':
    with threadpool_limits(limits=1):
        main()
