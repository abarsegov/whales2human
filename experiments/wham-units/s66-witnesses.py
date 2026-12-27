"""S66 post-lock checks. Summarize the sign of the recorded minimum and certify threshold conflicts."""
import csv,hashlib,json,time,sys
from pathlib import Path
from statistics import median
ROOT=Path(__file__).resolve().parent


def read(name,ledger):
    path=ROOT/f's66-{name}.csv'
    assert hashlib.sha256(path.read_bytes()).hexdigest()==ledger['files'][path.name]
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def main(check):
    start=time.process_time()
    ledger=json.loads((ROOT/'s66-ledger.json').read_text())
    assert hashlib.sha256((ROOT/'s66-locked.json').read_bytes()).hexdigest()==ledger['lock']
    groups={}
    for r in read('tests',ledger):
        k=r['pair']+'_'+r['arm']+'_'+r['mode']
        groups.setdefault(k,[]).append(r)
    stats={}
    assert len(groups)==26
    for k,group in groups.items():
        assert len({int(r['draw']) for r in group})==len(group)==24
        v=[float(r['margin']) for r in group if int(r['complete'])]
        assert sum(int(r['success']) for r in group)==sum(x>=.10 for x in v)
        stats[k]=dict(complete=len(v),positive_minimum=sum(x>0 for x in v),
                      median_minimum=median(v) if v else None,registered=sum(x>=.10 for x in v))
    def primary(data):
        return [row for row in data if row['arm']=='H' and row['mode']=='Half']
    scenes={int(r['draw']):r for r in primary(read('scenes',ledger))}
    rows=primary(read('records',ledger))
    assert len(rows)==864 and len(scenes)==24
    good=[x for x in rows if x['case'] in ('X','Bits','Scatter')
          and int(scenes[int(x['draw'])]['raw_'+x['case'].lower()]) and int(x['edge_valid'])]
    assert all(int(x['ok']) and int(x['call']) for x in good)
    # For each candidate negative, exhibit a protected positive at least as high.
    # The same inclusive threshold cannot suppress one and retain the other.
    def conflict(x):
        if not int(x['ready']):
            return dict(incompatible=int(x['base']))
        if not int(x['call']):
            return None
        if not int(x['edge_valid']):
            return dict(irreversible=int(x['base']))
        for other in good:
            if float(other['score'])>=float(x['score']):
                return dict(negative=int(x['base']),positive=int(other['base']))
        return None
    audit=[]
    for d in sorted(scenes):
        sat=[x for x in rows if int(x['draw'])==d and x['case']=='Sat']
        assert len(sat)==4
        reasons=[w for x in sat if (w:=conflict(x))]
        remaining=[x for x in rows if int(x['draw'])==d and x['case'] in ('Rank','Swap','Flat','Noise')]
        assert len(remaining)==16
        fixed=[w for x in remaining if (w:=conflict(x))]
        audit.append(dict(draw=d,sat_witnesses=reasons,other_witnesses=fixed,
                          original_recovery=int(scenes[d]['raw_recovery']),
                          retained_false_sat=int(any(int(x['kept']) for x in sat)),
                          incompatible_sat=int(any(not int(x['ready']) for x in sat))))
    sat=sum(not a['sat_witnesses'] for a in audit)
    strict=sum(a['original_recovery'] and not a['sat_witnesses'] and not a['other_witnesses'] for a in audit)
    detail=json.loads((ROOT/'s66-details.json').read_text())['H']['Half']['no_loss']
    assert (len(good),sat,strict)==(detail['positive_calls_protected_with_score'],
                                     detail['sat_bound'],detail['strict_bound'])
    summary=dict(margins=stats,strict_bound=strict,sat_bound=sat,
                 false_sat=sum(a['retained_false_sat'] for a in audit),
                 incompatible_sat=sum(a['incompatible_sat'] for a in audit),draws=audit)
    path=ROOT/'s66-witnesses.json'
    if check:
        assert json.loads(path.read_text())==summary
    else:
        with path.open('x') as f:
            json.dump(summary,f,indent=2,allow_nan=False)
    print('PASS S66 minimum signs and threshold witnesses, CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Require assertions and optional --check')
    main(bool(sys.argv[1:]))
