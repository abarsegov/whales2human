"""WJ-04. How sensitive is the T-865 lead to wearer assignment?"""
import csv
import sys
from collections import defaultdict
from copy import copy
from hashlib import sha1
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
import joining_labels as lab
from joining_components import connected,fmt
import check_lead
import numpy as np
from scipy.optimize import brentq
from scipy.stats import t


def source(root):
    pins = {'lead_placebo.py':'b6089c504f37c05a8c52b8713822bffd9513b624',
            'lead_placebo_interval.py':'e32d300b6f3e7fc80c9ed787de43e516ed30f265'}
    for file,pin in pins.items():
        data = (root/file).read_bytes().replace(b'\r\n',b'\n')
        assert sha1(b'blob '+str(len(data)).encode()+b'\x00'+data).hexdigest()==pin
    sys.path.insert(0,str(root.resolve()))
    import lead_placebo as L
    import lead_placebo_interval as m
    for mod in (L,m):
        assert Path(mod.__file__).resolve().parent == root.resolve()
    L.log = lambda *args: None
    return L,m


def risk(L,rows,dates,other=(),extra=()):
    rr = [copy(r) for r in rows]
    by = defaultdict(list)
    for r in rr:
        if r.line in other:
            assert r.focal==1
            r.focal = 0
            r.block = None if r.complete else r.reach
        by[r.tag].append(r)
    L.flag_duplicates(rr,dates)
    for r in rr:
        if r.line in extra:
            r.flag = True
    ivs,_ = L.build_intervals(rr,dates)
    return L.risk_sets(ivs,{k:L.Tag(g) for k,g in by.items()},[(-1,0),(0,1)])


def bounds(d,se,g):
    return d+np.array([-1.,1.])*se*t.ppf(.975,g-1)


def score(m,sets,dates,ids,details=None):
    days = [dates[s[0]] for s in sets]
    whales = [ids[s[0]] for s in sets]
    M = m.Cox(sets,days,whales)
    b = M.fit(M.obs)
    d = m.C@b
    leftw = M.left_out(M.obs,b,1)
    wear = bounds(d,m.jack_se(leftw),len(leftw))
    result = (len(sets),int(M.obs[:,0].sum()),int(M.obs[:,1].sum()),
              float(np.exp(d)),*map(float,np.exp(wear)))
    if details is None:
        return result
    print('panel',details,'starts/prior/future',*result[:3],
          'ratio %.7f wearer %.7f %.7f' % result[3:])
    if details=='original':
        assert result[:3]==(959,262,272)
        assert [round(float(np.exp(x)),2) for x in b[:2]]==[2.99,1.91]
        assert abs(d-.448444)<.000005
        assert np.max(np.abs(np.exp(wear)-[1.0243,2.3937]))<.0001
    errors = [abs(check_lead.fit(sets)-d)]
    for whale,value in zip(M.groups[1][0],leftw):
        others = [s for s,w in zip(sets,whales) if w!=whale]
        errors.append(abs(check_lead.fit(others)-value))
    print('second fit max error %.3g' % max(errors))
    assert max(errors)<1e-5
    leftd = M.left_out(M.obs,b,0)
    date = bounds(d,m.jack_se(leftd),len(leftd))
    comp = connected(days,whales)
    labels = np.empty(len(sets),int)
    for k,index in enumerate(comp):
        labels[list(index)] = k
    block = m.Cox(sets,days,labels)
    leftc = block.left_out(block.obs,b,1)
    ci = bounds(d,m.jack_se(leftc),len(leftc))
    print('date',fmt(np.exp(date)),'components',len(comp),fmt(np.exp(ci)))
    _,ss = M.errors(M.obs,b)
    sandwich = bounds(d,ss,len(leftd))
    top = M.value(b)
    def drop(x):
        return top-M.value(M.fit(M.obs,b,x))-1.92
    profile = np.array([brentq(drop,d-1.5,d),brentq(drop,d,d+1.5)])
    options = dict(profile=profile,sandwich=sandwich,date=date,wearer=wear)
    widest = max(options,key=lambda k:options[k][1]-options[k][0])
    print('profile',fmt(np.exp(profile)),'sandwich',fmt(np.exp(sandwich)),
          'widest',widest,fmt(np.exp(options[widest])))
    return result


def main(root,folder):
    if not __debug__:
        raise ValueError('assertions required')
    L,m = source(root)
    rows,dates = L.load(str(folder))
    file = folder/'S19A/dswp-2014-2016-retagged-maor-2025.csv'
    ids = {}
    with file.open(encoding='utf-8-sig',newline='') as f:
        for r in csv.DictReader(f):
            if r['Focal'].strip()=='1.0':
                ids.setdefault(r['Tag'],r['IDN'].strip())
    nine,wide = lab.warnings(file)
    original = risk(L,rows,dates)
    ds = [dates[s[0]] for s in original]
    ws = [ids[s[0]] for s in original]
    assert (original,ds,ws)==m.build(folder)
    base = score(m,original,dates,ids,'original')
    day = dates['sw106a']
    part = [r for r in rows if dates[r.tag]==day]
    rest = [s for s in original if dates[s[0]]!=day]
    def change(mask):
        return {r for k,r in enumerate(nine) if mask & (1<<k)}
    results = [base]
    for mask in range(1,512):
        updated = risk(L,part,dates,other=change(mask))
        sets = sorted(rest+updated,key=lambda s:s[0])
        results.append(score(m,sets,dates,ids))
    z = np.array(results)
    assert z.shape==(512,6) and np.isfinite(z).all()
    for i,key in enumerate(['starts','prior','future','ratio','lower','upper']):
        a,b = int(np.argmin(z[:,i])),int(np.argmax(z[:,i]))
        print('range',key,'%.8f %.8f' % (z[a,i],z[b,i]),'masks',a,b)
    crossing = np.flatnonzero(z[:,4]<=1)
    print('nonpositive contrast',sum(z[:,3]<=1),'lower at most one',len(crossing))
    sizes = np.array([k.bit_count() for k in range(512)])
    for i in range(10):
        print('changed',i,'masks',sum(sizes==i),'ratio at most one',
              sum(z[sizes==i,3]<=1),'lower at most one',sum(z[sizes==i,4]<=1))
    chosen = {511}
    for col in (3,4):
        chosen.update([int(np.argmin(z[:,col])),int(np.argmax(z[:,col]))])
    if len(crossing):
        first = min(map(int,crossing),key=lambda k:(k.bit_count(),k))
        print('fewest changes',first.bit_count(),'first mask',first)
        chosen.add(first)
    for k in sorted(chosen-{0}):
        full = risk(L,rows,dates,other=change(k))
        res = score(m,full,dates,ids,f'mask {k}')
        assert np.max(np.abs(z[k]-res))<1e-7
    for name,rr,extra,other in [
            ('censor nine',rows,set(nine),()),
            ('remove tag',[r for r in rows if r.tag!='sw106a'],(),()),
            ('censor broad',rows,wide,()),
            ('reassign broad',rows,(),wide)]:
        sets = risk(L,rr,dates,other=other,extra=extra)
        score(m,sets,dates,ids,name)


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
