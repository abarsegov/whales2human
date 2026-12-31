"""FL155. Necessary constraints from fixed tag minutes, labels and histories."""
from collections import Counter,defaultdict
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from replay import replay


def schema(p,tables,d):
    roles = defaultdict(dict)
    entries = defaultdict(list)
    directional = set()
    for i,(t,di,x,y) in enumerate(zip(d['t'],d['direction'],d['X'],d['y'])):
        a,b = di.split('>')
        donor = tables[a]
        j = int(np.searchsorted(donor['t'],t-120000,side='right'))-1
        s = int(t-60000-round(60000*x[15]))
        assert j>=0 and s==donor['t'][j] and p.locate(donor,s)==j
        assert donor['flag'][j]==d['C'][i]
        entries[a,j].append(i)
        def force(name,tag,time,value):
            k = p.locate(tables[tag],time)
            assert k>=0 and value in (0,1)
            assert tables[tag]['flag'][k]==value
            assert roles[name].setdefault((tag,k),value)==value
            return k
        back = force('predecessor',a,s-60000,0)
        directional.add((di,a,back))
        force('older',a,s-120000,x[14])
        force('target',b,t,y)
        force('recent',b,t-60000,x[4])
        if x[6]==1:
            force('inactive',b,t-120000,0)
            assert x[4]==0
    known = {}
    for rule in roles.values():
        for k,v in rule.items():
            assert known.setdefault(k,int(v))==v
    return entries,roles,known,directional


def audit(d,layout,row):
    entries,roles,known,directional = layout
    stats = Counter()
    stats['changed'] = int(np.count_nonzero(row!=d['C']))
    for key,ix in entries.items():
        ones = sum(int(row[i]) for i in ix)
        zeros = len(ix)-ones
        if ones and zeros:
            stats['conflicting keys'] += 1
            stats['entries on conflicting keys'] += len(ix)
            assert len({d['direction'][i] for i in ix})>1
        for name,rule in roles.items():
            if key in rule:
                stats[name] += zeros if rule[key] else ones
        stats['predecessor same direction'] += sum(int(row[i]) for i in ix
            if (d['direction'][i],*key) in directional)
        mismatch = 0
        if key in known:
            mismatch = zeros if known[key] else ones
            stats['forced mismatch'] += mismatch
        least = mismatch if key in known else min(ones,zeros)
        actual = min(sum(int(row[i]!=z) for i in ix) for z in (0,1)
                     if key not in known or z==known[key])
        assert least==actual
        stats['minimum edits'] += least
    assert stats['minimum edits']<=stats['changed']
    return stats


def main(root):
    p,tables,d,draws,_ = replay(root)
    layout = schema(p,tables,d)
    entries,roles,known,directional = layout
    assert sum(audit(d,layout,d['C']).values())==0
    repeated = [v for v in entries.values() if len(v)>1]
    print('physical keys, repeated, their entries',len(entries),len(repeated),sum(map(len,repeated)))
    for name,v in [*roles.items(),('union',known)]:
        here = entries.keys()&v.keys()
        print('fixed',name,len(here),sum(len(entries[k]) for k in here))
    free = entries.keys()-known.keys()
    print('unforced keys, entries',len(free),sum(len(entries[k]) for k in free))
    results = [audit(d,layout,row) for row in draws]
    print('metric min mean max, number of zero rows across draws')
    for name in ['changed','conflicting keys','entries on conflicting keys',
                 'predecessor same direction',*roles.keys(),'forced mismatch','minimum edits']:
        vals = [r[name] for r in results]
        print(name,min(vals),'%.5f'%np.mean(vals),max(vals),vals.count(0))
    print('actual tags consistent, all edit minima agree with direct enumeration')


if __name__=='__main__':
    main(Path(sys.argv[1]))
