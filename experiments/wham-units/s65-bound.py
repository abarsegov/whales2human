"""Necessary constraints on a single gap cutoff, with disjoint counterexamples."""
from pathlib import Path
import csv,sys,json,hashlib
from fractions import Fraction
ROOT=Path(__file__).resolve().parent


def ratio(p):
    a=sorted(Fraction.from_float(u) for u in p['axis'])
    g=max(v-u for u,v in zip(a,a[1:]))/(a[-1]-a[0])
    assert p['call'] and g>=Fraction(1,4)
    return g


def main():
    fp=ROOT/'s65-predictions.json'
    rp=ROOT/'s65-records.csv'
    assert hashlib.sha256(fp.read_bytes()).hexdigest()==json.loads((ROOT/'s65-locked.json').read_text())['predictions']
    assert hashlib.sha256(rp.read_bytes()).hexdigest()==json.loads((ROOT/'s65-ledger.json').read_text())['files'][rp.name]
    ps={p['base']:p for p in json.loads(fp.read_text()) if p['arm']=='H' and p['mode']=='Half'}
    with rp.open(newline='') as f:
        records=[r for r in csv.DictReader(f) if r['arm']=='H' and r['mode']=='Half']
    assert len(records)==len(ps)==576
    retain={}
    reject={}
    for d in range(24):
        group=[r for r in records if int(r['draw'])==d]
        positive=[r for r in group if r['case'] in ('X','Bits')]
        assert len(positive)==8 and all(int(r['ok']) for r in positive)
        retain[d]=min(ratio(ps[int(r['base'])]) for r in positive)
        negative=[r for r in group if r['case']=='Sat' and int(r['call'])]
        if negative:
            reject[d]=max(ratio(ps[int(r['base'])]) for r in negative)
    # Keeping draw i requires cutoff <= retain[i].
    # Avoiding a known error on draw j requires cutoff > reject[j].
    single=[i for i in reject if reject[i]>=retain[i]]
    available=set(retain)-set(single)
    pairs=[]
    for i in sorted(available,key=retain.get):
        if i not in available:
            continue
        choices=[j for j in available if j!=i and j in reject and reject[j]>=retain[i]]
        if choices:
            j=max(choices,key=lambda t:(reject[t],-t))
            pairs.append([i,j])
            available.difference_update([i,j])
    used=single+[d for pair in pairs for d in pair]
    assert len(set(used))==len(used) and all(retain[i]<=reject[j] for i,j in pairs)
    out=dict(within=single,disjoint_pairs=pairs,upper_bound=24-len(single)-len(pairs))
    path=ROOT/'s65-bound.json'
    if sys.argv[1:]==['--check']:
        assert json.loads(path.read_text())==out
    else:
        assert not sys.argv[1:]
        with path.open('x') as f:
            json.dump(out,f,indent=2)
    print('PASS disjoint constraints, strict upper bound',out['upper_bound'])


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    main()
