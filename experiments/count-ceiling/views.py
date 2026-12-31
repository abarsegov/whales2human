"""FL162. Bound the best possible recorder selection for the original dates."""
from collections import Counter,defaultdict
import csv
from decimal import Decimal,ROUND_HALF_EVEN
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from envelope import baseline,independent,summarize,NAMES,S


SETS = [tuple('sw'+s for s in names.split()) for names in [
    '114a 114b','119a 119b','078a 078b 078c','085a','090a 090b',
    '091a 091b','097a','100a 100b','115b','133a 133b','134a']]


def number(token):
    try:
        x = Decimal(token)
        return int(x) if x.is_finite() and x==x.to_integral_value() else 0
    except ArithmeticError:
        return 0


def raw(path,tags):
    all_rows = defaultdict(list)
    with path.open(encoding='utf-8-sig',newline='') as f:
        for line,d in enumerate(csv.DictReader(f),2):
            rec = d['REC']
            if rec[:6] in tags:
                start = (Decimal(d['TsTo'])*S).to_integral_value(rounding=ROUND_HALF_EVEN)
                all_rows[rec].append((int(start),line,number(d['Whale']),number(d['nClicks'])))
    cells = defaultdict(lambda:defaultdict(set))
    old_b = {}
    keys = {}
    for rec,ls in all_rows.items():
        ls.sort()
        b = [s for s,i,r,c in ls if r==1]
        prev = {}
        for t,i,r,c in ls:
            if r<=1:
                continue
            # Entries with exactly equal onset cannot supply one another's history.
            if r in prev:
                when,count = prev[r]
                if when>=t:
                    prior = [z for z in ls if z[0]<t and z[2]==r]
                    if not prior:
                        prev[r] = (t,c)
                        continue
                    when,_,_,count = prior[-1]
                keys[i] = (rec,c,c-count)
                cells[rec,c,abs(c-count)][count].add(i)
                old_b[i] = (sum(t-30*S<=s<t for s in b),sum(s<t for s in b))
            prev[r] = (t,c)
    result = set()
    for (rec,c,k),by_count in cells.items():
        if k and c-k in by_count and c+k in by_count:
            result.update(by_count[c-k]|by_count[c+k])
    return keys,result,old_b


def main(code,path):
    p,orig,obs,audit = baseline(code,path)
    chosen = set(p.GROUP_OF)
    for options in SETS:
        base, = chosen.intersection(options)
        for name in options:
            p.GROUP_OF[name] = p.GROUP_OF[base]
    assert len(p.GROUP_OF)==19 and len(set(p.GROUP_OF.values()))==10
    secs = p.read(path)
    assert set(r[:6] for r in secs)==set(p.GROUP_OF)
    keys,raw_moved,old_b = raw(path,set(p.GROUP_OF))
    layouts = list(product(*SETS))
    assert len(layouts)==192 and sum(set(x)==chosen for x in layouts)==1
    print('layouts',len(layouts),'views per date',*map(len,SETS))
    for level in [0,3,5,7]:
        entries,_ = independent(p,secs,level)
        bytag = {}
        for name in p.GROUP_OF:
            group = [e for e in entries if e.rec[:6]==name]
            nums,mixed = summarize(group)
            bytag[name] = (len(group),len({r for r in group if r.target}),
                           len(mixed),p.GROUP_OF[name])
        if level==7:
            moved = summarize(entries)[1]
            assert {r.line for r in moved}==raw_moved
            assert keys=={r.line:(r.rec,r.count,r.change) for r in entries}
        scores = []
        for layout in layouts:
            points = [bytag[n] for n in layout]
            nr,non,m = [sum(c) for c in list(zip(*points))[:3]]
            dates = len({d for k,y,v,d in points if k})
            mixed_dates = len({d for k,y,v,d in points if v})
            full = (level==7 or (nr>=80 and non>=20 and dates>=5))
            scores.append((nr,dates,non,m,mixed_dates,int(full and m>=15 and mixed_dates>=3)))
        print(NAMES[level],'rows groups nonzero movable mixed-groups min:max',
              *('-' if i==2 and level==7 else '%d:%d'%(min(col),max(col))
                for i,col in enumerate(list(zip(*scores))[:5])),
              'support',sum(s[-1] for s in scores))
        if level==7:
            upper = [max(bytag[t][2] for t in options) for options in SETS]
            assert sum(upper)==max(row[3] for row in scores)
            print('unlimited mixed maximum per date',*upper)
            print('all views including copies, computation check only',len(raw_moved))
    earlier = [r for r in entries if r.rec[:6] in chosen]
    group = summarize(earlier)[1]
    assert len(group)==4
    for which,tag in enumerate(['30s','unlimited']):
        hist = Counter(min(2,old_b[r.line][which]) for r in group)
        print(tag,'earlier B counts 0 1 2+',*(hist[i] for i in range(3)))
    recent,_ = independent(p,orig,6)
    assert summarize(recent)[1]==group
    for n in [0,1,2]:
        eligible = [r for r in recent if old_b[r.line][0]>=n]
        nums,survivors = summarize(eligible)
        print('B minimum',n,'A rows',len(eligible),'mixed cells, rows, groups',*nums[3:6])
        if n==2:
            assert not survivors
            assert all(any(z.cell==r.cell and old_b[z.line][0]<2 for z in group) for r in group)
    print('all unlimited A changes and their mixed sets agree with raw predecessor counts')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
