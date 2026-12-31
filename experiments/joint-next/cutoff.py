"""FL97. Separate changed scoring rosters from changed forecasts at tag detachment."""
from collections import Counter,defaultdict
from copy import copy
from csv import DictReader
from decimal import Decimal as D
from math import fsum
from pathlib import Path
from statistics import mean
import sys
import tempfile

sys.path.insert(0,str(Path(__file__).resolve().parent))
from joining import acquire
from forecast import bounds
from wearers import label, register
from repairs import tables, rebuild, run_world


def independent(ledger,keep,bydate,left,right):
    # Individual squared errors first. Aggregate separately at each level.
    loss = defaultdict(list)
    for k in sorted(keep):
        d,p,o = ledger[k]
        y, = o['ref']
        loss[d].append((p[left]-y)**2-(p[right]-y)**2)
    days = defaultdict(list)
    for day,items in loss.items():
        days[bydate[day]].append(fsum(items)/len(items))
    return {g:fsum(v)/len(v) for g,v in days.items()}


def assess(name,ledger,keep,bydate,left='A',right='B'):
    scores = independent(ledger,keep,bydate,left,right)
    assert len(scores)>=2
    rows = [ledger[k] for k in sorted(keep)]
    for g,delta in scores.items():
        members = [r for r in rows if r[0] in g]
        assert abs(bounds(members,'ref',left,right)[0]-delta)<1.e-12
    overall = mean(scores.values())
    positive = sum(x>0 for x in scores.values())
    deletions = [mean(x for b,x in scores.items() if b!=g) for g in scores]
    pooled = bounds(rows,'ref',left,right,True)[0]
    passed = overall>=.005 and min(deletions)>0 and 4*positive>=3*len(scores)
    print(name,left+'-'+right,len(rows),'mean %+.8f'%overall,'pooled %+.8f'%pooled,
          'positive',positive,'of',len(scores),
          'deletion %+.8f to %+.8f'%(min(deletions),max(deletions)),
          'pass' if left=='A' else 'comparison only',passed if left=='A' else '')
    if name in ('final','exclude106'):
        print(' ',*(label(g)+' %+.8f'%scores[g] for g in sorted(scores,key=label)))
    return overall,scores,passed


def main(source,retag):
    up = acquire(Path(source))
    bydate = register(up)
    assert bydate['106']=={'106'}
    path = Path(retag).resolve()
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        root = Path(tmp)
        raw = tables(path,root)['both']
        rows = DictReader(raw.decode('utf-8-sig').splitlines())
        late = Counter(int(D(r['Focal'])) for r in rows
                       if r['Tag'].strip()=='sw106a' and D(r['TsTo'])>30625)
        assert late=={1:25,0:34}
        print('tail wearer 25 other 34')
        s,study = rebuild(up,root,raw,'both')
        before,_ = run_world(s,study,bydate)
        s,study = rebuild(up,root,raw,'attached')
        after,_ = run_world(s,study,bydate)
        reduced = s.Study([copy(m) for m in study.codas if m.date!='106'])
        assert '106' not in reduced.dates
        off,_ = run_world(s,reduced,bydate)
    pre,post = set(before),set(after)
    old,new,common = pre-post,post-pre,pre&post
    print('lost',len(old),'added',len(new),'shared',len(common))
    print('lost 106',sum(k[0]=='106' for k in old),'openers past cutoff',
          sum(k[0]=='106' and k[4]>30625 for k in old))
    assert set(off)=={k for k in post if k[0]!='106'}
    keep = {k for k in common if k[0]=='106'}
    equal = sum(before[k]==after[k] for k in keep)
    print('retained 106',len(keep),'identical outcomes and four forecasts',equal)
    assert len(before)==465 and len(after)==456
    args = [('before',before,pre),('common-before',before,common),
            ('common-after',after,common),('final',after,post),('exclude106',off,set(off))]
    parts = [assess(name,ledger,keys,bydate) for name,ledger,keys in args]
    assert round(parts[0][0],8)==.01560758 and round(parts[3][0],8)==.02171507
    effects = [parts[i+1][0]-parts[i][0] for i in range(3)]
    assert abs(fsum(effects)-(parts[3][0]-parts[0][0]))<1e-12
    print('loss change by removal, common prediction change, addition',
          *('%+.10f'%v for v in effects))
    print('decision changes at removal',parts[0][2]!=parts[1][2])
    group = bydate['106']
    if old and all(k[0]=='106' for k in old) and not new and equal==len(keep):
        dropped = independent(before,old,bydate,'A','B')[group]
        retained = independent(before,keep,bydate,'A','B')[group]
        print('106 removed mean %+.8f retained mean %+.8f'%(dropped,retained))
        expected = (len(old)*dropped+len(keep)*retained)/(len(old)+len(keep))
        assert abs(expected-parts[0][1][group])<1e-12
        assert abs((retained-expected)/len(parts[0][1])-effects[0])<1e-12
        assert abs(parts[2][1][group]-retained)<1e-12
        print('106 mixture and removal identities verified')
    else:
        print('simple removal identity inapplicable')
    for name,ledger,keys in args:
        assess(name,ledger,keys,bydate,'order','B')


if __name__=='__main__':
    main(*sys.argv[1:])
