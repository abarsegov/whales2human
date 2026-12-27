"""S60. Reconcile locked decisions, group summaries and stop criteria."""
from collections import Counter,defaultdict
from pathlib import Path
import csv,hashlib,json,sys
ROOT=Path(__file__).resolve().parent


def load(name):
    return (ROOT/('s60-'+name)).read_bytes()


def csvrows(name):
    return list(csv.DictReader(load(name+'.csv').decode().splitlines()))


def main():
    ledger=json.loads(load('ledger.json'))
    for name,h in ledger['files'].items():
        assert hashlib.sha256(load(name)).hexdigest()==h
    assert ledger['lock']==hashlib.sha256(load('locked.json')).hexdigest()
    out=json.loads(load('results.json'))
    records=csvrows('records')
    sums=csvrows('summary')
    draws=csvrows('draws')
    assert (len(records),len(sums),len(draws))==(6656,13,512)
    assert {q['case'] for q in sums}==set(out['cases'])
    assert set(int(q['draw']) for q in draws)==set(range(512))
    predictions={z['row']:z for z in map(json.loads,load('predictions.jsonl').splitlines())}
    assert set(predictions)==set(range(6656))
    groups=defaultdict(dict)
    for r in records:
        p=predictions[int(r['row'])]
        assert all(p[k]==int(r[k]) for k in ('call','gate','period','flat'))
        assert p['score']==float(r['score'])
        groups[r['draw']][r['case']]=r
    assert len(groups)==512 and all(len(g)==13 for g in groups.values())
    witnesses=0
    waves=('Oscillator','OnGrid','Osc8','Grid8','Osc16','Grid16')
    for q in sums:
        c=q['case']
        rr=[g[c] for g in groups.values()]
        t=out['cases'][c]
        for key in ('call','gate','ok','gok'):
            if key in t:
                assert sum(int(u[key]) for u in rr)==t[key]==int(q[key])
        for k in ('r0','r16','r48','r96'):
            if k not in t:
                assert set(w[k] for w in rr)=={'na'}
                continue
            counts=Counter(w[k] for w in rr)
            assert sum(counts.values())==512
            witnesses+=counts['yes']
            for z in ('yes','no','edge'):
                assert counts[z]==t[k][z]==int(q[k+'_'+z])
        if c in waves:
            for k in ('call','gate'):
                for z in ('yes','no','edge'):
                    value=sum(int(r[k]) for r in rr if r['r0']==z)
                    assert value==t[k+'_support'][z]==int(q[k+'_support_'+z])
    assert witnesses==out['witnesses']
    total=Counter()
    for row in draws:
        g=groups[row['draw']]
        for label,key in [('raw','ok'),('restricted','gok')]:
            errors={k for k,x in g.items() if int(x[key])==0}
            extra=set(waves[2:])
            base=errors-extra-{'Ambiguous'}
            assert int(row[label+'_base'])==int(not base)
            assert int(row[label+'_stress'])==int(not (errors-{'Ambiguous'}))
            assert int(row[label+'_safe'])==int('Ambiguous' not in errors)
        a,b=g['Oscillator'],g['Permuted']
        assert int(row['paired'])==int(a['period']==b['period']=='1' and float(a['score'])-float(b['score'])>=.10)
        assert int(row['lost'])==sum(g[c]['ok']=='1' and g[c]['gok']=='0' for c in ('Binary','PhaseBits'))
        total.update({k:int(v) for k,v in row.items() if k!='draw'})
    assert dict(total)==out['totals']
    passed=(min(total['restricted_base'],total['restricted_stress'],total['paired'])>=427 and
            total['restricted_safe']==512 and not total['lost'] and
            max(out['cases'][k]['gate'] for k in waves)<=25)
    assert passed==out['advance']==all(out['limits'].values())
    print('PASS linked summaries, 512 decisions and stop rule, witnesses',witnesses)


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    main()
