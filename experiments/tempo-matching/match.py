"""FL83. Match each call once and compare the full distribution with nearby pairs."""
from collections import Counter, defaultdict
from csv import DictReader
from fractions import Fraction as F
from functools import cache
from hashlib import sha1, sha256
from itertools import combinations, product
from math import comb, prod
from pathlib import Path
from statistics import mean
import sys


def lines(path, pin):
    raw = Path(path).read_bytes().replace(b'\r\n', b'\n')
    if len(pin) == 40:
        digest = sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
    else:
        digest = sha256(raw).hexdigest()
        if digest != pin and sha256(Path(path).read_bytes()).hexdigest() == pin:
            digest = pin
    if digest != pin:
        raise ValueError(f'input mismatch for {Path(path).name}')
    return raw.decode('utf-8-sig').splitlines()


def load(args):
    s19, ledger, ages, marks = args
    published = lines(ledger, '3d539453acb590a18b1c0e8b80ccfeded682556c')
    calls = dict(enumerate(DictReader(lines(s19,
        '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')), 2))
    bad = {int(r['line']) for r in DictReader(lines(marks,
        'cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494'))}
    dates, times, coords = {}, {}, {}
    pools = {k: defaultdict(list) for k in ('full', 'restricted')}
    for line in lines(ages, 'ddfc75cdac2b978e1b145fdbfc18c853cdf5c747e6acf1709b8ef1407bce7caa'):
        parts = line.split()
        if line.startswith('tag 20'):
            dates[parts[2]] = parts[1]
        if not line.startswith('case sw') or parts[3] != '0':
            continue
        _, tag, number, _, clear, still, before, after, *_ = parts
        i = int(number)
        c = calls[i]
        assert i not in times and c['Tag'] == tag and F(c['Focal']) == 0
        n, t, duration = int(c['nClicks']), F(c['TsTo']), F(c['Duration'])
        assert duration > 0 and n > 1
        times[i] = t, t+duration
        coords[i] = abs(F(before)), abs(F(after)), duration
        key = dates[tag], tag, n
        pools['full'][key].append(i)
        if clear == still == '1' and i not in bad:
            pools['restricted'][key].append(i)
    assert len(times) == 38
    for tag in set(k[1] for k in pools['full']):
        end = sorted(times[i][1] for k, ids in pools['full'].items() if k[1] == tag for i in ids)
        assert all(y-x >= 60 for x,y in zip(end, end[1:]))
    panels = {}
    for label, strata in pools.items():
        graph = {}
        for ids in strata.values():
            for i, j in combinations(sorted(ids), 2):
                pi, yi, di = coords[i]
                pj, yj, dj = coords[j]
                assert pi != pj and yi != yj and pi*dj != pj*di
                # The common factor n-1 cancels. Compare cross products.
                graph[i,j] = int((pi>pj) == (yi>yj)), int((pi*dj>pj*di) == (yi>yj))
        ref, active = {}, False
        for line in published:
            if line.startswith(label+' ') and 'pairs, lines prior combined' in line:
                active = True
            elif active and line.startswith('date '):
                break
            elif active:
                i, j, a, b = map(int, line.split())
                assert tuple(sorted((i,j))) not in ref
                ref[tuple(sorted((i,j)))] = a,b
        assert graph == ref
        panels[label] = ({k: tuple(sorted(v)) for k,v in strata.items() if len(v)>1}, graph)
    return times, panels

def edge(i,j):
    return (i,j) if i < j else (j,i)


def distribution(ids, values):
    # Pair the first remaining vertex, or let it be the unique unused one.
    @cache
    def dp(rest):
        if len(rest) < 2:
            return Counter({0:1})
        result = Counter()
        if len(rest) % 2:
            result.update(dp(rest[1:]))
        for j,y in enumerate(rest[1:], 1):
            a,b = values[rest[0],y]
            for total,m in dp(rest[1:j]+rest[j+1:]).items():
                result[total+b-a] += m
        return result
    return dp(ids)


def all_sets(ids):
    # Independent enumeration. Add the last two vertices to a complete matching.
    if not ids:
        yield ()
        return
    u, v = ids[-2:]
    for previous in all_sets(ids[:-2]):
        yield previous + ((u,v),)
        for j, (x,y) in enumerate(previous):
            smaller = previous[:j]+previous[j+1:]
            yield smaller+((x,u),(y,v))
            yield smaller+((x,v),(y,u))


def nearest(ids, times, values, dist):
    # A dummy vertex absorbs the unpaired call for odd stratum sizes.
    extend = ids + ((-1,) if len(ids)%2 else ())
    total = prod(range(len(extend)-1, 0, -2))
    assert sum(dist.values()) == total
    from math import lcm
    scales = [lcm(*(times[i][j].denominator for i in ids)) for j in range(2)]
    gaps = {e:tuple(int(abs(times[e[0]][j]-times[e[1]][j])*scales[j]) for j in range(2))
            for e in combinations(ids, 2)}
    change = {k:v-u for k,(u,v) in values.items()}
    best, choices, hist = [None,None], [[],[]], Counter()
    for raw in all_sets(extend):
        edges = tuple(e for e in raw if -1 not in e)
        hist[sum(change[e] for e in edges)] += 1
        for j in range(2):
            cost = sum(gaps[e][j] for e in edges)
            if best[j] is None or cost < best[j]:
                best[j], choices[j] = cost, []
            if cost == best[j]:
                choices[j].append(tuple(sorted(edges)))
    assert hist == dist
    for j in range(2):
        ordered = sorted(ids, key=lambda i:times[i][j])
        assert len(set(times[i][j] for i in ids)) == len(ids)
        # Once the unpaired item is fixed, strictly ordered points pair adjacently.
        direct = set()
        for omit in ids if len(ids)%2 else [None]:
            sub = [i for i in ordered if i != omit]
            match = tuple(sorted(edge(i,k) for i,k in zip(sub[::2], sub[1::2])))
            cost = sum(gaps[e][j] for e in match)
            assert cost >= best[j]
            if cost == best[j]:
                direct.add(match)
        assert direct == set(choices[j]) and len(choices[j]) == len(direct)
    return choices


def weights(strata, matched=False):
    sizes = {k:len(ids)//2 if matched else comb(len(ids),2) for k,ids in strata.items()}
    per_tag, per_day = Counter(), defaultdict(set)
    for (d,t,n),m in sizes.items():
        per_tag[d,t] += m
        per_day[d].add(t)
    return {k:F(m,per_tag[k[:2]]*len(per_day[k[0]])*len(per_day))
            for k,m in sizes.items()}


def score(pairs, values, weight):
    return tuple(sum(weight[k]*mean(F(values[e][j]) for e in group)
                     for k,group in pairs.items()) for j in (0,1))


def describe(rows, heading):
    def limits(idx):
        u = [row[idx] for row in rows]
        return '%.6f..%.6f' % (min(u),max(u))
    print(heading, 'n',len(rows),'prior',limits(0),'tempo',limits(1),'gain',limits(2),
          'fixes',limits(3),'losses',limits(4),'mean sep s',limits(5),'max sep s',limits(6))


def analyze(label, strata, values, times):
    weight = weights(strata)
    allpairs = {k:list(combinations(ids,2)) for k,ids in strata.items()}
    published = score(allpairs,values,weight)
    expected = {'full':(F(15811,23700), F(15479,23700)),
                'restricted':(F(91,148), F(239,444))}
    assert published == expected[label]
    pairs = sum(len(ids)//2 for ids in strata.values())
    dates = sorted({k[0] for k in strata})
    print(label, 'dates',len(dates),'tags',len({k[1] for k in strata}),
          'calls',sum(map(len,strata.values())),'prior pairs',len(values),
          'matched',pairs,'published',*published)
    hist, closest = Counter({F(0):1}), {}
    for k, ids in sorted(strata.items()):
        dist = distribution(ids,values)
        closest[k] = nearest(ids,times,values,dist)
        m = len(ids)//2
        assert F(sum(a*b for a,b in dist.items()),m*sum(dist.values())) == mean(
            F(values[e][1]-values[e][0]) for e in allpairs[k])
        accum = Counter()
        for x,n in hist.items():
            for v,freq in dist.items():
                accum[x+v*weight[k]/m] += n*freq
        hist = accum
    total = sum(hist.values())
    average = sum(x*y for x,y in hist.items())/total
    assert average == published[1]-published[0]
    above = sum(y for x,y in hist.items() if x>0)
    print('designs',total,'positive',above,'zero',hist[0],'negative',total-above-hist[0],
          'gain min mean max',min(hist),average,max(hist))
    for j in (0,1):
        result, alt, dropped = [], [], defaultdict(list)
        for batch in product(*(closest[k][j] for k in strata)):
            selected = dict(zip(strata, batch))
            used = [i for matching in batch for e in matching for i in e]
            assert len(used) == len(set(used)) == 2*pairs
            a,b = score(selected,values,weight)
            gaps = [abs(times[i][j]-times[k][j]) for row in batch for i,k in row]
            changed = Counter(values[e] for row in batch for e in row)
            result.append((a,b,b-a,changed[0,1],changed[1,0],mean(gaps),max(gaps)))
            if j == 0:
                p,q = score(selected,values,weights(strata,True))
                alt.append(q-p)
                for day in dates:
                    sub = {k:g for k,g in selected.items() if k[0] != day}
                    na,nb = score(sub,values,weights({k:strata[k] for k in sub}))
                    dropped[day].append(nb-na)
        describe(result, ('nearest starts','nearest ends')[j])
        if j == 0:
            print('equal selected pairs per tag gain',min(alt),max(alt))
            for d, gains in sorted(dropped.items()):
                print('omit',d,'%.6f to %.6f' % (min(gains),max(gains)))
    print('verified all credits, histogram, double factorial, expectation and nearest sets')


if __name__ == '__main__':
    clock, panels = load(sys.argv[1:])
    for name, (groups, credits) in panels.items():
        analyze(name, groups, credits, clock)
