"""FL111. Missing start or a second use of an earlier train?"""
from decimal import Decimal as D
from functools import lru_cache
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from history import load,history
from intervene import clip,evidence,reconstruct,score,MODES,HZ

TOL = D('.002')


def match(x,y):
    @lru_cache(None)
    def walk(i,j):
        if i==len(x) or j==len(y):
            return 0,D(0),()
        options = [walk(i+1,j),walk(i,j+1)]
        distance = abs(x[i]-y[j])
        if distance<=TOL:
            n,c,p = walk(i+1,j+1)
            options.append((n-1,c+distance,((i,j),)+p))
        return min(options)
    negative,cost,pairs = walk(0,0)
    assert len(pairs)==-negative
    # Earliest compatible points can be used in a maximum-cardinality
    # monotone matching, even when they are not the lowest-cost path.
    i = j = n = 0
    while i<len(x) and j<len(y):
        if x[i]<y[j]-TOL:
            i += 1
        elif y[j]<x[i]-TOL:
            j += 1
        else:
            i += 1
            j += 1
            n += 1
    assert n==len(pairs)
    return negative,cost,pairs


def candidate_rows(data):
    union = set().union(*(reconstruct(data,m)[1] for m in MODES))
    out = {}
    for r in data:
        key = clip(r['pair']),D(r['coreA'])/HZ
        if key in union:
            assert r['a']=='0' and r['source'][0]=='b'
            out[r['source'],int(r['row'])] = key
    assert sorted(out)==[('b19',12),('b21',2),('b21',3),('b21',5)] and set(out.values())==union
    return dict(sorted(out.items()))


def compare(may,rows,clips):
    import xlrd
    best = []
    for (src,num),(rec,u) in rows.items():
        sheet = xlrd.open_workbook(str(may/'S04'/(clip(src)+'.xls'))).sheet_by_index(0)
        fields = sheet.row_values(num-1)
        times = [D(str(q)) for q in fields[4:] if isinstance(q,float)]
        assert len(times)==int(fields[0]) and all(a<b for a,b in zip(times,times[1:]))
        roster = {m.line:m for m in clips[rec]}
        counts = []
        for offset in (0,-50,-25,25,50):
            target = [(v-times[0])+u+D(offset)/1000 for v in times]
            scored = []
            for line,m in roster.items():
                neg,cost,path = match(m.clicks,target)
                scored.append((neg,cost,line,path))
            neg,cost,line,path = min(scored)
            counts.append(-neg)
            if not offset:
                row = roster[line]
                assert path or not neg
                best.append((-neg,1-row.focal))
                print(src,num,'best A row',line,'matches',-neg,'of shorter',min(len(row.clicks),len(times)),
                      'first A/B indices 1-based',tuple(i+1 for i in path[0]) if path else None,
                      'max ms %.6f'%max((1000*abs(row.clicks[i]-target[j]) for i,j in path),default=0))
        print('max matches at 0 -50 -25 +25 +50 ms',*counts)
    return best


def worlds(base,rows):
    s,clips,predict,cue,a,b = base
    @lru_cache(None)
    def rerun(key,prior):
        rec,line = key
        run = history(s,clips[rec],line,a[key][0],prior)
        assert run is not None
        return predict(list(run),cue[key])
    scores = {}
    for state in product((-1,0,1),repeat=len(rows)):
        replay = {}
        for k,(issue,nxt,y,p) in a.items():
            selected = [(t,label) for (rec,t),label in zip(rows.values(),state)
                        if rec==k[0] and label>=0]
            earlier = tuple(sorted((t,v) for t,v in selected if t<=issue))
            future = [(t,v) for t,v in selected if issue<t<nxt]
            u,v = min(future+[(nxt,y)])
            replay[k] = issue,u,v,rerun(k,earlier)
        scores[state] = score(replay,('A','B'),{})
    assert len(scores)==81 and len(a)==60
    assert round(scores[(-1,)*4],8)==-.00140491
    assert round(min(scores.values()),8)==-.00380762 and round(max(scores.values()),8)==.00005598
    return scores


def main(source,retag,may,library,folder):
    sys.path.append(str(Path(library).resolve()))
    base = load(source,Path(retag).resolve(),Path(may))
    data = evidence(Path(folder),Path(may))
    rows = candidate_rows(data)
    best = compare(Path(may),rows,base[1])
    scores = worlds(base,rows)
    hits = [state for state,g in scores.items() if g>=0]
    size = lambda state:sum(i>=0 for i in state)
    print('reversing states',len(hits),'of',len(scores),'fewest additions',min(map(size,hits)))
    print('roles -1 absent 0 wearer 1 other')
    for j,key in enumerate(rows):
        top = max(v for state,v in scores.items() if state[j]<0)
        single = [v for state,v in scores.items() if state[j]>=0 and size(state)==1]
        print(*key,'reversing roles',sorted({st[j] for st in hits}),'max without %+.8f'%top,
              'alone by role %+.8f %+.8f'%tuple(single))
    for limit in (2,3):
        clean = [v for state,v in scores.items()
                 if all(y<0 or n<limit for y,(n,role) in zip(state,best))]
        same = [v for state,v in scores.items()
                if all(y<0 or n<limit or role==y for y,(n,role) in zip(state,best))]
        print('at least',limit,'matching pulses, disallow addition',len(clean),
              '%+.8f to %+.8f'%(min(clean),max(clean)),'require same role if added',len(same),
              '%+.8f to %+.8f'%(min(same),max(same)))
    print('one-to-one matches and all 81 assignments checked')


if __name__=='__main__':
    main(*sys.argv[1:])
