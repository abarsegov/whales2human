"""FL145. Exact consequences of changing one current instruction."""
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from panel import check,loss,scores,Forecast


def rescore(rows,changes):
    modified = [Forecast(x._replace(mark=not x.mark),prior,p,q) if j in changes else r
                for j,r in enumerate(rows) for x,prior,p,q in [r]]
    _,(h,g,u) = scores(modified)
    return h-g


def every(rows):
    per = Counter(r.slot.group for r in rows)
    def value(r):
        x,_,p,q = r
        # Positive contribution of applying the adjustment rather than history.
        raw = loss(x.outcome,p)-loss(x.outcome,q)
        assert raw==(q-p)*(2*x.outcome-p-q)
        return raw/(len(per)*per[x.group])
    return [value(r) for r in rows]


def study(name,entry):
    rows,g,u = entry
    details = name in ('none','sw16_130')
    changes = every(rows)
    assert sum(a for a,r in zip(changes,rows) if r.slot.mark)==g
    assert sum(a for a,r in zip(changes,rows) if not r.slot.mark)==-u
    result = []
    for mark,lab in ((False,'extra'),(True,'miss')):
        pairs = [(g-w if mark else g+w,i) for i,(w,r) in enumerate(zip(changes,rows))
                 if r.slot.mark==mark]
        n = len(pairs)
        low,j = min(pairs)
        high,k = max(pairs)
        assert sum(v for v,i in pairs)/n==g-(g if mark else u)/n
        if details:
            assert rescore(rows,{j})==low and rescore(rows,{k})==high
        neutral = sum(v==g for v,i in pairs)
        harm = sum(v<g for v,i in pairs)
        ties = sum(v==0 for v,i in pairs)
        failures = [i for v,i in pairs if v<0]
        blocks = len({rows[i].slot.group for i in failures})
        print(name,lab,n,neutral,harm,len(failures),ties,blocks,
              '%.12f %.12f'%(float(low),float(high)))
        result.append(low>0)
    waits = {i for i,r in enumerate(rows) if r.slot.mark and not r.slot.ended}
    delay = g-sum(changes[i] for i in waits)
    if details:
        assert delay==rescore(rows,waits)
    print(name,'incomplete removed',len(waits),sum(changes[i]!=0 for i in waits),
          '%.12f %.12f'%(float(g),float(delay)))
    return result+[delay>0]


def main(path,table):
    saved = check(path,table)
    print('omit, flip, n unchanged worsened loss_to_history ties_to_history losing_blocks min max')
    print('incomplete removed count changed before after')
    ok = [study(k,v) for k,v in saved.items()]
    print('full strict pass extra miss completion',*ok[0])
    print('strict deletion passes out of 27',*map(sum,zip(*ok[1:])))
    print('uniform identities and direct rescores verified')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
