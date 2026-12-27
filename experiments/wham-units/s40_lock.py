"""Join the two independent forecast commitments before producing truth tables."""
from pathlib import Path
from hashlib import sha256
from collections import Counter
import json
import csv

ROOT=Path(__file__).resolve().parent
POLICIES=('projected','intact')
LOCK=ROOT/'s40-both.json'


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def inspect(folder):
    def file(n,ending='.json'):
        return folder/('s40-'+n+ending)
    def meta(n):
        return json.loads(file(n).read_text(encoding='utf8'))
    def code(n):
        return sha256((folder/('s40_'+n+'.py')).read_text('utf8').encode()).hexdigest()
    seal=meta('seal')
    ref=meta('ref')
    assert ref['noise']==seal['noise']==folder.name
    track=meta('lock')
    prefix=meta('proposed')
    forecasts=meta('forecast-lock')
    assert code('source')==ref['source'] and code('collect')==ref['code']
    assert code('select')==track['script'] and code('propose')==prefix['code']
    assert code('forecast')==forecasts['code']
    assert forecasts['proposal_lock']==sha(file('proposed'))
    assert prefix['lock']==sha(file('lock')) and track['seal']==sha(file('seal'))
    assert seal['ref']==sha(file('ref')) and track['predictions']==sha(file('tracks','.npz'))
    for name,n,h in [('proposals',3840,prefix['proposals']),('cross',1920,prefix['cross']),
                     ('forecasts',3840,forecasts['forecasts']),('original-forecasts',3840,forecasts['original']),
                     ('continuation',480,forecasts['target'])]:
        path=file(name,'.csv')
        assert sha(path)==h
        with path.open(encoding='utf8',newline='') as f:
            assert sum(1 for _ in csv.DictReader(f))==n
    records=seal['entries']
    assert len(records)==960 and 0<=seal['projection_error']<1e-8
    assert len({r['matched'] for r in records})==24
    aliases=Counter(r['case'] for i,r in enumerate(records) if i!=r['origin'])
    assert aliases['Flip']==96 and set(aliases)<=set(('Flip','Random'))
    out={name:sha(file(name)) for name in ('ref','seal','lock','proposed','forecast-lock')}
    out.update(unique=len(set(r['input'] for r in records)),aliases=dict(aliases),
               seconds=seal['seconds'],cpu=forecasts['cpu'],error=seal['projection_error'])
    assert out['unique']+sum(aliases.values())==960
    return out,records


def check():
    snapshots={}
    records=[]
    for name in POLICIES:
        folder=ROOT/('s40-'+name)
        if not LOCK.exists():
            for tag in ('truth.csv','results.csv','ledger.json'):
                assert not (folder/('s40-'+tag)).exists()
        snapshots[name],items=inspect(folder)
        records.append(items)
    a,b=records
    assert all(all(x[k]==y[k] for k in ('draw','case','view','matched')) for x,y in zip(a,b))
    assert not {x['input'] for x in a}.intersection(y['input'] for y in b)
    assert sum(r['seconds'] for r in snapshots.values())<3600
    assert sum(r['cpu'] for r in snapshots.values())<4200
    if not LOCK.exists():
        with LOCK.open('x',encoding='utf8',newline='') as f:
            json.dump(snapshots,f,indent=2)
    assert json.loads(LOCK.read_text(encoding='utf8'))==snapshots
    return snapshots


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    info=check()
    for mode,r in info.items():
        print(mode,'unique',r['unique'],'aliases',r['aliases'],'GPU collection seconds',round(r['seconds'],3))
    print('PASS paired commitments',sha(LOCK))
