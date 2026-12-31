"""FL152. Reproduce the direct AUTEC comparison and independently check witnesses."""
from collections import Counter
from contextlib import redirect_stdout
from hashlib import sha1
import io
from math import dist
from pathlib import Path
import subprocess
import sys
import types

PIN = '9b054c7fff49d1523c619abb580fc61be8b24f4d'
EPS = 1e-6


def load(path):
    data = path.read_bytes().replace(b'\r\n',b'\n')
    assert sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==PIN
    mod = sys.modules['transit'] = types.ModuleType('transit')
    mod.__file__ = str(path.resolve())
    exec(compile(data,'score.py','exec'),mod.__dict__)
    mod.ROOT = Path(subprocess.check_output(
        ['git','rev-parse','--show-toplevel'],text=True).strip())
    assert mod.BASE=='39df4cc25ff3271bc66df2bb73a8aa34e459c36d'
    return mod


def position(track,t):
    assert track[0][0]<=t<=track[-1][0]
    for a,b in zip(track,track[1:]):
        if a[0]<=t<=b[0]:
            f = (b[0]-t)/(b[0]-a[0])
            return tuple(f*x+(1-f)*y for x,y in zip(a[1:],b[1:]))
    raise AssertionError


def checkfit(phones,tracks,case,fit):
    deltas = []
    points = []
    for mark,tid,t in zip((case.cue,case.target),(case.a,case.b),fit,strict=True):
        p = position(tracks[tid],t)
        points.append(p)
        errors = {mic:tick/10000-t-dist(p,phones[mic])/1495 for tick,mic,_ in mark.peaks}
        assert sorted(errors)==sorted(case.triple)
        assert all(abs(e)<=.00705+1e-11 for e in errors.values())
        deltas.append(errors)
    assert all(abs(deltas[1][m]-deltas[0][m])<=.00310+1e-11 for m in case.triple)
    return fit[1]-fit[0]-dist(*points)/1495


def earlier(v):
    return min(v[q] for q in ('emission','three','transit')) < -EPS


def dataset(path):
    mod = load(path)
    with redirect_stdout(io.StringIO()):
        phones,tracks,cases = mod.prepare(mod.parent_module(),25)
        rows = mod.evaluate(phones,tracks,cases,False)
    assert len(rows)==718 and sum(c.hit for c in cases)==35
    keep = {c.key for c in mod.representatives(cases)}
    assert len(keep)==631 and len({c.key for c in cases})==718
    chosen = [v for v in rows if v[0].key in keep]
    assert len(chosen)==631
    raw = [x for x in rows if x[1] is not None]
    reps = [x for x in chosen if x[1] is not None]
    assert len(raw)==599 and sum(c.hit for c,_,_ in raw)==31 and len(reps)==530
    assert sorted(Counter(c.block for c,_,_ in reps).items())==list(enumerate([243,189,51,47]))
    fits = {c.key:checkfit(phones,tracks,c,w) for c,w,_ in raw}
    print('issues resolved representatives witnessed raw and representative',937,718,631,599,530)
    for mode,extra,emission,transit in [('nominal',58,185,428),('stress',12,77,271)]:
        budgets = [m[mode] for c,w,m in reps]
        assert all(m is not None for m in budgets)
        counts = [sum(m[k]<-EPS for m in budgets) for k in ('emission','two','three','transit')]
        assert counts==[emission,312,370,transit]
        survivors = [m for m in budgets if min(m['emission'],m['three'])>=-EPS]
        assert len(survivors)==160 and sum(earlier(m) for m in survivors)==extra
        assert all(not earlier(m[mode]) for c,w,m in raw if fits[c.key]>=0)
        print(mode,'emission, two, three, transit',*counts,'pass order',len(survivors),
              'extra',extra,'pass previous',160-extra)
    print('six-pick fits verified, 31 raw forecast hits')
    return mod,phones,tracks,raw,keep,fits


if __name__=='__main__':
    dataset(Path(sys.argv[1]))
