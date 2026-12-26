"""LC-03. Is the first subsequent B onset also logged from A?"""
from collections import defaultdict
from statistics import mean
from pathlib import Path
import sys

from listener_credits import read, rebuild, bounds
from reply_allocation import independent, original, latest, race


def summarize(w, outcomes):
    exchanges = defaultdict(list)
    last, block = {}, 0
    for key, r in sorted(w.items(), key=lambda pair: (pair[1].cue.tag, pair[1].cue.start)):
        tag = r.cue.tag
        if r.cue.start-last.get(tag, -1e9) > 60:
            block += 1
        last[tag] = r.cue.start
        exchanges[tag,block].append(key)
    mixed = {k:v for k,v in exchanges.items() if len({w[i].strict for i in v}) == 2}
    print('Directed exchanges', len(exchanges), 'mixed', len(mixed),
          'windows in mixed', sum(map(len,mixed.values())))
    for name, positives in outcomes.items():
        def rates(ids):
            return [mean(i in positives for i in ids if w[i].strict == flag) for flag in [True,False]]
        by_date = defaultdict(list)
        for (tag, _), keys in mixed.items():
            a,b = rates(keys)
            by_date[tag[:-1]].append(a-b)
        a,b = rates(w)
        print(name, 'strict/loose-only successes', sum(w[i].strict for i in positives),
              sum(not w[i].strict for i in positives), 'pooled', round(a-b,5))
        if by_date:
            print('  exchange', round(mean(x for v in by_date.values() for x in v),5),
                  'date', round(mean(mean(v) for v in by_date.values()),5),
                  'date:n,mixed gap', {k:(len(v),round(mean(v),5)) for k,v in by_date.items()})


def main(args):
    data, pressure = read(*map(Path, args))
    w, _ = rebuild(data, pressure)
    first = {i:r.answers()[0] for i,r in w.items() if r.answers()}
    paired = {b.key for b in first.values()}
    seen = [{b.key for i,b in first.items() if w[i].strict == f} for f in (True,False)]
    print('Distinct first B, after strict, after loose-only, shared', len(paired),
          *map(len, seen), len(seen[0]&seen[1]))
    outcomes = {'original':original(w), 'latest':latest(w), 'race':race(w, False)}
    for shift in (0,-5,5):
        for strict in (False,True):
            edges = {}
            for i,b in first.items():
                r = w[i]
                candidates = {v.key for v in data[r.cue.tag] if not v.own
                              and abs(v.start-(b.start-r.offset+shift)) <= 1
                              and (not strict or b.similar(v))}
                assert edges.setdefault(b.key, candidates) == candidates
            valid = {key for key in edges if edges[key]}
            result = bounds(edges, seen[0])
            assert independent(edges, seen[0]) == result
            print('shift', shift, 'strict' if strict else 'loose', 'matched B', len(valid),
                  'by group', *(len(s & valid) for s in seen), 'one-to-one', result[0])
            if not shift:
                outcomes['strict-B' if strict else 'loose-B'] = {i for i,b in first.items() if b.key in valid}
    summarize(w, outcomes)


if __name__ == '__main__':
    main(sys.argv[1:])
