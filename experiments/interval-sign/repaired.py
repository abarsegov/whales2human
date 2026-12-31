"""FL117. Frozen paired forecasts under the released S19A table repairs."""
from collections import Counter,defaultdict
from dataclasses import replace
from decimal import Decimal as D
from hashlib import sha1,sha256
from pathlib import Path
import subprocess
import sys
import tempfile

sys.path.insert(0,str(Path(__file__).resolve().parent))
import cdf
import parts
import transfer as t

TARGETS = {
    'clicks':('58f7b080d641f9a0a306d9b752661a390af46ddd032c0a27537c158d257a0071',3933),
    'both':('8351d107d0d365ebe27d778b8a428c37c540effe7d870628b4e52e71407d9de4',3960)
}


def blob(path):
    raw = path.read_bytes().replace(b'\r\n',b'\n')
    return sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()


def versions(p,q,index):
    mend = q.with_name('mend.py')
    assert sha256(p.read_bytes()).hexdigest()==t.RETAG
    assert blob(q)=='7138223b62b4a8869ad4e5764afc3c8036bdc17a'
    assert blob(mend)=='0a266c4e81bfeea1ca2136a8eadffd144ada5e40'
    cuts = {int(r['line']):len(r['clicks'].split()) for r in t.table(q).values()}
    base = t.table(p)
    parents = [i for i in sorted(cuts) for _ in range(cuts[i]-1)]
    assert len(cuts)==76 and len(base)==3933 and len(parents)==27
    yield 'original',base,index,set(cuts)
    with tempfile.TemporaryDirectory(dir=q.parent) as scratch:
        for name,(key,n) in TARGETS.items():
            target = Path(scratch)/(name+'.csv')
            extra = ['--clicks'] if name=='clicks' else []
            subprocess.check_output([sys.executable,'-I','-B',mend,p,target,*extra])
            assert sha256(target.read_bytes()).hexdigest()==key
            rows = t.table(target)
            assert len(rows)==n
            descendants = {i:[i] for i in base}
            for j,row in rows.items():
                orig = j if j in base else parents[j-len(base)-2]
                if j!=orig:
                    descendants[orig].append(j)
                for field in ('Tag','REC','Bout','Whale','Focal'):
                    assert row[field]==base[orig][field],(name,j,orig,field)
            bad = {j for i in cuts for j in descendants[i]}
            links = {}
            for r in index.values():
                if r['table']=='S19A':
                    for i in descendants[int(r['line'])]:
                        for j in descendants[int(r['other_line'])]:
                            links[len(links)] = dict(r,line=i,other_line=j)
            yield name,rows,links,bad


def rescore(rows,pairs):
    values = defaultdict(list)
    for arm in 'ABDS':
        diff = []
        for block in cdf.BLOCKS:
            train = [r for r in rows if r.block!=block]
            test = [(r,u) for r,u in pairs if r.block==block]
            if not test:
                continue
            assert all(r.block==u.block for r,u in test)
            merged = [r for r,_ in test]+[u for _,u in test]
            edges,curves = parts.predict(train,merged,arm)
            ref = cdf.curves(train,merged,'across',arm)
            for k,(r,u) in enumerate(test):
                j = k+len(test)
                v,w = curves[k],curves[j]
                original = parts.crps(edges,v,r.across)
                swapped = parts.crps(edges,w,r.across)
                changed = parts.crps(edges,w,u.across)
                assert max(abs(original-ref[k][1]),abs(changed-ref[j][1]))<1e-9
                diff.append(abs(float(v[-1]-w[-1])))
                for view,loss in enumerate((original,swapped,changed)):
                    values[arm,view].append((r,loss))
        assert len(diff)==len(pairs)
        print('max abs probability change',arm,'%.12g'%max(diff))
    gains = []
    for view,title in enumerate(('original','features','features+target')):
        a,b,d,s = [1000*cdf.aggregate(values[arm,view]) for arm in 'ABDS']
        gains.append((a-b,d-s))
        print(title,'CRPS ms A B D S, A-B D-S',*('%.9f'%x for x in (a,b,d,s,a-b,d-s)))
    print('sensitivity flag',any(x*y<0 or abs(x-y)>=1 for alt in gains[1:]
                                 for x,y in zip(gains[0],alt)))


def rebuilt(s,alt,data,trial):
    groups,byline,_,_,conflict,paired = data[4:]
    group = groups[byline[alt.b].rec]
    ts = D(alt.t)
    pre = [replace(r,times=[v for v in r.times if v<=ts],complete=False)
           for r in group if r.times[0]<=ts]
    tmp, = [c for c in s.opportunities([pre],paired,conflict) if c.b==alt.b]
    assert (tmp.a,tmp.k,tmp.h,tmp.t,tmp.features)==(alt.a,alt.k,alt.h,alt.t,alt.features)
    return replace(trial,x=alt.features,inferred=t.decode(alt.features[:-1]),
                   within=alt.y,across=float(t.outcome(s,group,alt)))


def main(args):
    s,cases,(first,_,_) = t.load_inputs(args[:3])
    rows = cdf.panel(args[:3])
    assert len(rows)==len(cases)==111 and all(r.x==c.features for r,c in zip(rows,cases))
    left = t.triples(t.table(Path(args[1])),True)
    orig = {r.line:r for g in first for r in g}
    members = {i for c in cases for i in (c.b,c.a)}
    assert len(members)==222
    for name,retag,index,bad in versions(Path(args[3]),Path(args[4]),t.table(Path(args[2]))):
        print('version',name,'rows',len(retag),'inventory incl children',len(bad))
        right = t.triples(retag,False)
        for shift in (-30,30,0):
            match = t.link(left,right,shift)
            assert match==t.reverse(left,right,shift)
            print('shift, mutual links, case links',shift,len(match),len(members&match.keys()))
            if shift:
                assert not members.intersection(match)
        missing = members-match.keys()
        if name=='original':
            lost = missing
            assert len(missing)==3
        assert missing<=lost
        print('missing lines',sorted(missing),'restored (S01,S19A,inventory)',
              [(i,match[i],match[i] in bad) for i in sorted(lost-missing)])
        data = (orig,retag,match,bad,*t.blocks(s,retag,index))
        results = [(c.date,*t.classify(s,c,data)) for c in cases]
        active = {i for i,(_,f,_) in enumerate(results) if 'transport' in f}
        if name=='original':
            previous = active
        print('lost decisions',len(previous-active),'added',len(active-previous))
        for i in sorted(active-previous):
            print('new S01 incumbent',cases[i].b,'screened','screened' in results[i][1])
        for label,sub,expected in [('all',results,(108,105,9,9)),
                                   ('unresolved',[v for r,v in zip(rows,results)
                                                  if r.inferred is None],(52,50,3,3))]:
            counts = Counter(k for _,f,_ in sub for k in f)
            keys = ('mapped','block','roles','prefix','transport','sign','status','endpoint',
                    'within','complete','screened_prefix','screened','screened_complete',
                    'S01_link','S19A_link')
            vals = [counts[k] for k in keys]
            print(label,' '.join(keys),*vals)
            print('states',sorted(Counter(z for _,_,z in sub).items()))
            if name=='original':
                assert vals==[expected[0]]*10+[expected[1]]*3+list(expected[2:])
        pairs,clocks = [],0
        for i in sorted(active):
            r,c = rows[i],cases[i]
            alt = data[7][match[c.b]]
            clocks += D(alt.t)!=D(c.t)
            pairs.append((r,rebuilt(s,alt,data,r)))
        assert all(len(r.x)==len(u.x)==11 for r,u in pairs)
        print('exact issue clock changes',clocks,'exact category changes',
              *(sum(r.x[k]!=u.x[k] for r,u in pairs) for k in range(3,7)))
        print('feature changes >1e-9',*(sum(abs(r.x[k]-u.x[k])>1e-9 for r,u in pairs)
                                        for k in range(11)))
        print('changed direction, inference, unresolved, exact outcome',
              sum(t.direction(r.x[-1])!=t.direction(u.x[-1]) for r,u in pairs),
              sum(r.inferred!=u.inferred for r,u in pairs),
              sum((r.inferred is None)!=(u.inferred is None) for r,u in pairs),
              sum(r.across!=u.across for r,u in pairs))
        rescore(rows,pairs)
    print('paired checks passed')


if __name__=='__main__':
    main(sys.argv[1:])
