"""S64. Descriptive post-lock breakdown. Never changes a prediction."""
from pathlib import Path
from collections import Counter
import sys,hashlib,json,csv
import numpy as np
ROOT=Path(__file__).resolve().parent
ARMS='HJDKBT'
SUBSETS=('X','Bits','Sat')
CASES=(*SUBSETS,'Rank','Flat','Noise')
SHIFTS=(0,34,6966,7000)
FAC={'short':[(0,1),(2,3)],'long':[(0,2),(1,3)],'diagonal':[(0,3)]}


def rows(name):
    path=ROOT/('s64-'+name+'.csv')
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def gap(p):
    x=np.sort(np.asarray(p['axis']))
    if len(x)<10 or np.ptp(x)<=1e-10:
        assert not p['call']
        return None
    j=int(np.argmax(np.diff(x)))+1
    f=float((x[j]-x[j-1])/np.ptp(x))
    spread=1-sum(np.sum((u-u.mean())**2) for u in (x[:j],x[j:]))/np.sum((x-x.mean())**2)
    assert p['call']==int(4*min(j,len(x)-j)>=len(x) and f>=.25 and spread>=.75)
    return f


def median(x):
    return float(np.median(x)) if x else None


def describe(data):
    return dict(median=median(data),q90=float(np.quantile(data,.90)) if data else None,
                mean=float(np.mean(data)) if data else None,n=len(data))


def main():
    def digest(n):
        return hashlib.sha256((ROOT/n).read_bytes()).hexdigest()
    ledger=json.loads((ROOT/'s64-ledger.json').read_text())
    lock=json.loads((ROOT/'s64-locked.json').read_text())
    assert lock['predictions']==digest('s64-predictions.json')
    assert ledger['lock']==digest('s64-locked.json')
    assert all(digest(k)==v for k,v in ledger['files'].items())
    p={(x['row'],x['arm']):x for x in json.loads((ROOT/'s64-predictions.json').read_text())}
    rec={(r['arm'],int(r['draw']),r['case'],int(r['receiver']),int(r['shift'])):r for r in rows('records')}
    groups=rows('groups')
    scenes=rows('scenes')
    result={}
    assert len(rec)==len(p)==6912
    for a in ARMS:
        summary={}
        case_stats={}
        arm_rows=[q for q in groups if q['arm']==a]
        draw_rows=[q for q in scenes if q['arm']==a]
        for c in CASES:
            t=[x for x in arm_rows if x['case']==c]
            assert len(t)==48
            counts={k:sum(int(x[k]) for x in t) for k in
                    ('short','long','diagonal','other','constant','isolated','short_only','long_only','checker')}
            for k in ('short','long','diagonal'):
                counts[k+'_draws']=len({x['draw'] for x in t if int(x[k])})
            counts['any_draws']=len({x['draw'] for x in t if not int(x['constant'])})
            counts['incomplete_draws']=len({x['draw'] for x in t if not int(x['complete'])})
            assert counts['short']-counts['long']==2*(counts['short_only']-counts['long_only'])
            assert sum(counts[k] for k in ('constant','isolated','short_only','long_only','checker'))==48
            case_stats[c]=counts
        for name,edges in FAC.items():
            pairs=Counter()
            shift_errors=[]
            differences=[]
            for d in range(24):
                for c in SUBSETS:
                    for r in (0,1):
                        track=[rec[a,d,c,r,s] for s in SHIFTS]
                        responses=[p[int(x['row']),a] for x in track]
                        values=[gap(x) for x in responses]
                        for i,j in edges:
                            x,y=responses[i],responses[j]
                            pairs['n']+=1
                            changed=x['call']!=y['call']
                            pairs['changed']+=int(changed)
                            if int(track[i]['complete']) and int(track[j]['complete']):
                                pairs['complete']+=1
                                delta=np.abs(np.subtract(x['times'],y['times']))/(16*88200)
                                shift_errors.append(float(np.median(delta)))
                                pairs['equal_times']+=int(not np.any(delta))
                                pairs['equal_times_flip']+=int(changed and not np.any(delta))
                                if values[i] is not None and values[j] is not None:
                                    differences.append(abs(values[i]-values[j]))
                                    if changed:
                                        pairs['complete_flip']+=1
                                        pairs['crossing']+=int(min(values[i],values[j])<.25<=max(values[i],values[j]))
            assert pairs['changed']==sum(case_stats[k][name] for k in SUBSETS)
            summary[name]=dict(edges=pairs,median_event_change_ms=describe(shift_errors),
                               abs_gap_change=describe(differences))
        geometry={k:describe([float(t['drift_'+k]) for t in draw_rows if int(t['valid'])])
                  for k in ('short','long')}
        # Primary full draw success or failure is never replaced by a valid subset.
        pairwise=sum(float(t['drift_short'])>float(t['drift_long']) for t in draw_rows if int(t['valid']))
        result[a]=dict(cases=case_stats,primary=summary,drift=geometry,short_larger=pairwise)
    path=ROOT/'s64-details.json'
    if sys.argv[1:]==['--check']:
        assert json.loads(path.read_text())==result
    else:
        assert not sys.argv[1:]
        with path.open('x') as f:
            json.dump(result,f,indent=2,allow_nan=False)
    print('PASS descriptive case, gap, time and drift counts for six methods')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    main()
