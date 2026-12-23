"""GP-03. python -IB gap_enrichment.py CU_INPUTS MAY_INPUTS"""
from collections import Counter,defaultdict
from dataclasses import dataclass
from itertools import pairwise
from pathlib import Path
import csv
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from gap_direction import ct,clock,H
from common_cutoff import sc,edge,BIG

wj = sc.wj


@dataclass
class Gap:
    e: int
    t: int
    other: list


def select(e,t,others,unit):
    # Only rows able to contribute in the two evaluation windows.
    near = [p for p in others if e-unit<=p[0]<=e+30*unit or t-30*unit<=p[-1]<=t+unit]
    return Gap(e,t,near)


def may(folder):
    data = {k:(n,rows) for k,n,rows in ct.recordings(folder)}
    common = sorted(set(clock(data,False))&set(clock(data,True)))
    assert len(common)==127
    out = defaultdict(list)
    for key,a,b in common:
        _,rows = data[key]
        index = {r.line:r for r in rows}
        others = [list(map(int,r.marks)) for r in rows if not r.wearer]
        out[key].append(select(index[a].end,index[b].start,others,H))
    return out


def dominica(folder):
    rows,dates,bad = sc.load(folder)
    u = wj.U
    with wj.checked(folder,'deployments.csv',{'deployments.csv':edge.WEAR}).open() as f:
        bounds = {'sw'+r['tag'][-4:]:((int(r['on_whale_s'])+90)*u,
                                      (int(r['off_whale_s'])-30)*u)
                  for r in csv.DictReader(f)}
    groups,out = defaultdict(list),defaultdict(list)
    count = Counter()
    for r in rows:
        groups[r['tag']].append(r)
    for tag,group in sorted(groups.items()):
        if tag in edge.SKIP:
            count['skip_tags'] += 1
            continue
        lo,hi = bounds[tag]
        flagged = [(r['start'],r['last']+(0 if r['complete'] else wj.BLOCK))
                   for r in group if r['line'] in bad or r['focal'] is None or not r['complete']]
        others = [r['clicks'] for r in group if r['focal']==0 and r['complete'] and r['line'] not in bad]
        for first,last,cluster in wj.clusters(group):
            for a,b in pairwise(r for r in cluster if r['focal']==1):
                count['consecutive'] += 1
                if any(not p['complete'] or p['line'] in bad for p in [a,b]):
                    count['flank'] += 1
                    continue
                e,t = a['end'],b['start']
                if t-e<=3*u//10:
                    count['short'] += 1
                    continue
                if e+30*u>last or t-30*u<first:
                    count['cluster'] += 1
                    continue
                if min(e-u,t-30*u)<lo or max(e+30*u,t+u)>hi:
                    count['wear'] += 1
                    continue
                if any((x<=e+30*u and y>=e-u) or (x<=t+u and y>=t-30*u) for x,y in flagged):
                    count['blocked'] += 1
                    continue
                assert dates[tag]
                count['keep'] += 1
                out[tag].append(select(e,t,others,u))
    assert count['consecutive']==sum(count[k] for k in ['flank','short','cluster','wear','blocked','keep'])
    print('screen S19A rows tags',len(rows),len(groups),dict(count))
    return out,dates


def windows(g,unit):
    # Open left and closed right has the same integral as half-open.
    out = [[],[],[],[]]
    for p in g.other:
        out[2].append((p[0]-g.e,p[0]-g.e+unit))
        out[3].append((g.t-p[-1],g.t-p[-1]+unit))
        if len(p)>1:
            out[0].append((p[1]-g.e,p[0]-g.e+unit))
            out[1].append((g.t-p[-2],g.t-p[-1]+unit))
    return out


def union(spans,lo,hi):
    done = lo
    for a,b in sorted(spans):
        a,b = max(a,done),min(b,hi)
        if b>a:
            yield a,b
            done = b


def changes(gaps,unit):
    edges = defaultdict(lambda:np.zeros(10,dtype=int))
    def add(l,r,j):
        if r>l:
            edges[l][j] += 1
            edges[r][j] -= 1
    step = 3*unit//10
    for g in gaps:
        d = g.t-g.e
        start,stop = step,min(d,99*step)
        hit = max(start,d-step)
        add(start,stop,0)
        add(hit,stop,1)
        for j,spans in enumerate(windows(g,unit)):
            for l,r in union(spans,start,stop):
                add(l,r,j+2)
                add(max(hit,l),r,j+6)
    return edges


def at_midpoint(gaps,unit,x2):
    # Evaluate on original sample positions using doubled time, including
    # within segments only one tick long.
    step = 3*unit//10
    result = np.zeros(10,int)
    for g in gaps:
        d = g.t-g.e
        if not 2*step<=x2<min(2*d,198*step):
            continue
        f,r = 2*g.e+x2,2*g.t-x2
        hit = x2+2*step>=2*d
        flags = np.array([
            any(len(p)>1 and 2*p[0]>=f-2*unit and 2*p[1]<f for p in g.other),
            any(len(p)>1 and 2*p[-1]<=r+2*unit and 2*p[-2]>r for p in g.other),
            any(f-2*unit<=2*p[0]<f for p in g.other),
            any(r<2*p[-1]<=r+2*unit for p in g.other)],int)
        result[0] += 1
        result[1] += hit
        result[2:6] += flags
        if hit:
            result[6:] += flags
    return result


def integrate(gaps,unit):
    # Denominator, observed exposures and expected exposures in that order.
    area = np.zeros(9)
    edges = changes(gaps,unit)
    current = np.zeros(10,int)
    points = sorted(edges)
    checks = 0
    for i,(l,r) in enumerate(pairwise(points)):
        current += edges[l]
        if i%max(1,len(points)//13)==0:
            np.testing.assert_array_equal(current,at_midpoint(gaps,unit,l+r))
            checks += 1
        n,y = current[:2]
        assert n>=y>=0 and (current[2:6]<=n).all() and (current[6:]<=y).all()
        if n<2 or not y:
            continue
        dt = (r-l)/(3*unit//10)
        area[0] += dt*y
        area[1:5] += dt*current[6:]
        area[5:] += dt*(y/n)*current[2:6]
    assert np.all(current+edges[points[-1]]==0)
    return area,checks


def rates(area):
    if area[0]==0:
        return [float('nan')]*6
    qf,qr,pf,pr = (area[1:5]-area[5:])/area[0]
    return [qf,qr,qf-qr,pf,pr,pf-pr]


def report(name,area):
    print(name,'effective hits Qf Qr',*(f'{v:.4f}' for v in area[:3]),
          'excess Qf Qr diff Pf Pr diff',*(f'{v:+.7f}' for v in rates(area)))


def run(label,groups,dates,u):
    by_date = defaultdict(lambda:np.zeros(9))
    checked = 0
    for k,gaps in sorted(groups.items()):
        a,n = integrate(gaps,u)
        by_date[dates[k]] += a
        checked += n
    print('check',label,'strata dates gaps midpoint checks',
          len(groups),len(by_date),sum(map(len,groups.values())),checked)
    all_rows = sum(by_date.values())
    report('pooled '+label,all_rows)
    for day,v in sorted(by_date.items()):
        report('day '+label+' '+day,v)
    return by_date,all_rows


def main(folder,may_data):
    print('units',wj.U,H)
    s,days = dominica(folder)
    dom,total = run('S19A',s,days,wj.U)
    m = may(may_data)
    tags = defaultdict(list)
    for k,gaps in m.items():
        tags[k[:6]].extend(gaps)
    may_days,_ = run('May',tags,ct.DATES,H)
    run('clip',m,{k:ct.DATES[k[:6]] for k in m},H)
    eligible = {k:v for k,v in dom.items() if v[0]>=10}
    support = (total[0]>=150 and len(eligible)>=6 and len(may_days)==2
               and min(v[0] for v in may_days.values())>=20)
    wins = sum(rates(v)[2]>0 for v in eligible.values())
    deletion = [(rates(total-v)[2],d) for d,v in dom.items()]
    assert BIG in dom
    report('without '+BIG,total-dom[BIG])
    print('deletion range',*min(deletion),*max(deletion))
    gates = (rates(total)[2]>=.02 and min(deletion)[0]>0 and 3*wins>=2*len(eligible)
             and all(rates(v)[2]>0 for v in may_days.values()))
    print('decision S19A days positive, eligible',wins,len(eligible),
          'coverage',bool(support),'contrast criteria',bool(gates))


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
