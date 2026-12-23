"""PF-11. Run from this folder with same arguments as photo_depth.py."""
from pathlib import Path
from collections import defaultdict,Counter
from runpy import run_path

state = run_path(str(Path(__file__).with_name('photo_order.py')),run_name='__main__')
events,ex,missing,conflict,score,base,joint = [state[n] for n in ('events','excluded','missing','conflict','score','scored','joint')]

def recompute(label,links):
    knife = defaultdict(Counter)
    pairdays = defaultdict(lambda:defaultdict(int))
    for a,b in links:
        day,x,t = a
        y,u = b[1:]
        if '5562' in (x,y):
            knife[day][(x=='5562')==(t<u)] += 1
        pairdays[x,y][day] += 1 if t<u else -1
    record = (sum(v[True] for v in knife.values()),sum(sum(v.values()) for v in knife.values()),len(knife),
              sum(v[True]>v[False] for v in knife.values()))
    credits = {}
    for a,b in links:
        days = pairdays[a[1],b[1]]
        if len(days)<2: continue
        net = sum(days.values())-days[a[0]]
        credits[a,b] = float((net>0)==(a[2]<b[2])) if net else .5
    lost,gain = base.keys()-credits.keys(),credits.keys()-base.keys()
    direct = sum(x not in links for x in lost)
    added = sum(x not in joint for x in gain)
    assert len(credits)==len(base)-len(lost)+len(gain)
    print(label,'Knife first/all/days/majority',record,'score',len(credits),round(100*sum(credits.values())/len(credits),1),
          'lost direct/indirect',direct,len(lost)-direct,'added new/eligible',added,len(gain)-added)
    if label=='base':
        assert record==(44,49,20,20) and credits==base
    return credits

recompute('base',joint)
for removed in (conflict,missing):
    groups = {(d,events[d,i,t][0]) for d,i,t in removed}
    print('exclude',len(removed))
    recompute('drop links',[(a,b) for a,b in joint if a not in removed and b not in removed])
    _,check,rebuild = score(events,ex,removed)
    assert recompute('rebuild',rebuild)==check
    recompute('drop clusters',[(a,b) for a,b in joint if (a[0],events[a][0]) not in groups])
