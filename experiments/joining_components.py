"""WJ-01. Group the same T-737 tagged-whale risk sets by known connections."""
import os
for name in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[name] = '1'

from collections import Counter, defaultdict
from hashlib import sha1
from pathlib import Path
import sys

import numpy as np
from scipy.stats import t

sys.path.insert(0,str(Path(__file__).resolve().parent))
import check_components as independent

PIN = '9db961d6c53b01a310481cb65a2247bd7175562d'
BLOBS = {
    'wearer_join.py': '1c6f10c8dadcbbe28dacc21f43ad1d014ede2110',
    'wearer_join_interval.py': 'dbece5e9b9487e4e49a670a9099611d0db7ba3c5',
    'wearer-join.sha256': 'c5ff1c96b278a75efd370ea2d82020367efe4a53',
}


def source(root):
    for name, pin in BLOBS.items():
        data = (root/name).read_bytes().replace(b'\r\n',b'\n')
        assert sha1(b'blob '+str(len(data)).encode()+b'\x00'+data).hexdigest()==pin, name
    sys.path.insert(0,str(root.resolve()))
    import wearer_join_interval as m
    assert Path(m.__file__).resolve().parent == root.resolve()
    return m


def connected(dates, whales):
    parent = list(range(len(dates)))

    def root(i):
        while parent[i]!=i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for labels in (dates,whales):
        seen = {}
        for i,x in enumerate(labels):
            j = seen.setdefault(x,i)
            parent[root(i)] = root(j)
    groups = defaultdict(list)
    for i in range(len(dates)):
        groups[root(i)].append(i)
    expected = sorted(tuple(sorted(c)) for c in independent.components(dates,whales))
    actual = sorted(tuple(c) for c in groups.values())
    assert actual == expected
    return actual


def ratio(b, error, critical):
    return np.exp(b + critical*error*np.array([-1.,1.]))


def fmt(pair):
    return '%.5f %.5f' % tuple(pair)


def analyse(m, D, whales, name, gate=False):
    dates = [r[0] for r in D]
    cue = np.array([int(r[2][0]) for r in D])
    groups = connected(dates,whales)
    group_id = [None]*len(D)
    for g,indices in enumerate(groups):
        for i in indices:
            group_id[i] = g
    model = m.Cox(D,dates)
    b = model.fit(model.by_group(model.obs))
    diffs = [abs(independent.fit(D)-b[0])]
    print('panel',name,'starts',len(D),'exposed',sum(cue),'b %.6f HR %.5f' % (b[0],np.exp(b[0])))
    if gate:
        assert len(D)==959 and sum(cue)==262 and abs(b[0]-.931412)<.000005
    results = {}
    for title, codes in [('date',dates),('wearer',whales),('connected',group_id)]:
        M = m.Cox(D,codes)
        if M.G<2:
            print(title,'one group, no interval')
            continue
        left = M.left_out_plain(M.by_group(M.obs),b)
        se = m.jack_se(left)
        bounds = ratio(b[0],se,t.ppf(.975,M.G-1))
        results[title] = se
        print(title, M.G, 'SE %.6f' % se, 't interval',fmt(bounds),
              'deletion HR extremes',fmt(np.exp([min(left),max(left)])))
        if gate and title=='date':
            normal = ratio(b[0],se,1.96)
            print('normal date interval',fmt(normal))
            assert np.allclose(normal,[2.2446,2.8699],atol=.001,rtol=0)
        if gate and title=='wearer':
            assert np.allclose(bounds,[2.0560,3.1332],atol=.001,rtol=0)
        if title=='connected':
            for g,indices in enumerate(groups):
                idx = list(indices)
                other = [r for i,r in enumerate(D) if group_id[i]!=g]
                diffs.append(abs(independent.fit(other)-left[g]))
                print('component',g,'starts',len(idx),'exposed',cue[idx].sum(),
                      'dates',','.join(sorted({dates[i] for i in idx})),
                      'IDs',len({whales[i] for i in idx}),
                      'incl unknown',any(whales[i]=='9999' for i in idx),
                      'omit b %.6f' % left[g])
    share = max(map(len,groups))/len(D)
    print('largest %.4f descriptive flag' % share,len(groups)<4 or share>.5)
    if 'connected' in results:
        widths = [t.ppf(.975,len(set(x))-1)*results[key]
                  for key,x in [('wearer',whales),('connected',group_id)]]
        print('connected over wearer log width %.5f wider' % (widths[1]/widths[0]),
              bool(widths[1]>widths[0]))
    assert max(diffs)<1e-5
    print('second fit max abs error %.3g' % max(diffs))


def main(root,folder):
    if not __debug__:
        raise ValueError('assertions required')
    m = source(root)
    _, D, tags, whales = m.build(folder)
    assert len(set(zip(tags,whales)))==len(set(tags))
    counts = Counter(whales)
    top = sorted(counts,key=lambda x:(-counts[x],int(x)))[:2]
    assert [counts[x] for x in top]==[378,237]
    analyse(m,D,whales,'original',True)
    for label,keep in [
            ('no 2 March',[r[0]!='2015-03-02' for r in D]),
            ('no unknown',[x!='9999' for x in whales]),
            ('no two most frequent',[x not in top for x in whales])]:
        analyse(m,[r for r,k in zip(D,keep) if k],[x for x,k in zip(whales,keep) if k],label)


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
