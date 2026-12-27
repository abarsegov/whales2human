"""Produce the compact public per-draw table from the locked ledger."""
import csv,json,io,hashlib,sys
import numpy as np
from pathlib import Path
ROOT=Path(__file__).resolve().parent


def sha(name):
    return hashlib.sha256((ROOT/name).read_bytes()).hexdigest()


def main(check):
    ledger=json.loads((ROOT/'s76-ledger.json').read_text())
    assert sha('s76-locked.json')==ledger['lock']
    assert all(sha(n)==h for n,h in ledger['files'].items())
    with (ROOT/'s76-scenes.csv').open(newline='') as f:
        rows=[v for v in csv.DictReader(f) if v['arm'] in ('H','D','U')]
    assert len(rows)==432
    stream=io.StringIO()
    writer=csv.DictWriter(stream,list(rows[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    content=stream.getvalue().encode('ascii')
    path=ROOT/'s76-selected.csv'
    if check:
        assert path.read_bytes()==content
    else:
        with path.open('xb') as f:
            f.write(content)
    report=json.loads((ROOT/'s76-results.json').read_text())
    with (ROOT/'s76-records.csv').open(newline='') as f:
        index={(r['arm'],r['case'],int(r['draw']),int(r['receiver'])):r for r in csv.DictReader(f)}
    assert len(index)==2016
    pairs=[]
    for a in ('H','D','U'):
        for d in range(24):
            row=dict(arm=a,draw=d)
            for r in (0,1):
                gaps={}
                for c in ('X','Match','Rank','Flat','Burst'):
                    obs=index[a,c,d,r]
                    gaps[c]=float(obs['gapV4'])
                    row[c+str(r)]=gaps[c] if gaps[c]>=0 else ''
                for k,x,y in [('shape','Match','Rank'),('scale','X','Match')]:
                    row[k+str(r)]=gaps[x]-gaps[y] if min(gaps[x],gaps[y])>=0 else ''
            pairs.append(row)
        for name in ('shape','scale'):
            seq=[[p[name+str(r)] for r in (0,1)] for p in pairs if p['arm']==a]
            complete=[q for q in seq if '' not in q]
            stat=report['paired'][a][name+'V4']
            assert len(complete)==stat['n']
            assert sum(min(q)>=.05 for q in complete)==stat['higher']
            assert sum(max(q)<=-.05 for q in complete)==stat['lower']
            if complete:
                assert abs(np.median([sum(q)/2 for q in complete])-stat['median'])<1e-12
            else:
                assert stat['median'] is None
    stream=io.StringIO()
    writer=csv.DictWriter(stream,list(pairs[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(pairs)
    second=ROOT/'s76-pairs.csv'
    content=stream.getvalue().encode('ascii')
    if check:
        assert second.read_bytes()==content
    else:
        with second.open('xb') as f:
            f.write(content)
    print('PASS S76 compact table',sha(path.name),sha(second.name))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Assertions required and optional --check only')
    main(bool(sys.argv[1:]))
