"""SW-01. Audit the original locator file. No records are published."""
from collections import defaultdict
import csv
from fractions import Fraction
from pathlib import Path
import sys

CLOCKS = ['nominal','minus1','plus1','early','all','minus60','plus60','earlier']


def read(path):
    groups = defaultdict(dict)
    labels, positive = {}, defaultdict(set)
    with Path(path).open(encoding='utf8',newline='') as f:
        for row in csv.DictReader(f):
            c = 'earlier' if int(row['earlier']) else row['clock']
            k = (c,row['sender'])
            t,u = int(row['cue_s']),int(row['tick_s'])
            assert t%2==u%2==0 and (t-4410)//60==(u-4410)//60
            n = int(row['controls'])
            value = int(row['target_rank']),row['status']
            assert value[1] in ('miss','near','repeat','other')
            assert (value[0]==0)==(value[1]=='miss')
            assert labels.setdefault((k,u),value)==value
            if value[0]:
                positive[k,value[0]].add(u)
            if row['arm']=='cue':
                assert u==t and t not in groups[k]
                groups[k][t] = (n,[])
            else:
                assert row['arm']=='control' and abs(t-u)>=10 and n==groups[k][t][0]
                assert c!='earlier' or u<t
                groups[k][t][1].append(u)
    assert set(groups)=={(c,s) for c in CLOCKS for s in 'ab'}
    for (k,rank),uses in positive.items():
        assert max(uses)-min(uses)<10
        assert len({labels[k,u][1] for u in uses})==1
    out = {}
    for k,episodes in groups.items():
        pairs = []
        for t,(n,controls) in sorted(episodes.items()):
            assert len(set(controls))==len(controls)==n
            for u in sorted(controls):
                pairs.append((t,u,labels[k,t],labels[k,u]))
        out[k] = pairs
    return out


def recount(data):
    print('nominal sender matched controls unique-controls hits target-ranks')
    both = []
    for side in 'ab':
        pairs = data['nominal',side]
        cases = defaultdict(list)
        for t,u,x,y in pairs:
            cases[t,x].append((u,y))
        ids = {x[0] for t,x in cases if x[0]}
        print(side,len(cases),len(pairs),len({u for t,u,x,y in pairs}),
              sum(bool(x[0]) for t,x in cases),len(ids))
        both.extend((side,x,[z for _,z in controls]) for (t,x),controls in cases.items())
    cue = {(s,x[0]) for s,x,ys in both if x[0]}
    other = {(s,y[0]) for s,x,ys in both for y in ys if y[0]}
    print('n unique cue targets, combined, shared across arms',len(cue),len(cue|other),len(cue&other))
    assert (len(both),len(cue),len(cue|other))==(86,4,5)
    for mode in ('raw','screened'):
        def keep(x):
            return bool(x[0]) if mode=='raw' else x[1]=='other'
        a = Fraction(sum(keep(x) for s,x,ys in both),len(both))
        b = sum(Fraction(sum(keep(y) for y in ys),len(ys)) for s,x,ys in both)/len(both)
        print(mode,'percent cue control difference',*(f'{100*float(v):.5f}' for v in (a,b,a-b)))
        assert round(float(a-b)*100,2)==(5.89 if mode=='raw' else 2.98)
    print('first-mark uses span less than 10 s in every setting')


if __name__=='__main__':
    recount(read(sys.argv[1]))
