"""Descriptive accounting of S63. This program cannot change a decision."""
from pathlib import Path
import csv,json,sys,statistics
from collections import Counter
ROOT=Path(__file__).resolve().parent
CASES=('rank','swap','sat','move','flat','noise')
ARMS='HDBT'


def table(name):
    with (ROOT/('s63-'+name+'.csv')).open(newline='') as f:
        return list(csv.DictReader(f))


def main():
    rec=table('records')
    lookup={(int(q['draw']),q['arm'],q['case'].lower(),q['view']):q for q in rec}
    assert len(rec)==len(lookup)==3072
    counts={a:Counter() for a in ARMS}
    controls={a:{k:Counter() for k in CASES} for a in ARMS}
    for row in table('scenes'):
        a=row['arm']
        c=counts[a]
        old,new=int(row['base_recovery']),int(row['new_recovery'])
        c['recovered']+=old
        c['strict']+=int(row['base_strict'])
        c['kept']+=int(row['new_strict'])
        c['lost']+=old-new
        eligible=old
        unanimous=old
        for k in CASES:
            t=controls[a][k]
            items=[lookup[int(row['draw']),a,k,v] for v in 'ABEF']
            n=sum(int(q['raw']) for q in items)
            ready=all(int(q['ready']) for q in items)
            veto=all(int(q['veto']) for q in items)
            assert ready==int(row['ready_'+k]) and veto==int(row['veto_'+k])
            assert (not ready or n==4) and (not veto or ready)
            assert (not n)==int(row['base_'+k])
            assert (not n or veto)==int(row['new_'+k])
            t['any']+=int(n>0)
            t['partial']+=int(0<n<4)
            t['unaligned']+=int(n==4 and not ready)
            t['eligible']+=int(ready)
            t['removed']+=int(veto)
            if n and not ready:
                eligible=0
            if 0<n<4:
                unanimous=0
        # An oracle can spare all positive calls and veto every eligible negative.
        # This is only an upper bound, not an implementable rule.
        assert int(row['new_strict'])<=eligible<=unanimous<=old
        assert int(row['base_strict'])<=eligible
        c['ceiling']+=eligible
        c['unanimity_only']+=unanimous
        c['missed_positive']+=1-old
        c['mixed_calls']+=old-unanimous
        c['alignment']+=unanimous-eligible
        c['available_but_missed']+=eligible-int(row['new_strict'])
    for a,c in counts.items():
        assert sum(c[k] for k in ('missed_positive','mixed_calls','alignment','available_but_missed','kept'))==24
        for t in controls[a].values():
            assert t['any']==t['partial']+t['unaligned']+t['eligible']
    tests=table('tests')
    margins=table('margins')
    data={}
    for g in ('Rank','Sat'):
        data[g]={}
        for a in (*ARMS,'Z'):
            group=[x for x in tests if x['arm']==a and x['pair']==g]
            matched=[x for x in group if int(x['complete'])]
            assert len(group)==24 and all(float(x['min_full'])==-2 for x in group if not int(x['complete']))
            q={'complete':len(matched)}
            data[g][a]=q
            draws={x['draw'] for x in matched}
            rows=[x for x in margins if x['pair']==g and x['arm']==a and x['draw'] in draws]
            assert len(rows)==len(matched)*(2 if a=='Z' else 8)
            for x in rows:
                assert abs(float(x['full'])-float(x['first'])-float(x['residual']))<1e-10
            for k in ('full','first','residual'):
                values=[float(x['min_'+k]) for x in matched]
                q[k]=dict(above_zero=sum(t>0 for t in values),
                          passed=sum(t>=.1 for t in values),
                          worst_median=statistics.median(values) if values else None,
                          mean=sum(float(x[k]) for x in rows)/len(rows) if rows else None)
            q['full_only']=sum(int(x['full']) and not int(x['first']) for x in matched)
            q['first_only']=sum(int(x['first']) and not int(x['full']) for x in matched)
    result=dict(ceiling=counts,controls=controls,geometry=data)
    path=ROOT/'s63-accounting.json'
    if sys.argv[1:]==['--check']:
        assert json.loads(path.read_text())==result
    else:
        assert not sys.argv[1:]
        with path.open('x') as f:
            json.dump(result,f,indent=2,allow_nan=False)
    print('PASS bounds for four paired-view rules and descriptive margin accounting')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    main()
