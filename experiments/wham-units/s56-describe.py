"""S56 descriptive diagnostics. Read only after decision seals. No model changes."""
from pathlib import Path
import json,hashlib,csv,sys
from collections import Counter
ROOT=Path(__file__).resolve().parent
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def read(name):
    return json.loads((ROOT/('s56-'+name+'.json')).read_text())
def table(name):
    with (ROOT/('s56-'+name+'.csv')).open(newline='') as f:
        return list(csv.DictReader(f))
def report():
    stamp,lock,ledger=map(read,['seal','locked','ledger'])
    assert digest(ROOT/'s56-locked.json')==ledger['lock']
    assert all(digest(ROOT/k)==v for k,v in ledger['files'].items())
    assert digest(ROOT/'s56-seal.json')==lock['seal']
    assert digest(ROOT/'s56-predictions.json')==lock['predictions']
    assert digest(ROOT/'s56-truth.json')==stamp['truth']
    labels=read('truth')
    predictions=read('predictions')+read('oracle')
    draws=table('draws')+table('exact')
    gates=read('gates')
    cases=list(dict.fromkeys(w['case'] for w in table('summary')))
    assert len(cases)==9
    flags=[]
    notes={}
    for arm in ('H','A','Exact'):
        rows=[w for w in predictions if w['arm']==arm]
        count=1 if arm=='Exact' else 4
        for key in cases:
            group=[q for q in rows if labels[q['row']]['case']==key]
            assert len(group)==24*count
            def scene_count(test):
                ok=Counter(labels[q['row']]['draw'] for q in group if test(q))
                return sum(v==count for v in ok.values())
            def first(q):
                return q['period'] and q['flat'] and q['call'] and not q['fcall']
            stats=dict(arm=arm,case=key,views=len(group),
                       periods=sum(w['period'] for w in group),gap=sum(w['call'] for w in group),
                       integer=sum(w['guardcall'] for w in group),
                       fractional=sum(w['fcall'] for w in group),
                       flat_views=sum(w['flat'] for w in group),
                       flat_scenes=scene_count(lambda q:q['flat']),
                       flat_veto_scenes=scene_count(first),
                       low_power_calls=sum(w['fcall'] and w['fp']<.55 for w in group),
                       low_correlation_calls=sum(w['fcall'] and w['fp']>=.55 for w in group),
                       correlation_veto=sum(w['call'] and w['fs']>=.5 for w in group),
                       flat_veto=sum(w['call'] and w['flat'] for w in group))
            assert stats['gap']==stats['fractional']+stats['correlation_veto']+stats['flat_veto']
            assert stats['low_power_calls']+stats['low_correlation_calls']==stats['fractional']
            if key=='Ambiguous':
                assert scene_count(lambda q:not q['fcall'])==gates['totals'][arm]['Fractional']['safe']
            flags.append({k:int(v) if type(v) is bool else v for k,v in stats.items()})
        rr=[w for w in draws if w['arm']==arm and w['rule']=='Fractional']
        errors=Counter()
        for w in rr:
            bad=tuple(k for k in ('binary','phasebits','uniform','oscillator','ongrid','shuffle','noise')
                      if not int(w[k]))
            assert bool(int(w['strict']))==(not bad)
            if bad:
                errors['+'.join(bad)]+=1
        notes[arm]=dict(errors)
    return flags,notes
if __name__=='__main__':
    assert __debug__
    rows,notes=report()
    name=ROOT/'s56-flags.csv'
    if sys.argv[1:]==['--check']:
        assert [{k:str(v) for k,v in row.items()} for row in rows]==table('flags')
        print('PASS descriptive counts',json.dumps(notes))
    else:
        assert len(sys.argv)==1
        with name.open('x',newline='') as f:
            w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
            w.writeheader()
            w.writerows(rows)
        print('S56 grouped failures',json.dumps(notes))
