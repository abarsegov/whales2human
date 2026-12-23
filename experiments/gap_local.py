"""GP-04. python -IB gap_local.py CU_INPUTS MAY_INPUTS"""
from collections import defaultdict
from itertools import pairwise
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gap_enrichment import dominica, may, wj, sc, H, ct, BIG, integrate


def assign(folder, groups):
    rows, _, _ = sc.load(folder)
    out = {}
    for k, gaps in groups.items():
        ids = defaultdict(list)
        for i, (_, _, cluster) in enumerate(wj.clusters([r for r in rows if r['tag']==k])):
            for a,b in pairwise(r for r in cluster if r['focal']==1):
                ids[a['end'],b['start']].append(f'{k}.{i}')
        assert all(len(ids[g.e,g.t])==1 for g in gaps)
        out[k] = [(ids[g.e,g.t][0],g) for g in gaps]
    assert sum(map(len,out.values()))==442
    return out


def matrix(items, u):
    # Columns are intervals of constant risk, outcome and exposure.
    # Derive all breakpoints independently from individual click trains.
    step = 3*u//10
    hi = 99*step
    def trim(x):
        return max(step,min(hi,x))
    pts = {step,hi}
    cells = []
    which = defaultdict(list)
    for i,(group,g) in enumerate(items):
        which[group].append(i)
        d = g.t-g.e
        spans = [(0,step,d),(1,d-step,d)]
        for p in g.other:
            for direction,anchor,marks in [(0,g.e,p),(1,-g.t,[-a for a in reversed(p)])]:
                onset = marks[0]-anchor
                spans.append((4+direction,onset,onset+u))
                if len(marks)>1:
                    spans.append((2+direction,marks[1]-anchor,onset+u))
        for j,a,b in spans:
            a,b = trim(a),trim(b)
            if a<b:
                pts.update((a,b))
                cells.append((j,i,a,b))
    grid = sorted(pts)
    at = {x:i for i,x in enumerate(grid)}
    widths = np.array([(b-a)/step for a,b in pairwise(grid)])
    flags = np.zeros((6,len(items),len(widths)),bool)
    for j,i,a,b in cells:
        flags[j,i,at[a]:at[b]] = True
    risk,hit = flags[:2]
    assert not np.any(hit & ~risk)
    warned = flags[2:] & risk
    def reference(rows):
        n = risk[rows].sum(0)
        frac = warned[:,rows,:].sum(1)/np.maximum(1,n)
        return n>=2,frac
    def measure(rows,keep,frac):
        y = hit[rows] & keep
        counts = y.sum(0)
        obs = (warned[:,rows,:] & y).sum(1)
        return np.r_[np.sum(counts*widths),np.sum(obs*widths,axis=1),
                     np.sum(frac*counts*widths,axis=1)]
    eligible,base = reference(slice(None))
    results = {}
    for key,idx in which.items():
        kept,local = reference(idx)
        assert not (kept & ~eligible).any()
        results[key] = np.stack([measure(idx,eligible,base),measure(idx,kept,base),
                                 measure(idx,kept,local)])
        assert np.array_equal(results[key][1,:5],results[key][2,:5])
    return results


def check(label,groups,dates,unit):
    by_unit = {}
    max_error = 0.
    for tag,items in sorted(groups.items()):
        blocks = matrix(items,unit)
        swept,_ = integrate([g for key,g in items],unit)
        diff = np.max(abs(sum(blocks.values())[0]-swept))
        assert diff<=1e-7, (tag,diff)
        max_error = max(max_error,diff)
        for key,v in blocks.items():
            if label=='May':
                clip,_ = integrate([g for k,g in items if k==key],unit)
                diff = np.max(abs(clip-v[2]))
                assert diff<=1e-7, (key,diff)
                max_error = max(max_error,diff)
            by_unit[dates[tag],key] = v
    print('check',label,'tags gaps blocks contributing max_error',len(groups),
          sum(map(len,groups.values())),len(by_unit),sum(v[2,0]>0 for v in by_unit.values()),
          f'{max_error:.3g}')
    return by_unit


def stats(v):
    n = v[0]
    a,b,c,d = (v[1:5]-v[5:])/n if n else np.full(4,np.nan)
    return n,a,b,a-b,c,d,c-d


def contrast(v):
    return stats(v[2])[3]


def report(scope,vs):
    full,matched,local = map(stats,vs)
    for name,values in zip(['tag','kept','local'],[full,matched,local]):
        print(scope,name,*(f'{v:.7f}' for v in values))
    print('changes',scope,'selection comparator',f'{matched[3]-full[3]:+.7f}',
          f'{local[3]-matched[3]:+.7f}')


def summarize(name,blocks):
    daily = defaultdict(lambda:np.zeros((3,9)))
    for (date,_),v in blocks.items():
        daily[date] += v
    total = sum(daily.values())
    report('summary '+name,total)
    for unit,parts in [('block',{k:v for (_,k),v in blocks.items()}),('date',daily)]:
        removal = [(contrast(total-v),k) for k,v in parts.items() if 0<v[2,0]<total[2,0]]
        if removal:
            print('delete',name,unit,'min max',*min(removal),*max(removal))
    return daily,total


def main(folder,may_folder):
    groups,days = dominica(folder)
    dom = check('S19A',assign(folder,groups),days,wj.U)
    tags = defaultdict(list)
    for key,gaps in may(may_folder).items():
        tags[key[:6]].extend((key,g) for g in gaps)
    clips = check('May',tags,ct.DATES,H)
    print('columns equivalent_hits Qf Qr Qdiff Pf Pr Pdiff')
    daily,all_dates = summarize('S19A',dom)
    rest,others = summarize('excluding-March-2',{k:v for k,v in dom.items() if k[0]!=BIG})
    may_days,_ = summarize('May',clips)
    for label,dates in [('S19A',daily),('May',may_days)]:
        for day,v in sorted(dates.items()):
            report('day '+label+' '+day,v)
    for (date,key),v in sorted(dom.items()):
        print('block',date,key,*(f'{x:.7f}' for x in stats(v[2])))
    eligible = sum(v[2,0]>=5 for v in rest.values())
    enough = daily[BIG][2,0]>=75 and others[2,0]>=75 and eligible>=4
    signs = contrast(all_dates)>0 and contrast(others)<0
    print('decision other_dates_5',eligible,'support',bool(enough),'signs',bool(signs),
          'inconclusive' if not enough else ('retained' if signs else 'failed'))


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
