"""WJ-05. Deployment ID checks and all assignments of the unlabelled wearer."""
from collections import Counter,defaultdict
import csv
import hashlib
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import joining_components as jc
from scipy.stats import t
import numpy as np

PINS = {
    'S19A/dswp-2014-2016-retagged-maor-2025.csv':
        '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
    'S01/DominicaCodas.csv':
        '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45',
}


def checked(data,pin):
    digest = hashlib.sha256(data).hexdigest()
    if digest!=pin:
        raise ValueError('input digest mismatch')
    return digest


def verify(folder):
    example = b'example'
    pin = hashlib.sha256(example).hexdigest()
    assert checked(example,pin)==pin
    try:
        checked(example+b'x',pin)
    except ValueError:
        print('changed synthetic bytes rejected')
    else:
        raise AssertionError
    for name,pin in PINS.items():
        print(checked((folder/name).read_bytes(),pin),name)


def check_ids(file,tags,whales):
    tally = defaultdict(Counter)
    with file.open(encoding='utf-8-sig',newline='') as f:
        for row in csv.DictReader(f):
            c = tally[row['Tag']]
            if row['Focal'].strip()=='1.0':
                c[row['IDN'].strip()] += 1
    scored = Counter(tags)
    for tag,c in sorted(tally.items()):
        n = sum(c.values())
        print('tag',tag,'wearer rows',n,'distinct',len(c),'nonmodal',
              n-max(c.values(),default=0),'blank',c[''],'starts',scored[tag])
    print('tags',len(tally),'no wearer rows',sum(not c for c in tally.values()),
          'nonmodal rows',sum(sum(c.values())-max(c.values(),default=0) for c in tally.values()))
    assert all(set(tally[tag])=={w} and w for tag,w in zip(tags,whales))
    unknown = [tag for tag,w in zip(tags,whales) if w=='9999']
    assert len(unknown)==40 and len(set(unknown))==1
    print('unknown tags',len(set(unknown)),'starts',len(unknown))


def main(root,folder):
    if not __debug__:
        raise ValueError('assertions required')
    verify(folder)
    m = jc.source(root)
    mod,D,tags,W = m.build(folder)
    check_ids(folder/mod.S19A,tags,W)
    jc.analyse(m,D,W,'original',True)
    dates = [r[0] for r in D]
    M = m.Cox(D,dates)
    b = M.fit(M.by_group(M.obs))
    cache = {}
    def omitted(idx):
        key = tuple(sorted(idx))
        if key not in cache:
            keep = np.ones(len(D),bool)
            keep[list(key)] = False
            subset = [row for row,yes in zip(D,keep) if yes]
            R = m.Cox(subset,[r[0] for r in subset])
            fit = R.fit(R.by_group(R.obs),beta=b)[0]
            err = abs(fit-jc.independent.fit(subset))
            assert err<1e-5
            cache[key] = fit,err
        return cache[key][0]

    def interval(groups):
        share = max(map(len,groups))/len(D)
        half = t.ppf(.975,len(groups)-1)*m.jack_se(np.array([omitted(g) for g in groups]))
        return (*jc.ratio(b[0],half,1),2*half,len(groups),share)

    def estimates(name,labels,ref=None):
        by = defaultdict(list)
        for i,w in enumerate(labels):
            by[w].append(i)
        parts = [list(by.values()),jc.connected(dates,labels)]
        out = []
        for j,groups in enumerate(parts):
            lo,hi,width,n,share = interval(groups)
            delta = abs(width/ref[j][2]-1) if ref is not None else 0.
            print(name,['wearer','connected'][j],n,'bounds %.6f %.6f width %.6f' %
                  (lo,hi,width),'abs rel change %.6f largest %.5f' % (delta,share),
                  'majority',share>.5)
            out.append([lo,hi,width,delta,share])
        return np.array(out)
    ref = estimates('original',W)
    rows = []
    for k,w in enumerate(sorted(set(W)-{'9999'},key=int),1):
        moved = [w if a=='9999' else a for a in W]
        rows.append(estimates('merge%02d' % k,moved,ref))
    assert len(rows)==14
    estimates('separate_tags',tags,ref)
    for j,key in enumerate(['wearer','connected']):
        data = np.stack(rows)[:,j,:]
        print('summary',key,'min/max across 14 merges')
        for i,field in enumerate(['lower','upper','log_width','abs_rel_change','share']):
            print(field,'%.7f %.7f' % (min(data[:,i]),max(data[:,i])))
        print('changes above 10 percent',int(sum(data[:,3]>.10)))
    print('distinct omissions',len(cache),'second fit max abs error %.3g' %
          max(err for _,err in cache.values()))


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
