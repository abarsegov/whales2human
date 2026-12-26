"""PC-01. Check the pinned #3074 edges against the unmodified S19A table."""
from collections import Counter
import csv
from decimal import Decimal as D
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
import sys

from listener_credits import PAIRS

DIGEST = '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b'


def listing(path):
    assert sha256(path.read_bytes().replace(b'\r\n',b'\n')).hexdigest()==DIGEST
    with path.open(encoding='utf-8-sig', newline='') as f:
        return {(int(r['line'])-2,int(r['other_line'])-2):r
                for r in csv.DictReader(f) if r['table']=='S19A'}


def edges(links):
    return {k:v['part']=='1' for (a,b),v in links.items() for k in [(a,b),(b,a)]}


def rule(links, mode, i, j, original):
    if mode=='legacy':
        return original
    if mode=='union':
        return original or (i,j) in links
    if mode=='whole':
        return (i,j) in links and not links[i,j]
    assert mode=='native'
    return (i,j) in links


def train(row):
    n = int(float(row['nClicks']))
    gaps = [D(row['ICI'+str(i)] or 0) for i in range(1,min(n,41))]
    return list(accumulate([D(row['TsTo'])]+[x for x in gaps if x>0]))


def longest(a,b,lag):
    # Allow rounding of the reported median to 1 ms. Enumerate the left
    # edge of the 5 ms band. For a fixed band take earliest ordered pairs.
    width = D('.005')
    close = {y-x for x in a for y in b if abs(y-x-lag) <= D('.0055')}
    most = 0
    for low in close:
        high = low+width
        if high < lag-D('.0005') or low > lag+D('.0005'):
            continue
        i = j = n = 0
        while i<len(a) and j<len(b):
            gap = b[j]-a[i]
            if gap<low:
                j += 1
            elif gap>high:
                i += 1
            else:
                n += 1
                i += 1
                j += 1
        most = max(most,n)
    return most


def run(table,pairs):
    assert sha256(table.read_bytes()).hexdigest()=='17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
    with table.open(encoding='utf-8-sig', newline='') as f:
        data = list(csv.DictReader(f))
    links = listing(pairs)
    assert len(links)==461
    stats = Counter()
    for (i,j),r in links.items():
        a,b = data[i],data[j]
        assert (a['Tag'],b['Tag']) == (r['tag'],r['other_tag'])
        assert (int(float(a['nClicks'])),int(float(b['nClicks']))) == (int(r['clicks']),int(r['other_clicks']))
        x,y = train(a),train(b)
        lag = D(r['other_tag_later_s'])
        stats['onset within 0.5ms of shift'] += int(abs(y[0]-x[0]-lag)<=D('.0005'))
        stats['onset outside 5.5ms'] += int(abs(y[0]-x[0]-lag)>D('.0055'))
        k = longest(x,y,lag)
        label = ('part' if r['part']=='1' else 'whole')
        stats[label] += 1
        stats[label+' below listed count'] += int(k<int(r['together']))
        stats[label+' below 3 or 60 pct'] += int(k<3 or k*5<3*min(len(x),len(y)))
    print('S19A links',len(links),'tag and count checks passed',dict(stats))

    def same(a,b):
        n = int(float(a['nClicks']))
        return n==int(float(b['nClicks'])) and n>=2 and all(
            min(float(a[f'ICI{k}']),float(b[f'ICI{k}']))>0 and
            abs(float(a[f'ICI{k}'])-float(b[f'ICI{k}']))<=.002 for k in range(1,n))

    for a,b,offset in PAIRS:
        x,y = 'sw'+a[5:],'sw'+b[5:]
        first,second = [[i for i,v in enumerate(data) if v['Tag']==tag and v['Focal']=='1.0'] for tag in (x,y)]
        comp = {(i,j) for i in first for j in second
                if abs(float(data[j]['TsTo'])-(float(data[i]['TsTo'])+offset))<=2 and same(data[i],data[j])}
        new = {(i,j) for i,j in links if i in first and j in second}
        print(x,y,'dual edges old-only / both / native-only',len(comp-new),len(comp&new),len(new-comp),
              'native parts',sum(links[k]['part']=='1' for k in new))


if __name__ == '__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]))
