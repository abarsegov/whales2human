"""FL84. Minimum separation needed for a given number of single-use disagreements."""
from collections import defaultdict
from csv import DictReader
from fractions import Fraction as F
from functools import cache
from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from match import load, lines


def prior_only(args):
    """Make the edge lists before consulting future changes or pair credits."""
    s19, _, ages, marks = args
    raw = dict(enumerate(DictReader(lines(s19,
        '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')), 2))
    bad = {int(r['line']) for r in DictReader(lines(marks,
        'cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494'))}
    predictors = {}
    for line in lines(ages, 'ddfc75cdac2b978e1b145fdbfc18c853cdf5c747e6acf1709b8ef1407bce7caa'):
        if not line.startswith('case sw'):
            continue
        _, tag, number, role, clear, still, movement = line.split()[:7]
        if role != '0':
            continue
        i = int(number)
        n, duration = int(raw[i]['nClicks']), F(raw[i]['Duration'])
        mag = abs(F(movement))
        predictors[i] = ((tag,n), mag, mag*(n-1)/duration, clear == still == '1' and i not in bad)
    graphs = {'full':set(), 'restricted':set()}
    for i,j in combinations(sorted(predictors),2):
        group,p,q,keep = predictors[i]
        other,r,u,also = predictors[j]
        if group == other:
            assert p != r and q != u
            if (p>r) != (q>u):
                graphs['full'].add((i,j))
                if keep and also:
                    graphs['restricted'].add((i,j))
    return graphs


def best(ids, allowed):
    """Maximal size and extreme numbers of fixes among maximum matchings."""
    @cache
    def solve(mask):
        if not mask:
            return 0,0,0
        bit = mask & -mask
        pos = bit.bit_length()-1
        left = mask ^ bit
        options = [solve(left)]
        for j in range(pos+1,len(ids)):
            pair = ids[pos],ids[j]
            if (left>>j)&1 and pair in allowed:
                size,lo,hi = solve(left ^ (1<<j))
                v = allowed[pair]
                options.append((size+1, lo+v, hi+v))
        count = max(m for m,_,_ in options)
        return count, min(x for m,x,_ in options if m == count), max(y for m,_,y in options if m == count)
    return solve((1<<len(ids))-1)


def subset_check(eligible):
    seen = []
    edges = list(eligible)
    for mask in range(1<<len(edges)):
        chosen,good = set(),0
        for k,e in enumerate(edges):
            if mask>>k & 1:
                if chosen.intersection(e):
                    break
                chosen.update(e)
                good += eligible[e]
        else:
            seen.append((len(chosen)//2,good))
    size = max(n for n,x in seen)
    options = [x for n,x in seen if n==size]
    return size,min(options),max(options)


def adjacent(stamps, limit):
    ordered = sorted(stamps)
    i = match = 0
    while i+1 < len(ordered):
        if ordered[i+1]-ordered[i] <= limit:
            match += 1
            i += 2
        else:
            i += 1
    return match


def summary(key, strata, credits, edges, clock):
    assert edges == {e for e,(u,v) in credits.items() if u != v}
    assert len(edges) == (14 if key == 'full' else 6)
    cost = {(i,j):abs(clock[i]-clock[j]) for i,j in credits}
    dated = defaultdict(list)
    for group,ids in strata.items():
        dated[group[0]].extend(combinations(ids,2))
    for date, pairs in sorted(dated.items()):
        changed = [cost[e] for e in pairs if e in edges]
        first = f'{float(min(changed)):.6f}' if changed else 'none'
        print(date, 'any %.6f' % min(cost[e] for e in pairs),
              'discordant', len(changed), 'first', first)
    target = sum(len(ids)//2 for ids in strata.values())
    first_full = None
    for cutoff in sorted(set(cost.values())):
        within = {e:0 for e,c in cost.items() if c <= cutoff}
        capacity = sum(best(ids,within)[0] for ids in strata.values())
        assert capacity == sum(adjacent((clock[i] for i in ids),cutoff) for ids in strata.values())
        if capacity == target and first_full is None:
            first_full = cutoff
    print('first all-pair maximum',target,'at %.6f s' % first_full)
    last = 0
    for cutoff in sorted({cost[e] for e in edges}):
        active = {e:credits[e][1] for e in edges if cost[e] <= cutoff}
        result = tuple(map(sum,zip(*(best(ids,active) for ids in strata.values()))))
        assert result == subset_check(active)
        size,lo,hi = result
        if size != last:
            for k in range(last+1,size+1):
                print('first for',k,'at %.6f s' % cutoff,'maximum',size,'fixes',lo,hi)
            last = size
    print('all distances',size,'of',len(edges),'fixes',lo,hi,'at least half',size*2>=len(edges))


if __name__ == '__main__':
    args = sys.argv[1:]
    conflicts = prior_only(args)
    times, panels = load(args)
    for label, (groups,scores) in panels.items():
        for index,kind in enumerate(('start','end')):
            print(label,kind,'seconds')
            summary(label,groups,scores,conflicts[label],{i:ts[index] for i,ts in times.items()})
    print('predictor graphs, every separation, unrestricted greedy and disagreement subsets verified')
