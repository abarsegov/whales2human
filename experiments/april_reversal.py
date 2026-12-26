"""Z119-06. Reverse the six hypothetical edits, keeping original credits fixed."""
from collections import Counter
from contextlib import redirect_stdout
import csv
from decimal import Decimal
from io import StringIO
from itertools import combinations, product, takewhile
from math import floor
from pathlib import Path
import runpy
import sys


assert sys.argv[1]=='all'
with redirect_stdout(StringIO()) as previous:
    q = runpy.run_path(str(Path(__file__).with_name('april_anchors.py')))
assert previous.getvalue().strip()==Path(__file__).with_name('april-anchors.txt').read_text().strip()
amb,rows,active = (q[k] for k in ('amb','rows','active'))
with open(q['table'],encoding='utf-8-sig',newline='') as f:
    marks = dict(enumerate(csv.DictReader(f),2))


def mark(r):
    x = marks[r['id']]
    time = Decimal(x['TsTo'])
    assert float(time)==r['start']
    count = int(Decimal(x['nClicks']))
    return time,tuple(Decimal(x[f'ICI{k}']) for k in range(1,count))


ar,br = zip(*[(mark(a),mark(b)) for a,b,_ in rows])
u = [a[0] for a in ar]
delta = [b[0]-a[0] for a,b in zip(ar,br)]
t,d = q['t'],q['d']
print('Z119-06 decimal gap sequences equal, numerator and denominator')
for label,indices in [('disputed',amb),('other',[i for i in range(len(rows)) if i not in amb])]:
    print(label,sum(ar[i][1]==br[i][1] for i in indices),len(indices))

print('10-second boundary and nearest rankings')
for indices in (active,amb):
    ties = border = changed = 0
    for i in indices:
        def ranked(v):
            return sorted((abs(v[i]-v[j]),v[j],j) for j in indices if i!=j and abs(v[i]-v[j])<=10)
        a,b = ranked(u),ranked(t)
        ties += len(a)-len({r[0] for r in a})
        border += sum(row[0]==10 for row in a)
        changed += [r[2] for r in a]!=[r[2] for r in b]
    print('calls, exact distance ties, boundary pairs, changed rankings',len(indices),ties,border//2,changed)


def half(i,j):
    return (delta[i]-delta[j])*500  # ms


def describe(name,pairs):
    vals = [abs(half(i,j)) for i,j in pairs]
    diffs = sum((half(a,b)>Decimal('-.5'))!=((d[a]-d[b])/2>-.0005)
                for i,j in pairs for a,b in ((i,j),(j,i)))
    print(name,'pairs, both directions pass, zero, maximum absolute half delay ms, float disagreements',
          len(pairs),sum(v<Decimal('.5') for v in vals),sum(v==0 for v in vals),float(max(vals)),diffs)


possible = [(i,j) for i,j in combinations(amb,2) if abs(u[i]-u[j])<=10]
describe('disputed',possible)
describe('fixed',q['fixed'])

def independent_words():
    results = set()
    for component in q['components']:
        if component[0] not in amb:
            continue
        for group in combinations(component,6):
            if any(t[j]-t[i]>10 for i,j in zip(group,group[1:])):
                continue
            for letters in product('AB',repeat=6):
                state = dict(zip(group,letters))
                pairs = set()
                for i in group:
                    js = [j for j in group if state[i]!=state[j] and abs(t[j]-t[i])<=10]
                    if js:
                        j = min(js,key=lambda v:(abs(t[v]-t[i]),v))
                        pairs.add((i,j) if state[i]=='A' else (j,i))
                all_edges = pairs|set(q['fixed'])
                if len(all_edges)>=10 and 10*sum(q['bad'](i,j) for i,j in all_edges)<=len(all_edges):
                    results.add(''.join(state.get(i,'X') for i in amb))
    return results


words = set(takewhile(lambda w:w.count('X')==31,q['candidates']()))
assert len(words)==312 and words==independent_words()
changed_ids = {rows[i][0]['id'] for i in amb}
stats = Counter()
outcomes = {}
for word in sorted(words):
    pairs = q['directed'](t,q['states'](word))
    p = q['replay'](word,pairs)
    assert p['order_ok'] and len(pairs)==10
    outcomes[word] = 'failed' not in p
    strict = sum(half(*e)>0 for e in pairs)>=9
    faults = Counter()
    for h in p['fixes']:
        zz = []
        for name,(z,fs) in zip(('a','b'),q['depths']):
            k = floor(h[name]['start']*fs)
            if 0<=k<len(z):
                zz.append(float(z[k]))
        if len(zz)<2:
            continue
        diff = abs(zz[0]-zz[1])
        if h['dist']<diff-5-.02*h['dist']:
            faults['changed' if h['a']['id'] in changed_ids else 'fixed'] += 1
        if h['dist']<diff-.02*h['dist']:
            faults['no allowance'] += 1
    assert faults['fixed']+faults['changed']==p['depth_checked']-p['depth_passed']
    tight = p['depth_checked']>0 and 20*faults['no allowance']<=p['depth_checked']
    for key,value in [('disjoint',q['matching'](pairs)),('strict order only',strict),
                      ('strict order and original pressure',strict and p['depth_ok']),
                      ('original order and no 5m allowance',tight),('both strict',strict and tight),
                      ('fixed failures',faults['fixed']),('changed failures',faults['changed']),
                      ('pressure denominator',p['depth_checked']),('file clocks',len(p['file_clock']))]:
        stats[key,int(value)] += 1
flip = str.maketrans('AB','BA')
both = Counter(int(outcomes[w])+int(outcomes[w.translate(flip)]) for w in words if w<w.translate(flip))
assert sum(both.values())==156
print('minimum edits, original pass / total',sum(outcomes.values()),len(words))
print('reversal pairs passing neither / one / both',both[0],both[1],both[2])
for key in sorted({k for k,v in stats}):
    print(key,'value=count',*[f'{v}={n}' for (k,v),n in sorted(stats.items()) if key==k])

# Post hoc location of a decimal/float mismatch among the fixed pairs.
for name,edges in [('observed',q['fixed']),('hypothetical reverse',[(j,i) for i,j in q['fixed']])]:
    mismatches = [(i,j) for i,j in edges if (half(i,j)>Decimal('-.5'))!=((d[i]-d[j])/2>-.0005)]
    print(name,'fixed decimal passes',sum(half(i,j)>Decimal('-.5') for i,j in edges),
          'floating passes',sum((d[i]-d[j])/2>-.0005 for i,j in edges),'mismatch half delays ms',
          [(float(half(i,j)),float((d[i]-d[j])*500)) for i,j in mismatches])
