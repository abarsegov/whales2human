"""Post-decision description. Split the strict result by view without selecting any view."""
from pathlib import Path
import csv,hashlib,json
ROOT=Path(__file__).resolve().parent
ledger=json.loads((ROOT/'s56-ledger.json').read_text())
def rows(name):
    p=ROOT/('s56-'+name+'.csv')
    assert hashlib.sha256(p.read_bytes()).hexdigest()==ledger['files'][p.name]
    with p.open(newline='') as f:
        return [r for r in csv.DictReader(f) if r['rule']=='Fractional']
s=rows('scores')
dr=rows('draws')
assert len(s)==1728 and len(dr)==48
exact={int(q['draw']) for q in rows('exact') if q['strict']=='1'}
out={}
for a in ('H','A'):
    good=[]
    for v in ('A','B','E','F'):
        passed=set()
        for d in range(24):
            g={q['case']:q for q in s if q['view']==v and q['arm']==a and int(q['draw'])==d}
            assert len(g)==9
            if (all(g[k]['recovered']=='1' for k in ('Binary','PhaseBits')) and
                all(g[k]['call']=='0' for k in ('Uniform','Oscillator','OnGrid','Shuffle','Noise'))):
                passed.add(d)
        good.append(passed)
    joint=set.intersection(*good)
    assert joint=={int(q['draw']) for q in dr if q['arm']==a and q['strict']=='1'}
    out[a]=dict(views=list(map(len,good)),joint=len(joint),shared=len(exact&joint),
                only_exact=len(exact-joint),only_observed=len(joint-exact))
print(json.dumps(out))
