"""WJ-02. Recompute the T-737 risk sets after changes to caller attribution."""
import sys
from pathlib import Path
from collections import Counter, defaultdict
from itertools import combinations
import csv

sys.path.insert(0,str(Path(__file__).resolve().parent))
import joining_components as jc
import numpy as np
import pandas as pd


def warnings(file):
    # Reconstruct the two T-1671 warning lists independently of T-737 flags.
    df = pd.read_csv(file)
    w = df[(df.Focal==1) & (df.Tag!='sw133b')]
    gaps = w[[f'ICI{i}' for i in range(1,41)]].fillna(0).astype(float)
    reject = set()
    for _,day in w.groupby(w.Tag.str[:-1]):
        for t,u in combinations(sorted(day.Tag.unique()),2):
            a,b = (day.index[day.Tag==x].to_numpy() for x in (t,u))
            ga,gb = gaps.loc[a].to_numpy(),gaps.loc[b].to_numpy()
            i,j = np.where(np.max(np.abs(ga[:,None,:]-gb),axis=2)<.002)
            if len(i):
                lags = w.loc[a[i],'TsTo'].to_numpy()-w.loc[b[j],'TsTo'].to_numpy()
                good = np.abs(lags-np.median(lags))<1
                reject.update(a[i[good]])
                reject.update(b[j[good]])
    w = w.drop(index=list(reject))
    late = (w.Tag=='sw106a') & (w.TsTo>30000) & (w.guy_coda_type=='1+1+3')
    pulse = w[[f'IPI{i}' for i in range(1,41)]].apply(pd.to_numeric,errors='coerce')
    med = pulse.where(pulse>0).median(axis=1)
    delta = np.log(med/med.groupby(w.Tag).transform('median'))
    bad = delta.isna() | (delta.abs()>=np.log(1.05))
    nine,wide = list(w.index[late]+2),set(w.index[bad]+2)
    print('warning retained',len(w),'late',len(nine),'broad',len(wide),
          'intersection',len(wide.intersection(nine)))
    assert (len(w),len(nine),len(wide))==(1321,9,62)
    return nine,wide


def wearer_ids(file):
    counts = defaultdict(Counter)
    with file.open(encoding='utf-8-sig',newline='') as f:
        for r in csv.DictReader(f):
            if r['Focal'].strip()=='1.0':
                counts[r['Tag']][r['IDN'].strip()] += 1
    return {t:c.most_common(1)[0][0] for t,c in counts.items()}


def panel(mod, rows, dates, ids, other=(), extra=()):
    rr = [dict(r,focal=0) if r['line'] in other else r for r in rows]
    flagged = mod.flag_duplicates(rr,dates).union(extra)
    ivs,_,ctx,_ = mod.build(rr,dates,flagged)
    sets = mod.risk_sets(ivs)
    lists = {t:mod.tag_lists(c['group'],flagged) for t,c in ctx.items()}
    design = mod.design(ivs,sets,lists)
    events = [ivs[i] for i,_,_ in sets]
    return design,[ids[e['tag']] for e in events],events,flagged


def score(m,d):
    M = m.Cox(d,[r[0] for r in d])
    return float(np.exp(M.fit(M.by_group(M.obs))[0]))


def main(root,folder):
    if not __debug__:
        raise ValueError('assertions required')
    m = jc.source(root)
    mod,D,tags,W = m.build(folder)
    rows = mod.load(folder,mod.manifest())
    dates = mod.tag_dates(rows)
    ids = wearer_ids(folder/mod.S19A)
    nine,wide = warnings(folder/mod.S19A)
    assert all(r['focal']==1 for r in rows if r['line'] in wide.union(nine))
    d,w,events,flags = panel(mod,rows,dates,ids)
    assert (d,w)==(D,W) and [e['tag'] for e in events]==tags
    for label,warning in [('late',set(nine)),('broad',wide)]:
        print('flags',label,'targets',sum(e['target'] in warning for e in events),
              'origins',sum(e['line'] in warning for e in events),
              'duplicates',len(flags & warning))
    jc.analyse(m,D,W,'baseline',True)
    base = score(m,D)
    day = dates['sw106a']
    subset = [r for r in rows if dates[r['tag']]==day]
    rest = [x for x in D if x[0]!=day]

    def changed(mask):
        return {row for k,row in enumerate(nine) if mask & (1<<k)}

    ratios,starts,exposed = [],[],[]
    for mask in range(512):
        part = panel(mod,subset,dates,ids,other=changed(mask))[0]
        if not mask:
            assert part==[x for x in D if x[0]==day]
        current = rest+part
        ratios.append(score(m,current))
        starts.append(len(current))
        exposed.append(sum(x[2][0] for x in current))
    assert abs(ratios[0]-base)<1e-9
    lo,hi = int(np.argmin(ratios)),int(np.argmax(ratios))
    change = np.abs(np.array(ratios)/base-1)
    print('assignments',len(ratios),'starts',min(starts),max(starts),
          'exposed',min(exposed),max(exposed))
    print('assignments low mask',lo,'HR %.8f' % ratios[lo],'high mask',hi,
          'HR %.8f' % ratios[hi],'max relative change %.8f' % max(change))
    print('assignments below one',sum(x<1 for x in ratios),
          'at least 5 percent',sum(change>=.05),
          'all above one',min(ratios)>1,'all within 5 percent',max(change)<.05)
    # For the selected masks also verify the optimization against full reconstruction.
    for mask in dict.fromkeys([lo,hi,511]):
        d,w,_,_ = panel(mod,rows,dates,ids,other=changed(mask))
        assert abs(score(m,d)-ratios[mask])<1e-9
        jc.analyse(m,d,w,f'mask {mask}')
    for name,rr,extra,other in [
            ('censor nine',rows,set(nine),()),
            ('remove tag',[r for r in rows if r['tag']!='sw106a'],(),()),
            ('censor broad',rows,wide,()),
            ('reassign broad',rows,(),wide)]:
        d,w,_,_ = panel(mod,rr,dates,ids,extra=extra,other=other)
        jc.analyse(m,d,w,name)


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
