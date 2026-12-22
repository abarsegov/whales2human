"""LC-01: independently enumerate the timing rule of #1767."""
from array import array
from collections import defaultdict
from hashlib import file_digest
import sys

import numpy as np

SHA = '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2'
KEYS = ['21 listed','21 all','21 horizon','10 listed','10 all','10 horizon','10-20 horizon']


def read(file):
    by = defaultdict(lambda:array('d'))
    with open(file,'rb') as f:
        if file_digest(f,'sha256').hexdigest()!=SHA:
            raise ValueError('source changed')
        f.seek(0)
        next(f)
        for line in f:
            _,sec,tag,_ = line.split()
            by[tag.strip(b'"').decode()].append(float(sec))
    return {k:np.sort(np.frombuffer(v,dtype='d')) for k,v in sorted(by.items())}


def sequential(t):
    a = np.zeros((7,4),int)
    run = []
    for i in range(1,len(t)-1):
        gap = t[i]-t[i-1]
        if not .2<=gap<=2.5:
            run.clear()
            continue
        run.append(gap)
        n = len(run)
        if n<10:
            continue
        late = gap>1.05*sorted(run[-6:-1])[2]
        following = t[i+1]-t[i]
        listed = following>=3 or .2<=following<=2.5
        horizon = t[i]+3<=t[-1]
        take = [n>=21 and listed,n>=21,n>=21 and horizon,listed,True,horizon,n<21 and horizon]
        for k,ok in enumerate(take):
            if ok:
                a[k,2*int(late)]+=1
                a[k,2*int(late)+1]+=int(following>=3)
    return a


def tabulate(t):
    g = np.diff(t)
    if len(g)<11:
        return np.zeros((7,4),int),np.zeros((2,3),int)
    # Last bad index measured in click coordinates, one-based on gaps.
    j = np.arange(1,len(g)+1)
    age = j-np.maximum.accumulate(np.where((g<.2)|(g>2.5),j,0))
    i = np.flatnonzero(age[:-1]>=10)
    before = np.stack([g[i-k] for k in range(1,6)],axis=1)
    late = g[i] > 1.05*np.partition(before,2,axis=1)[:,2]
    after = g[i+1]
    case = after>=3
    short = after<.2
    between = (after>2.5)&(after<3)
    kept = ~(short|between)
    horizon = t[i+1]+3<=t[-1]
    long = age[i]>=21
    rows,counts = [],[]
    def row(mask):
        return [(mask & ~late).sum(), (mask & ~late & case).sum(),
                (mask & late).sum(), (mask & late & case).sum()]
    for sel in [long,np.ones(len(i),bool)]:
        counts.append([(sel&short).sum(),(sel&between).sum(),(sel&~horizon).sum()])
        rows.extend([row(sel&kept),row(sel),row(sel&horizon)])
    rows.append(row(~long&horizon))
    return np.array(rows),np.array(counts)


def rates(z):
    a,b,c,d = z.T
    return b/a,d/c,(d/c)/(b/a)


def show(key,z):
    a,b,c,d = z.sum(axis=0)
    lo,hi,r = rates(z)
    print(key,'tags',len(z),'clicks',a+c,'pauses',b+d,'warned',c,d,'unwarned',a,b)
    print(' rates %.8f %.8f median %.7f above 1 %d fraction %.6f' %
          (hi.mean(),lo.mean(),np.median(r),sum(r>1),np.mean(r>1)))
    return r


def resample(tags,ratio):
    rng = np.random.default_rng(176701)
    for label in ['tags','prefixes']:
        classes = defaultdict(list)
        for i,tag in enumerate(tags):
            classes[tag if label=='tags' else tag[:-1]].append(i)
        units = [classes[k] for k in sorted(classes)]
        draws = rng.integers(len(units),size=(4000,len(units)))
        summary = []
        for draw in draws:
            keep = [z for k in draw for z in units[k]]
            u,v = np.median(ratio[:,keep],axis=1)
            summary.append([u,v,v/u])
        bounds = np.quantile(summary,[.025,.975],axis=0)
        print(label,len(units),'percentiles by column original new quotient')
        for row in bounds:
            print(' '.join('%.7f' % f for f in row))


def main(file):
    if not __debug__:
        raise RuntimeError('assertions required')
    by = read(file)
    state = []
    exclusions = []
    check = {'sw15_090a','sw19_241b'}
    assert check.issubset(by)
    for tag,t in by.items():
        a,b = tabulate(t)
        state.append(a)
        exclusions.append(b)
        if tag in check:
            np.testing.assert_array_equal(a,sequential(t))
    print('sequential checks passed',len(check))
    data = np.array(state)
    ex = np.array(exclusions)
    a,b,c,d = data.transpose(2,0,1)
    enough = b+d>=10
    defined = (c>0)&(b>0)
    tagged = enough[:,0]
    totals = data[tagged,0,:].sum(axis=0)
    obs = [int(tagged.sum()),int(totals[0]+totals[2]),int(totals[1]+totals[3])]
    print('original tags clicks pauses',*obs)
    assert obs==[148,3310986,31321]
    original = tagged & defined[:,0]
    r = show('recount',data[original,0,:])
    assert len(r)==148 and round(np.median(r),1)==3.9 and (r>1).sum()==146
    common = original & defined[:,:6].all(axis=1)
    tags = np.array(list(by))[common]
    print('common tags',len(tags),'all tags',len(by))
    for label,mask in [('all',np.ones(len(by),bool)),('common',common)]:
        for n,vals in zip((21,10),ex[mask].sum(axis=0)):
            print(label,n,'under .2, between 2.5 and 3, censored',*vals)
    print('fixed intersection')
    ratios = [show(k,data[common,i,:]) for i,k in enumerate(KEYS[:6])]
    print('separately qualifying cohorts')
    for i,k in enumerate(KEYS):
        mask = enough[:,i]&defined[:,i]
        if mask.any():
            show(k,data[mask,i,:])
        else:
            print(k,'no support')
    new = ratios[5]
    print('ratio of medians %.8f' % (np.median(new)/np.median(ratios[0])),
          'criterion',bool(np.median(new)>=2 and np.mean(new>1)>=.9))
    resample(tags,np.stack([ratios[0],new]))


if __name__=='__main__':
    main(sys.argv[1])
