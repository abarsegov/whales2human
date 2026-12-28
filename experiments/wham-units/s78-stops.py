"""After scoring, tabulate overlapping geometric checks on individual recordings."""
import sys,json,csv
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s78_source import CASES,sha


def main(check):
    ledger=json.loads((ROOT/'s78-ledger.json').read_text())
    assert sha(ROOT/'s78-locked.json')==ledger['lock']
    assert all(sha(ROOT/n)==h for n,h in ledger['files'].items())
    with (ROOT/'s78-records.csv').open(newline='') as f:
        records=list(csv.DictReader(f))
    assert len(records)==6048
    report=dict(scope='Individual recording counts after scoring. Conditions overlap. V4 only.',counts={})
    for a in ('H','D','U'):
        for c in CASES:
            rows=[q for q in records if q['mode']=='V4' and q['case']==c and q['arm']==a]
            assert len(rows)==48
            t={k:sum(int(q[k]) for q in rows) for k in
                ('available','valid','candidate','candhit','radial','axial','call','geocall','oldcall','hit')}
            t['measuredF']=sum(float(v['F'])>0 for v in rows)
            t['largeF']=sum(float(v['F'])>=.40 for v in rows)
            t['both']=sum(int(v['radial'])*int(v['axial']) for v in rows)
            t['correctCounts']=dict(sorted(Counter(v['correct'] for v in rows if int(v['correct'])>=0).items()))
            t['calls']=[[int(q[k]) for k in ('draw','receiver','correct')] for q in rows if int(q['call'])]
            assert len(t['calls'])==t['call']
            report['counts'][a+'-'+c]=t
    path=ROOT/'s78-stops.json'
    if check:
        assert json.loads(path.read_text())==report
    else:
        with path.open('x') as f:
            json.dump(report,f,indent=2,allow_nan=False)
    print('PASS S78 descriptive checks',sha(path))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Require assertions and optional --check')
    main(bool(sys.argv[1:]))
