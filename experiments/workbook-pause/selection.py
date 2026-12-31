"""FL177. Link availability versus within-date S01 selection. Do not score S19A successors."""
from collections import Counter,defaultdict
from decimal import Decimal as D
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from match import load,short,pair,usable,git,csvdata


def restrictions():
    pairs = csvdata(git('tools/coda-pairs.csv','e53c56648399f475e24362a5442157bb6596e90f'))
    linked = defaultdict(set)
    for r in pairs:
        linked[r['table']].update([int(r['line']),int(r['other_line'])])
    assert linked['dialogues'] and linked['S19A']
    ledger = csvdata(git('experiments/behaviour-labels/deployments.csv','ae798904cb481f66eba65af4ebf4f6c482e9cdde'))
    wear = {short(r['tag']):(D(r['on_whale_s']),D(r['off_whale_s'])) for r in ledger
            if r['on_whale_s'] and r['off_whale_s']}
    faults = csvdata(git('experiments/s19a-rows/rows.csv','7138223b62b4a8869ad4e5764afc3c8036bdc17a',
                         '78a081996c67239df27178f3bed317eab64bed8d'))
    return linked,wear,{int(r['line']) for r in faults}


def response(r):
    if r['next_role'] not in ('other','same') or not r['next_gap_s']:
        return None
    gap = D(r['next_gap_s'])
    if gap.is_finite() and D('.6')<=gap<=10:
        return ('short' if gap<D('2.5') else 'long',int(r['next_role']=='other'))
    return None


def located(tag,t,end,wear):
    return (tag in wear and tag not in ('sw133a','sw133b') and
            wear[tag][0]<=t<=end+10<wear[tag][1] and
            not (tag=='sw091a' and t<=6432<=end+10) and
            not (tag=='sw078c' and end+10>=16346))


def common(i,r,linked):
    flags = [k for k in ('single_click','duration_flag','view_risk','dual_credit') if r[k]=='1']
    if i in linked['dialogues']:
        flags.append('paired view S01')
    if response(r) is None:
        flags.append('outside pause bands or role unknown')
    return flags


def rosters(a,b,x,y,dates,roles,workbook,old):
    linked,wear,bad = restrictions()
    left,right = usable(a,x,False),usable(b,y,True)
    direct = pair(left,right,'strict')[0]
    assert direct==pair(left,right,'sensitivity')[0] and old.items()<=direct.items()
    neighborhoods = defaultdict(list)
    invalid = set()
    for j,r in enumerate(b,2):
        key = (y[j]['tag'],r['REC'].strip())
        try:
            t = D(r['TsTo'])
            if t.is_finite():
                neighborhoods[key].append(t)
            else:
                invalid.add(key)
        except ArithmeticError:
            invalid.add(key)
    def cross(i,j):
        r = b[j-2]
        tag = x[i]['tag']
        assert tag==y[j]['tag'] and a[i-2]['REC'].strip()==r['REC'].strip()
        n,t = int(r['nClicks']),D(r['TsTo'])
        flags = common(i,x[i],linked)
        key = (tag,r['REC'].strip())
        if not key[1] or key in invalid or sum(abs(u-t)<=D('.010') for u in neighborhoods[key])!=1:
            flags.append('REC or tie')
        if D(r['Focal'])!=1 or not r['Whale'].strip():
            flags.append('role')
        g = [D(r['ICI'+str(k)] or 0) for k in range(1,41)]
        dt = sum(g[:n-1])
        if (not 2<=n<=41 or any(not v.is_finite() or v<D('.001') for v in g[:n-1])
                or any(v!=0 for v in g[n-1:]) or not r['Duration']
                or not D(r['Duration']).is_finite() or abs(D(r['Duration'])-dt)>D('.001')):
            flags.append('retag vector or duration')
        if j in bad:
            flags.append('retag fault list')
        if j in linked['S19A']:
            flags.append('paired view S19A')
        if x[i]['retag_risk']=='1' or y[j]['dual_credit']=='1' or y[j]['view_risk']=='1':
            flags.append('retag view or dual')
        if not located(tag,t,t+dt,wear):
            flags.append('wear or time')
        return flags
    extra = set(direct)-set(old)
    assert len(extra)==1
    for i in extra:
        print('additional link fails',cross(i,direct[i]) or 'none')
    original = {i for i,j in old.items() if not cross(i,j)}
    expanded = {i for i,j in direct.items() if not cross(i,j)}
    print('crosswalk eligible old/direct',len(original),len(expanded),'sets identical',original==expanded)
    for i in expanded-original:
        print('eligible addition',dates[x[i]['tag']],*response(x[i]))
    # This row screen uses no retag information.
    eligible = {}
    for i in sorted(roles):
        if common(i,x[i],linked):
            continue
        r = a[i-2]
        tag = x[i]['tag']
        n = int(D(r['nClicks']))
        if not 2<=n<=29:
            continue
        gaps = [D(r[f'ICI{k}'] or 0) for k in range(1,n)]
        if any(not v.is_finite() or v<=0 for v in gaps):
            continue
        t = D(r['TsTo'])
        if not t.is_finite() or not located(tag,t,t+sum(gaps),wear):
            continue
        eligible[i] = (tag,dates[tag],*response(x[i]),i in workbook)
    return eligible


def fmt(v):
    return f'{float(100*v):+.5f}'


def contrast(rows,days):
    if not days:
        return None
    by = defaultdict(list)
    for day,band,y in rows:
        by[day,band].append(y)
    def rate(day,b):
        arr = by[day,b]
        return F(sum(arr),len(arr))
    diff = sum(rate(day,'short')-rate(day,'long') for day in days)/len(days)
    n = Counter((day,band) for day,band,y in rows)
    assert diff==sum(F(y if band=='short' else -y,len(days)*n[day,band])
                     for day,band,y in rows if day in days)
    return diff


def run(name,eligible):
    source = [(('090+091' if name=='pooled' and tag[2:5] in ('090','091') else d),band,y,key)
              for tag,d,band,y,key in eligible.values() if name!='no061b' or tag!='sw061b']
    data = [[(d,b,y) for d,b,y,w in source if w or not limited] for limited in (False,True)]
    supported = [{d for d,b,y in rows if b=='short'}&{d for d,b,y in rows if b=='long'} for rows in data]
    common_days = supported[0]&supported[1]
    def value(v):
        return fmt(v) if v is not None else 'unscored'
    for label,rows,ds in zip(('all','key'),data,supported):
        print(name,label,len(rows),'bands',*(sum(b==band for d,b,y in rows) for band in ('short','long')),
              'dates',len(ds),'contrast_pp',value(contrast(rows,ds)))
    print('lost dates',sorted(supported[0]-common_days))
    if not common_days:
        return None
    def delta(days):
        return contrast(data[1],days)-contrast(data[0],days)
    support = [sum(b==band and d in common_days for d,b,y in data[1]) for band in ('short','long')]
    print(name,'common',len(common_days),'selected n',*support,
          'all / key / key minus all pp',*(fmt(contrast(r,common_days)) for r in data),fmt(delta(common_days)))
    if len(common_days)<2:
        return None
    omissions = []
    for day in sorted(common_days):
        omissions.append(delta(common_days-{day}))
        if name=='primary':
            counts = [sum(d==day and b==band for d,b,y in r) for r in data for band in ('short','long')]
            print(day,*counts,'change / without date pp',fmt(delta({day})),fmt(omissions[-1]))
    print(name,'omission range pp',fmt(min(omissions)),fmt(max(omissions)))
    return (delta(common_days),omissions,len(common_days)>=5 and min(support)>=20)


def main(*args):
    data = rosters(*load(*args))
    tests = [run(k,data) for k in ('primary','pooled','no061b')]
    if any(t is None or not t[2] for t in tests):
        print('under-supported')
    else:
        results = [t[0] for t in tests]+tests[0][1]
        print('stable five-point shift',min(results)>=F(1,20) or max(results)<=-F(1,20))
    print('signed-weight and date calculations agree')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
