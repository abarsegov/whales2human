"""FL167. Change only the pre indicator on the eight S160W tag records."""
from collections import Counter,defaultdict
from pathlib import Path
from statistics import mean
import sys
from types import ModuleType
import warnings

import numpy as np
import rdata

sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit import blob,inputs,read,initial,FIELDS,INF


def checker(file,p):
    source = file.with_name('check.py')
    code = source.read_bytes().replace(b'\r\n',b'\n')
    assert blob(code)=='3fec78b87161ee0fd842c47f69a405e561c24461'
    q = ModuleType('check')
    q.__file__ = str(source)
    sys.modules['score'] = p
    exec(compile(code,'check.py','exec'),q.__dict__)
    q.verify_cutoff()
    return q


def masks(root,tables,groups):
    data = read(root,tables,groups)
    # Second pass through the unsorted file. Determine the earliest positive
    # and all eligible time keys without relying on runs or the loader index.
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        r = rdata.read_rda(root/'Supplementary_data.Rdata')
    cols = ['ind','datetime',*FIELDS]
    rows = r['mtab'][cols].itertuples(index=False,name=None)
    base = np.asarray(r['fitBool_baseline'],float).ravel()
    first = {name:INF for name in data}
    stamps = defaultdict(list)
    for values,keep in zip(rows,base,strict=True):
        name,time,*flags = values
        if name not in data or not np.isfinite(time):
            continue
        t = round(float(time)*1000)
        if any(float(v)>0 for v in flags):
            first[name] = min(first[name],t)
        if keep==1:
            stamps[name].append(t)
    other = {k:Counter(t for t in v if t<first[k]) for k,v in stamps.items()}
    variants = {n:dict(tables) for n in ('prefix','joint','baseline')}
    difference = 0
    for g,names in groups:
        if not g.startswith('2019'):
            continue
        limit = min(first[name] for name in names)
        for name in names:
            t,b,e,v = data[name]
            start,end = initial(t,b,e,v)
            pre = np.zeros(len(t),bool)
            pre[start:end] = True
            assert np.all(tables[name]['unique'][pre]) and b[pre].all() and e[pre].all()
            native = Counter(t[pre].tolist())
            difference += (native-other[name]).total()+(other[name]-native).total()
            both = pre&(t+60000<=limit)
            assert not np.any(tables[name]['base']&tables[name]['pre'])
            for n,m in [('prefix',pre),('joint',both),('baseline',b)]:
                variants[n][name] = dict(tables[name],pre=m)
    print('prefix vs independent baseline-before-first-positive row differences',difference)
    for n,tags in variants.items():
        print(n,'2019 tag bins',sum(int(tags[name]['pre'].sum()) for name in data))
    return variants


def verify(p,q,tables,groups):
    original = p.run(tables,groups)
    alternate = p.run(tables,groups,q.alternative_join,q.augmented_fit)
    summary = p.summarize(original)
    for n,(rows,flow) in original.items():
        alt,checkflow = alternate[n]
        assert checkflow==flow
        per = defaultdict(list)
        for x,z in zip(sorted(rows),sorted(alt),strict=True):
            assert x[:3]==z[:3] and max(abs(a-b) for a,b in zip(x[3:],z[3:]))<1e-8
            _,g,_,y,base,add = z
            per[g].append(abs(y-base)-abs(y-add))
        assert abs(mean(map(mean,per.values()))-summary[n]['gain'])<1e-8
    main = summary['primary']
    past,future = summary['past_common'],summary['future_common']
    enough = min(v['supported_dates'] for v in [main,past,future])>=4
    yes = (main['gain']>=1 and main['positive_dates']>=4 and min(main['omissions'].values())>0
           and min(summary[x]['gain'] for x in ('omit','minus','plus'))>0
           and past['gain']>future['gain'])
    assert (summary['verdict']=='INCONCLUSIVE')==(not enough)
    assert (summary['verdict']=='EXPLORATORY CANDIDATE')==(enough and yes)
    return summary,{row[0]:row[1:4] for row in original['primary'][0]}


def fmt(xs):
    return ' '.join('%.7f'%x for x in xs)


def show(name,summary):
    main = summary['primary']
    print(name,summary['verdict'],'n marked zero,history,cue,gain and residual contrast')
    for g,v in main['dates'].items():
        zero,b,c = v['mae']
        contrast = 'na' if v['contrast'] is None else '%.7f'%v['contrast']
        print(g,v['n'],v['marked'],fmt([zero,b,c,b-c]),contrast)
    print('condition n supported positive zero history cue gain')
    for panel in ['primary','omit','minus','plus','past_common','future_common']:
        u = summary[panel]
        print(panel,u['n'],u['supported_dates'],u['positive_dates'],fmt([*u['mae'],u['gain']]))
    omit = main['omissions'].values()
    print('marked primary',sum(v['marked'] for v in main['dates'].values()),
          'omission min max and mean residual contrast',fmt([min(omit),max(omit),main['contrast']]))


def main(file,root):
    p,tables,groups = inputs(file,root)
    q = checker(file,p)
    variants = masks(root,tables,groups)
    prior,_ = p.cases(tables,groups)
    old = {r.key:(r.group,r.mark,r.target) for r in prior}
    keys = {}
    for name,records in variants.items():
        summary,items = verify(p,q,records,groups)
        show(name,summary)
        assert old=={k:v for k,v in items.items() if not v[0].startswith('2019')}
        keys[name] = set(items)
    assert keys['joint']<=keys['prefix']<=keys['baseline']
    print('primary keys added vs published',len(keys['prefix']-set(old)),
          'lost by joint cutoff',len(keys['prefix']-keys['joint']),
          'extra broad',len(keys['baseline']-keys['prefix']))
    print('all original outcomes unchanged, independent joins and solver agree on 18 comparisons')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
