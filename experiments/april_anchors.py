"""Z119. Step-one feasibility only, without scoring any replies."""
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, product
from math import floor
from pathlib import Path
import runpy
import sys


if not __debug__:
    raise RuntimeError('Enable assertions')
stage,table,pressure = sys.argv[1:]
assert stage in ('input','bounds','count','depth','all')
root = Path(__file__).resolve().parent
def check(path,pin,code=False):
    data = path.read_bytes()
    if code:
        data = data.replace(b'\r\n',b'\n')
    assert sha256(data).hexdigest()==pin,path


class Inputs:
    def __truediv__(self,key):
        if key in ('S19A','S06'):
            return self
        return Path(table) if key.endswith('.csv') else Path(pressure)/key


parser = root/'own_tag_reply.py'
manifest = root/'own-tag-reply-run.sha256'
check(parser,'e2da9a8e989623066fa0d565e69a99436b5e241609debaa09915e9920a30a359',True)
check(manifest,'06d12a081b1df2ab71bd6d104c2a3772b89862f566c5b2bc4931b76c3cdc1326',True)
api = runpy.run_path(str(parser))
pins = {k:h for h,k in (l.split() for l in manifest.read_text().splitlines() if l.strip())}
src = Inputs()
csv = 'dswp-2014-2016-retagged-maor-2025.csv'
check(src/csv,pins['S19A/'+csv])
tags = api['load_s19a'](src)
names = ('sw119a','sw119b')
raw = [tags[name] for name in names]
for tag in names:
    name = api['S06'][tag]
    check(src/name,pins['S06/'+name])
depths = [api['load_depth'](src,tag) for tag in names]
print('Z119-01 pressure sample rates',*(fs for z,fs in depths))
def matched(p):
    return [(a['id'],b['id']) for a,b,label in p['matches']]


original = api['build_pair'](*raw,hour=True)
base = api['build_pair'](*raw,hour=False)
assert matched(base)==matched(original) and base['anchors']==original['anchors']
rows = original['matches']
labels = [v[2] for v in rows]
t = [a['start'] for a,b,k in rows]
d = [b['start']-a['start'] for a,b,k in rows]
amb = [i for i,k in enumerate(labels) if k=='conflict']
assert len(t)==len(set(t))==69 and len(amb)==37 and len(base['anchors'])==5
print('matches',len(t),sorted(Counter(labels).items()),'anchors',len(base['anchors']))
active = [i for i,l in enumerate(labels) if l in ('A','B','conflict')]
components = []
for i in active:
    if not components or t[i]-t[components[-1][-1]]>10:
        components.append([])
    components[-1].append(i)
print('temporal components with calls / ambiguous / possible contact edges')
print(*['%d/%d/%d'%(len(v),len(set(v)&set(amb)),sum(t[j]-t[i]<=10 for i,j in combinations(v,2))) for v in components])
print('largest 10s forward neighborhood including self',max(sum(0<=t[j]-t[i]<=10 for j in active) for i in active))
if stage=='input':
    sys.exit(0)

solver = runpy.run_path(str(root/'anchor_milp.py'))['solve']


def directed(times,states):
    pairs = set()
    for i,x in enumerate(states):
        if x not in ('A','B'):
            continue
        other = 'B' if x=='A' else 'A'
        near = [(abs(times[j]-times[i]),times[j],j) for j,l in enumerate(states)
                if l==other and abs(times[j]-times[i])<=10]
        if near:
            j = min(near)[2]
            pairs.add((i,j) if x=='A' else (j,i))
    return sorted(pairs)


def matching(edges):
    chosen = {}
    def visit(a,seen):
        for i,j in edges:
            if i!=a or j in seen:
                continue
            seen.add(j)
            if j not in chosen or visit(chosen[j],seen):
                chosen[j] = a
                return True
        return False
    return sum(visit(a,set()) for a in sorted({i for i,j in edges}))


def states(word):
    result = list(labels)
    for i,k in zip(amb,word,strict=True):
        if k!='X':
            result[i] = k
    return result


def replay(word,edges):
    flags = {}
    for i,x in zip(amb,word,strict=True):
        if x!='X':
            a,b,_ = rows[i]
            flags[a['id']] = int(x=='A')
            flags[b['id']] = int(x=='B')
    amended = [[dict(r,focal=flags.get(r['id'],r['focal'])) for r in g] for g in raw]
    p = api['build_pair'](*amended,*depths,hour=True)
    assert matched(p)==matched(original)
    assert [r[2] for r in p['matches']]==states(word)
    expected = sorted(((t[i]+t[j])/2,(d[i]-d[j])/2) for i,j in edges)
    assert expected==sorted((h['time'],h['travel']) for h in p['anchors'])
    if len(edges)<10:
        assert p['failed']=='fewer than ten anchors'
        return p
    order = sum((d[i]-d[j])/2>-.0005 for i,j in edges)
    assert p['order']==order/len(edges) and p['order_ok']==(10*order>=9*len(edges))
    passed = checked = 0
    for h in p['fixes']:
        depths_here = []
        for name,(z,fs) in zip(('a','b'),depths):
            m = floor(h[name]['start']*fs)
            if 0<=m<len(z):
                depths_here.append(float(z[m]))
        if len(depths_here)==2:
            checked += 1
            passed += 1.02*h['dist']>=abs(depths_here[0]-depths_here[1])-5
    assert (p['depth_checked'],p['depth_passed'])==(checked,passed)
    assert p['depth_ok']==(checked>0 and passed*20>=checked*19)
    return p


def toys():
    times = [0.,1.,2.,11.,21.,31.,42.]
    delays = [.002,.001,.003,.005,-.001,0.,.009]
    lab = ['A','conflict','B','conflict','conflict','conflict','third']
    stats = []
    for word in product('XAB',repeat=4):
        l = lab.copy()
        for i,x in zip((1,3,4,5),word):
            l[i] = x
        e = directed(times,l)
        good = sum((delays[i]-delays[j])/2>-.0005 for i,j in e)
        stats.append((len(e),matching(e),4-word.count('X'),10*good>=9*len(e)))
    for cap,order,m in [(0,False,0),(2,False,3),(4,True,2),(4,True,6)]:
        for k,obj in enumerate(('anchors','disjoint','edits')):
            eligible = [s[k] for s in stats if s[2]<=cap and (s[3] or not order) and s[0]>=m]
            result = solver(times,delays,lab,obj,cap,order,m)
            assert (result[0] if result else None)==((min if k==2 else max)(eligible) if eligible else None)
    print('Z119-02 synthetic exhaustive checks passed')


def optimize():
    solutions = {}
    print('order objective change_budget lower_limit optimum')
    for order in (False,True):
        tasks = [('anchors',None,0),('disjoint',None,0),('edits',None,10)]
        if not order:
            tasks = [('anchors',j,0) for j in range(4)]+tasks
        for obj,cap,m in tasks:
            result = solver(t,d,labels,obj,cap,order,m)
            val = None
            if result:
                val,word,e = result
                assert e==directed(t,states(word))
                assert val=={'anchors':len(e),'disjoint':matching(e),'edits':len(word)-word.count('X')}[obj]
                assert cap is None or len(word)-word.count('X')<=cap
                assert not order or 10*sum((d[i]-d[j])/2>-.0005 for i,j in e)>=9*len(e)
                assert len(e)>=m
                replay(word,e)
            if cap is not None:
                assert val==[5,5,6,7][cap]
            solutions[order,obj,cap] = val
            print(order,obj,cap,m,val,flush=True)
    return solutions


toys()
solutions = optimize()
if stage=='bounds':
    sys.exit(0)

# Separately count assignments by local factors in chronological order.

assert all(all(i in amb for i in c) or not any(i in amb for i in c) for c in components)
fixed = directed(t,labels)
assert len(fixed)==5 and not any(set(e)&set(amb) for e in fixed)


def bad(i,j):
    return int((d[i]-d[j])/2<=-.0005)


def closer(i,j):
    return tuple(k for k in amb if k!=i and (abs(t[i]-t[k]),t[k])<(abs(t[i]-t[j]),t[j]))


ending = {i:[] for i in amb}
for a,b in combinations(amb,2):
    if t[b]-t[a]<=10:
        u,v = closer(a,b),closer(b,a)
        ending[max((a,b)+u+v)].append((a,b,u,v))

scope = []
for pos in range(len(amb)+1):
    used = {z for w in amb[pos:] for a,b,u,v in ending[w] for z in (a,b)+u+v}
    scope.append(tuple(i for i in amb[:pos] if i in used))


@lru_cache(None)
def advance(pos,hist,x):
    now = dict(zip(scope[pos],hist,strict=True))
    now[amb[pos]] = x
    count = faults = 0
    for a,b,u,v in ending[amb[pos]]:
        if {now[a],now[b]}!={'A','B'}:
            continue
        if all(now[k]!=now[b] for k in u) or all(now[k]!=now[a] for k in v):
            count += 1
            faults += bad(a,b) if now[a]=='A' else bad(b,a)
    return ''.join(now[j] for j in scope[pos+1]),count,faults


@lru_cache(None)
def suffix(pos,hist):
    if pos==len(amb):
        return {(0,len(fixed),sum(bad(*e) for e in fixed)):1}
    out = Counter()
    for x in 'XAB':
        nxt,y,z = advance(pos,hist,x)
        for (ed,n,b),num in suffix(pos+1,nxt).items():
            out[ed+int(x!='X'),n+y,b+z] += num
    return out


def census():
    hist = suffix(0,'')
    assert sum(hist.values())==3**len(amb)
    print('Z119-03 all assignments',sum(hist.values()),'peak remembered symbols',max(map(len,scope)))
    for k in range(4):
        assert max(n for ed,n,b in hist if ed<=k)==solutions[False,'anchors',k]
    for order in (False,True):
        ok = {(ed,n,b):v for (ed,n,b),v in hist.items() if not order or 10*b<=n}
        mx = max(n for ed,n,b in ok)
        mn = min(ed for ed,n,b in ok if n>=10)
        assert mx==solutions[order,'anchors',None] and mn==solutions[order,'edits',None]
        print('order',order,'max',mx,'at least ten',sum(v for (e,n,b),v in ok.items() if n>=10),
              'minimum edits',mn,'ways at minimum',sum(v for (e,n,b),v in ok.items() if e==mn and n>=10))
    # The disputed clusters are separated from all fixed calls. Even a
    # complete graph can supply only floor(size/2) disjoint edges per cluster.
    cap = matching(fixed)+sum(len(c)//2 for c in components if c[0] in amb)
    print('fixed disjoint',matching(fixed),'overall disjoint upper bound',cap)
    for order in (False,True):
        assert cap==solutions[order,'disjoint',None]
    print('fixed order failures',sum(bad(*e) for e in fixed))
    print('step 1 checks and temporal bounds agree')


census()
if stage=='count':
    sys.exit(0)

def candidates():
    @lru_cache(None)
    def completions(pos,hist,remaining,count,errors):
        return sum(num for (ed,n,b),num in suffix(pos,hist).items()
                   if ed==remaining and count+n>=10 and 10*(errors+b)<=count+n)

    def walk(pos,hist,remaining,count,errors,word):
        if not completions(pos,hist,remaining,count,errors):
            return
        if pos==len(amb):
            yield word
            return
        for x in 'XAB':
            nxt,n,b = advance(pos,hist,x)
            yield from walk(pos+1,nxt,remaining-int(x!='X'),count+n,errors+b,word+x)

    for changes in range(solutions[True,'edits',None],len(amb)+1):
        yield from walk(0,'',changes,0,0,'')


def depth_search():
    attempts = Counter()
    for word in candidates():
        if sum(attempts.values())==250000:
            print('Z119-04 search cap reached',sorted(attempts.items()))
            return
        changed = len(word)-word.count('X')
        attempts[changed] += 1
        edges = directed(t,states(word))
        p = replay(word,edges)
        assert p['order_ok']
        if 'failed' not in p:
            used = Counter(k for e in edges for k in e)
            print('Z119-04 attempts by budget through first passing assignment',sorted(attempts.items()))
            print('edits',changed,'anchors',len(edges),'distinct calls',len(used),'max reuse',max(used.values()),
                  'disjoint',matching(edges))
            print('order',sum(1-bad(*e) for e in edges),'of',len(edges),'depth',p['depth_passed'],'of',
                  p['depth_checked'],'unchecked',p['depth_unchecked'],'file clocks',len(p['file_clock']))
            return
    print('Z119-04 no passing assignment',sorted(attempts.items()))


depth_search()
