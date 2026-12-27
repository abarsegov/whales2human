"""Describe the first failed requirement in the locked positive decisions.

This report reads only existing decisions. It adds no success rule.
"""
from pathlib import Path
from collections import Counter
import csv,io,sys,json,hashlib
ROOT=Path(__file__).resolve().parent


def table(name,ledger):
    path=ROOT/('s61-'+name+'.csv')
    assert ledger['files'][path.name]==hashlib.sha256(path.read_bytes()).hexdigest()
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def main(check):
    stamp=json.loads((ROOT/'s61-ledger.json').read_text())
    records=table('records',stamp)
    scenes=table('scenes',stamp)
    summary=table('sensitivity',stamp)
    seen=set()
    data=[]
    for arm in ('H','D','B','T'):
        totals=Counter()
        for draw in range(24):
            def select(items):
                return [r for r in items if r['arm']==arm and int(r['draw'])==draw]
            traces=[r for r in select(records) if r['case'] in ('X','Y')]
            assert len(traces)==8 and len({(r['view'],r['case']) for r in traces})==8
            scene,=select(scenes)
            diag,=select(summary)
            assert (arm,draw) not in seen
            seen.add((arm,draw))
            complete=all(int(r['complete']) for r in traces)
            assert int(diag['complete'])==complete
            if not complete:
                k='incomplete'
            elif not all(int(r['call']) for r in traces):
                k='withheld'
            elif min(int(r['correct']) for r in traces)<26:
                k='labels'
            else:
                k='recovered'
            assert int(scene['recovery'])==(k=='recovered')
            totals[k]+=1
        assert sum(totals.values())==24
        data.append(dict(arm=arm,**{k:totals[k] for k in ('incomplete','withheld','labels','recovered')}))
    f=io.StringIO(newline='')
    w=csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(data)
    path=ROOT/'s61-breakdown.csv'
    if check:
        assert f.getvalue().encode()==path.read_bytes()
    else:
        with path.open('xb') as out:
            out.write(f.getvalue().encode())
    print('PASS positive-stage accounting for 96 scenes')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    assert sys.argv[1:] in ([],['--check'])
    main(bool(sys.argv[1:]))
