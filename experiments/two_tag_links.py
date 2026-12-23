"""VI-02. python -I two_tag_links.py DIALOGUES_CSV RETAGGED_CSV."""
from bisect import bisect_left,bisect_right
from collections import Counter,defaultdict
from fractions import Fraction
from itertools import accumulate,combinations
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import two_tag_calibration as c
from two_tag_calibration import U,np,linprog


def stronger(tags,links):
    # Rederive offset links and check by exact line number before screening.
    all_links = []
    for tag,other in combinations(sorted(tags),2):
        if tag[:5]!=other[:5]:
            continue
        votes = {}
        for a in tags[tag]:
            if len(a.gaps)<2 or min(a.gaps)<=0:
                continue
            for b in tags[other]:
                if len(a.gaps)!=len(b.gaps) or min(b.gaps)<=0:
                    continue
                gap = max(abs(u-v) for u,v in zip(a.gaps,b.gaps))
                if gap<20000:
                    votes[a.row,b.row] = b.start-a.start,gap
        counts = Counter(round(Fraction(t,U)) for t,g in votes.values())
        def mode(values):
            top = values.most_common(2)
            if top and top[0][1]>=5 and (len(top)==1 or top[0][1]>top[1][1]):
                return top[0][0]
            return None
        clock = mode(counts)
        if clock is None:
            continue
        for pair,(t,gap) in votes.items():
            if 2*abs(t-clock*U)<=3*U:
                rest = counts-Counter([round(Fraction(t,U))])
                all_links.append((*pair,gap<10000 and mode(rest)==clock))
    degree = Counter(row for i,j,ok in all_links for row in (i,j))
    derived,strict = {},set()
    for i,j,ok in all_links:
        if degree[i]==degree[j]==1:
            derived[i],derived[j] = j,i
            if ok:
                strict.update([i,j])
    assert derived==links
    bad = set()
    anchors = {}
    for group in tags.values():
        ordered = sorted(group,key=lambda r:(r.start,r.row))
        for a,b,x in zip(ordered,ordered[1:],ordered[2:]):
            anchors[x.row] = (a.row,b.row)
        events = sorted((t,a.row,i) for a in group
                        for i,t in enumerate(accumulate(a.gaps,initial=a.start)))
        times = [t for t,id,i in events]
        for t,r,k in events:
            if k<3:
                lo,hi = bisect_left(times,t-20000),bisect_right(times,t+20000)
                if any(row!=r for _,row,_ in events[lo:hi]):
                    bad.add(r)
    return lambda r: r.row in strict and bad.isdisjoint((*anchors[r.row],r.row,links[r.row]))


def cost_by_link(rows,unit,protect):
    fixed,request,keys = c.constraints(rows,protect)
    conflicts = [frozenset((unit[i],unit[j])) for i,j in c.conflicts(rows,True)]
    def cost(missing):
        return {unit[i] for i in missing}
    for k in range(2000):
        delete = set(c.cover(conflicts))
        kept = [i for i in sorted(request) if unit[i] not in delete]
        A = np.array(fixed+[request[i] for i in kept],int)
        result = linprog(np.zeros(len(keys)),A_ub=-A,b_ub=-np.ones(len(A)),
                         bounds=(None,None),method='highs')
        if result.success:
            y = [round(float(v)*10000) for v in result.x]
            if not all(sum(int(w)*z for w,z in zip(row,y))>=1 for row in A):
                break
            assert cost(c.check_choice(rows,dict(zip(keys,y)),protect))==delete
            return len(delete),len(delete)
        if result.status!=2:
            break
        support = c.verify_infeasibility(A)
        if not support:
            break
        core = frozenset(unit[kept[i-len(fixed)]] for i in support if i>=len(fixed))
        assert core and core.isdisjoint(delete)
        conflicts.append(core)
    upper = cost(c.check_choice(rows,{key:key[1] for key in keys},True))
    return len(c.cover(conflicts)),len(upper)


def panel(name,rows,links):
    grouped = defaultdict(list)
    for r in rows:
        grouped[r.tag[:5]].append(r)
    print(name,'day n links both raw-missed-links | unprotected: missed decisions, links | protected: same')
    results = []
    for date,data in sorted(grouped.items()):
        unit = {r.row:min(r.row,links[r.row]) for r in data}
        multiplicity = Counter(unit.values())
        assert max(multiplicity.values())<=2
        raw = {unit[r.row] for r in data if r.sign*(2*r.alt-r.low-r.high)<=0}
        summary = [len(data),len(multiplicity),sum(n==2 for n in multiplicity.values()),len(raw)]
        for protect in [False,True]:
            lo,hi = c.solve(data,protect,False)
            a,b = cost_by_link(data,unit,protect)
            assert a<=hi and b<=len(raw)
            summary.extend([lo,hi,a,b])
        results.append(summary)
        print(' ',date,*summary[:4],'|',*summary[4:8],'|',*summary[8:])
    total = [sum(v) for v in zip(*results)]
    print('  totals',*total[:4],'|',*total[4:8],'|',*total[8:])
    print('  dates with forced link errors',sum(r[6]>0 for r in results),sum(r[10]>0 for r in results))
    return total


def main(dialogues,retagged):
    rows = c.cohort(dialogues,retagged)
    tags,_ = c.read(dialogues,retagged)
    links = c.crosswalk(tags)
    clean = list(filter(stronger(tags,links),rows))
    raw = sum(r.sign*(2*r.alt-r.low-r.high)>0 for r in clean)
    edges = c.conflicts(clean,False)
    fixed = len(clean)-len(c.matching(edges))
    assert fixed==len(clean)-len(c.cover([frozenset(e) for e in edges]))
    print('strict clean / raw retained / fixed reference ceiling',len(clean),raw,fixed)
    assert (len(clean),raw,fixed)==(132,118,121)
    full = panel('all',rows,links)
    assert full[:3]==[174,93,81] and full[4:6]==full[8:10]==[14,14]
    panel('strict and clean',clean,links)
    print('Each pair of reported costs gives lower and upper bounds. Equal counts certify the optimum.')


if __name__=='__main__':
    main(*sys.argv[1:])
