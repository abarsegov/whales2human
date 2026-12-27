"""Supplementary S54 identifiability illustration and descriptive overlap counts.
No waveform generation, encoder, alternate scoring rule or updates to decisions.
"""
from pathlib import Path
from collections import Counter
import csv,math,json,hashlib
ROOT=Path(__file__).resolve().parent


def alias():
    # This is a mathematical example with a steeper continuous law than S54.
    # Each native 450 ms span contains 7200 samples.
    phase=[math.pi/14+2*math.pi*3*j/14 for j in range(14)]
    smooth=[math.tanh(32*math.sin(p)) for p in phase]
    labels=[int(math.sin(p)>0) for p in phase]
    assert sum(labels)==7
    rms=math.sqrt(math.fsum(x*x for x in smooth)/14)
    lower=math.tanh(32*math.sin(math.pi/14))
    assert min(map(abs,smooth))>=lower-1e-14 and lower>.999998
    bound=1008*(1/lower-1)
    assert bound<.003
    a=[2592+2016*k for k in labels]
    b=[3600+1008*x/rms for x in smooth]
    err=max(abs(k-v) for k,v in zip(a,b))
    assert err<=bound+1e-10 and a==[round(v) for v in b]
    print('PASS equal sample indices for 14 spans. Bound and observed error',bound,err)


def overlap():
    ledger=json.loads((ROOT/'s54-ledger.json').read_text())
    def rows(name):
        p=ROOT/('s54-'+name+'.csv')
        assert hashlib.sha256(p.read_bytes()).hexdigest()==ledger['files'][p.name]
        with p.open() as f:
            return list(csv.DictReader(f))
    exact={int(q['draw']) for q in rows('oracle') if q['case']=='Saturated' and int(q['call'])}
    scores=rows('scores')
    for arm in ('H','A'):
        per=Counter(int(q['draw']) for q in scores
                    if q['arm']==arm and q['case']=='Saturated' and int(q['call']))
        false={int(w['draw']) for w in rows('draws') if w['arm']==arm and not int(w['saturated'])}
        assert false==set(per)
        hist=[sum(per[i]==n for i in range(24)) for n in range(5)]
        print(arm,'scenes by 0..4 calling views',hist,'also called at exact times',len(exact&false))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    alias()
    overlap()
