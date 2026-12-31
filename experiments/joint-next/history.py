"""FL110. Propagate the same extra onsets into each affected history."""
from collections import defaultdict
from decimal import Decimal as D
from functools import lru_cache
from itertools import product
from pathlib import Path
from statistics import median
import sys
import tempfile

sys.path.insert(0,str(Path(__file__).resolve().parent))
from bouts import (acquire,register,transform,tables,rebuild,refit,check_prefix,
                   load_may,assess,summarize)
from intervene import MODES,evidence,reconstruct,windows,score


def load(source,path,may):
    up = acquire(Path(source))
    graph = register(up)
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        root = Path(tmp)
        fixed = transform(tables(path,root)['both'])['both']
        s,original = rebuild(up,root,fixed,'attached')
        study = s.Study(original.codas,one_clock=True)
        assert all(check_prefix(s,k)==(k.run,k.cue) for k in study.pairs_all)
        predict,g = refit(s,study,graph,set())
        parent,clips = load_may(up,root,may)
        rows = assess(parent,clips,predict)
    assert len(rows)==76 and summarize(rows)==(-.00140491,.03220123)
    assert round(g,8)==-.61730328
    a,b = (windows(rows,clips,d) for d in ('140','143'))
    assert len(a)==60 and len(b)==14
    cue = {(r[3],r[4]):r[5] for r in rows}
    return parent,clips,predict,cue,a,b


def history(s,marks,line,now,extra):
    opener = next(r for r in marks if r.line==line)
    assert opener.t==now-1
    starts = [(r.t,r.focal) for r in marks if r.t<=now]
    assert all(t<=now for t,y in extra)
    for t,other in extra:
        focal = 1-other
        if opener.t-1<=t<=opener.t:
            return None
        if abs(t-opener.t)<D('.010') and focal!=opener.focal:
            return None
        starts.append((t,focal))
    # Original opener already passed with a real joiner. A clock consumes
    # only start time and role. No candidate click train is synthesized.
    computed = []
    for fc in (1,0):
        dates = sorted((t for t,f in starts if f==fc),reverse=True)
        gaps = [float(t-v) for t,v in zip(dates,dates[1:])]
        short = []
        for g in gaps[:3]:
            if g>15:
                break
            short.append(g)
        computed.append((1-fc,float(now-dates[0]),gaps[0] if gaps else None,
                         median(short) if short else None))
    prefix = [s.Coda(i,opener.date,opener.tag,opener.rec,fc,'W' if fc else '0',t,[])
              for i,(t,fc) in enumerate(starts)]
    assert s.Recording(prefix).runners(now)==computed
    return tuple(computed)


PAIRS = (('A','B'),('rate','order'))


def evaluate(s,clips,predict,cue,a,b,lists):
    @lru_cache(None)
    def at(k,past):
        run = history(s,clips[k[0]],k[1],a[k][0],past)
        return (None,None) if run is None else (run,predict(list(run),cue[k]))

    reference = {k:at(k,()) for k in a}
    for k,(run,p) in reference.items():
        assert p==a[k][3]
    for name,marks in lists.items():
        assert len(set(marks))==len(marks)<=12
        lost,inputs,probs,answers = set(),set(),set(),set()
        worlds = []
        for assignment in product((None,0,1),repeat=len(marks)):
            additions = defaultdict(list)
            for (clip,t),y in zip(marks,assignment):
                if y is not None:
                    additions[clip].append((t,y))
            replay,edits = {},{}
            for k,(now,n,y,p) in a.items():
                view = additions[k[0]]
                past = tuple(sorted((t,v) for t,v in view if t<=now))
                run,q = at(k,past)
                if run is None:
                    lost.add(k)
                    continue
                if run!=reference[k][0]:
                    inputs.add(k)
                if q!=p:
                    probs.add(k)
                assert q['rate']==p['rate'] and q['order']==p['order']
                replay[k] = now,n,y,q
                future = sorted((t,v) for t,v in view if now<t<n)
                if future:
                    edits[k] = future[0][1]
                    if edits[k]!=y:
                        answers.add(k)
            if all(c is None for c in assignment):
                assert replay==a and not edits
            worlds.append((replay,edits))
        common = set(a)-lost
        assert common==set.intersection(*(set(r) for r,_ in worlds))
        print(name,'worlds',len(worlds),'retained',min(len(r) for r,e in worlds),
              max(len(r) for r,e in worlds),'ever lost/input/probability/answer',
              len(lost),len(inputs),len(probs),len(answers))

        for panel,stable in [('retained',False),('common',True)]:
            if stable and not lost:
                print('common identical')
                continue
            for pair in PAIRS:
                other = score(b,pair,{})
                for joint in (False,True):
                    vals = []
                    for r,edits in worlds:
                        sub = {k:v for k,v in r.items() if k in common} if stable else r
                        vals.append(score(sub,pair,edits if joint else {}))
                    lo,hi = min(vals),max(vals)
                    print(panel,'-'.join(pair),'joint' if joint else 'clocks',
                          'May20 %+.8f %+.8f both %+.8f %+.8f'%(lo,hi,(lo+other)/2,(hi+other)/2))


def main(source,retag,may,library,folder):
    sys.path.append(str(Path(library).resolve()))
    base = load(source,Path(retag).resolve(),Path(may))
    data = evidence(Path(folder),Path(may))
    lists = {m:reconstruct(data,m)[1] for m in MODES}
    lists['union'] = sorted(set().union(*map(set,lists.values())))
    evaluate(*base,lists)
    print('original scores, absent worlds, prefix-only runners and recurring issues verified')


if __name__=='__main__':
    main(*sys.argv[1:])
