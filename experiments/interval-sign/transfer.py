"""FL116. Compare a fixed issue roster across two annotations of the same tags."""
from bisect import bisect_left,bisect_right
from collections import Counter,defaultdict
import csv
from decimal import Decimal as D,InvalidOperation
from hashlib import sha1,sha256
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from support import load_inputs,decode
from cdf import BLOCKS

EPS = D('.001')
RETAG = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'


def table(p):
    with p.open(encoding='utf-8-sig',newline='') as r:
        return dict(enumerate(csv.DictReader(r),2))


def triples(rows,source):
    keys = {}
    for i,r in rows.items():
        try:
            v = tuple(D(r[k]) for k in ('TsTo','ICI1','ICI2'))
        except (InvalidOperation,ValueError,TypeError):
            continue
        if not all(t.is_finite() for t in v) or min(v[1:])<=0:
            continue
        tag = r['REC'][:6] if source else r['Tag']
        keys[i] = tag,v
    return keys


def link(left,right,delta):
    slots = defaultdict(list)
    for j,(tag,v) in right.items():
        slots[tag].append((v[0],j))
    for data in slots.values():
        data.sort()
    forward,back = defaultdict(list),Counter()
    for i,(tag,(t,g1,g2)) in left.items():
        t += delta
        obs = slots[tag]
        for u,j in obs[bisect_left(obs,(t-EPS,)):bisect_right(obs,(t+EPS,10**9))]:
            _,a,b = right[j][1]
            if max(abs(a-g1),abs(b-g2))<=EPS:
                forward[i].append(j)
                back[j] += 1
    return {i:v[0] for i,v in forward.items() if len(v)==1 and back[v[0]]==1}


def reverse(left,right,delta):
    # Independent integer-millisecond buckets on S01, then the same exact tolerance.
    cells = defaultdict(list)
    for i,(tag,(t,g,h)) in left.items():
        cells[tag,int(t*1000)].append((i,t,g,h))
    pairs = []
    for j,(tag,(u,x,y)) in right.items():
        u -= delta
        c = int(u*1000)
        for b in range(c-2,c+3):
            for i,t,g,h in cells[tag,b]:
                if abs(u-t)<=EPS and abs(x-g)<=EPS and abs(y-h)<=EPS:
                    pairs.append((i,j))
    degree = [Counter(p[k] for p in pairs) for k in range(2)]
    return {i:j for i,j in pairs if degree[0][i]==degree[1][j]==1}


def blocks(s,retag,links):
    groups,known = defaultdict(list),{}
    byline = {}
    for i,r in retag.items():
        start = D(r['TsTo'] or 'NaN')
        n = s.integral(r['nClicks'])
        tag = r['Tag']
        if not start.is_finite() or not n or n<1 or tag[2:5] not in s.DATES:
            continue
        if tag=='sw106a' and start>=s.TAG_OFF:
            continue
        key = tag,r['REC'],r['Bout']
        full = [start]
        times = [start]
        for j in range(1,n):
            v = D(r.get('ICI'+str(j),'') or 'NaN')
            if not v.is_finite():
                break
            full.append(full[-1]+v)
            if len(times)==j and EPS<=v<=3 and (tag!='sw106a' or full[-1]<s.TAG_OFF):
                times.append(full[-1])
        known[i] = full
        c = s.Call(i,key,tag,s.integral(r['Whale']),times,len(times)==n)
        groups[key].append(c)
        byline[i] = c
    conflict,paired = set(),set()
    for r in links.values():
        if r['table']=='S19A':
            i,j = int(r['line']),int(r['other_line'])
            paired.update((i,j))
            if all(s.integral(retag[t]['Whale'])==1 for t in (i,j)):
                conflict.update((i,j))
    current = s.opportunities(list(groups.values()),paired,conflict)
    by_b = {c.b:c for c in current}
    assert len(current)==len(by_b)
    return groups,byline,known,by_b,conflict,paired


def outcome(s,group,c):
    t = D(c.t)
    role1 = sorted(v for r in group if r.role==1 for v in r.times)
    j = bisect_right(role1,t)
    gap = min(s.HORIZON,role1[j]-t) if j<len(role1) else s.HORIZON
    other = min([s.HORIZON]+[v-t for r in group if r.role==1 for v in r.times if v>t])
    assert gap==other
    return gap


def agree(a,b):
    return (a<D('.6'))==(b<D('.6')) and abs(a-b)<=EPS


def direction(x):
    return (x>0)-(x<0)


def classify(s,case,data):
    orig,retag,linkage,bad,groups,byline,known,by_b,conflict,paired = data
    flags = {'original'}
    if case.linked:
        flags.add('S01_link')
    if case.b not in linkage or case.a not in linkage:
        return flags,'missing link'
    b,a = linkage[case.b],linkage[case.a]
    flags.add('mapped')
    if b in paired or a in paired:
        flags.add('S19A_link')
    if b not in byline or a not in byline or byline[a].rec!=byline[b].rec:
        return flags,'not same block'
    flags.add('block')
    group = groups[byline[b].rec]
    expected = (D(1),D(0))
    credits = tuple(D(retag[i]['Focal']) if retag[i]['Focal'] else None for i in (b,a))
    if None in credits:
        return flags,'unknown credit'
    if credits!=expected:
        return flags,'credit difference'
    flags.add('roles')
    if not all(len(byline[j].times)>=n and all(abs(v-u)<=EPS for v,u in
               zip(orig[i].times[:n],byline[j].times[:n]))
               for i,j,n in [(case.b,b,case.k),(case.a,a,case.h)]):
        return flags,'prefix difference'
    flags.add('prefix')
    t = byline[b].times[case.k-1]
    contaminated = (a in bad or b in bad or any(t-2<=v<=t+s.HORIZON
                    for r in group if r.line in bad for v in known[r.line]))
    if not contaminated:
        flags.add('screened_prefix')
    if a in conflict or b in conflict:
        return flags,'double credit'
    alt = by_b.get(b)
    if not alt or (alt.a,alt.k,alt.h)!=(a,case.k,case.h):
        return flags,'different or no decision'
    if alt.y is None:
        return flags,'unscored '+alt.state
    flags.add('transport')
    left = [r for r in orig.values() if r.rec==case.rec]
    u,v = outcome(s,left,case),outcome(s,group,alt)
    assert float(u)==case.y
    if direction(case.features[-1])==direction(alt.features[-1]):
        flags.add('sign')
    if agree(u,v):
        flags.add('endpoint')
    if agree(D(str(case.y)),D(str(alt.y))):
        flags.add('within')
    if (u<s.HORIZON)==(v<s.HORIZON):
        flags.add('status')
    if not contaminated:
        flags.add('screened')
    if 'sign' in flags and 'endpoint' in flags:
        flags.add('complete')
        if not contaminated:
            flags.add('screened_complete')
    return flags,'scored'


def summarize(results,label):
    totals = Counter(name for _,flags,_ in results for name in flags)
    print(label,'roster',len(results),'both rows/block/roles/prefix/scored',
          *(totals[k] for k in ('mapped','block','roles','prefix','transport')))
    print('outcome of lookup',sorted(Counter(reason for _,_,reason in results).items()))
    print('any links S01',totals['S01_link'],'S19A among mapped pairs',totals['S19A_link'])
    print('of transported sign/status/endpoint/within-row/sign and endpoint',
          *(totals[k] for k in ('sign','status','endpoint','within','complete')))
    print('screened prefixes, transported, both agree',
          *(totals[k] for k in ('screened_prefix','screened','screened_complete')))
    for flag in ('original','transport','complete','screened_complete'):
        days = {d for d,f,_ in results if flag in f}
        print(flag,'days',len(days),'blocks',sum(bool(set(g.split('+'))&days) for g in BLOCKS))
    print('full transport',totals['complete']==len(results))


def main(args):
    s,cases,(first,_,_) = load_inputs(args[:3])
    p,q = map(Path,args[3:])
    assert sha256(p.read_bytes()).hexdigest()==RETAG
    content = q.read_bytes().replace(b'\r\n',b'\n')
    assert sha1(b'blob '+str(len(content)).encode()+b'\0'+content).hexdigest()=='7138223b62b4a8869ad4e5764afc3c8036bdc17a'
    bad = {int(x['line']) for x in table(q).values()}
    assert len(bad)==76
    s01,retag = table(Path(args[1])),table(p)
    assert len(s01)==3840 and len(retag)==3933
    left,right = triples(s01,True),triples(retag,False)
    members = {i for c in cases for i in (c.b,c.a)}
    for shift in (-30,30,0):
        links = link(left,right,shift)
        assert links==reverse(left,right,shift)
        print('S01 shift',shift,'mutual',len(links),'case rows',len(set(links)&members),'of',len(members))
        if shift:
            assert not members.intersection(links)
    orig = {r.line:r for g in first for r in g}
    data = (orig,retag,links,bad,*blocks(s,retag,table(Path(args[2]))))
    results = [(orig[c.b].tag[2:5],*classify(s,c,data)) for c in cases]
    summarize(results,'all')
    subset = [r for c,r in zip(cases,results) if decode(c.features[:-1]) is None]
    assert len(subset)==54
    summarize(subset,'unresolved')
    print('both linkage traversals, displaced checks and independent endpoints passed')


if __name__=='__main__':
    main(sys.argv[1:])
