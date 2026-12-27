"""Produce the compact public per-draw table from the locked ledger."""
import csv,json,io,hashlib,sys
import numpy as np
from pathlib import Path
ROOT=Path(__file__).resolve().parent


def sha(name):
    return hashlib.sha256((ROOT/name).read_bytes()).hexdigest()


def main(check):
    ledger=json.loads((ROOT/'s72-ledger.json').read_text())
    assert sha('s72-locked.json')==ledger['lock']
    assert all(sha(n)==h for n,h in ledger['files'].items())
    lock=json.loads((ROOT/'s72-locked.json').read_text())
    assert sha('s72-seal.json')==lock['seal'] and sha('s72-predictions.npz')==lock['predictions']
    assert sha('s72-truth.json')==json.loads((ROOT/'s72-seal.json').read_text())['truth']
    truth=json.loads((ROOT/'s72-truth.json').read_text())
    with np.load(ROOT/'s72-predictions.npz',allow_pickle=False) as pred:
        ix=np.array([truth[i]['case']=='Noise' for i in pred['pairs'][:,0]])
        assert ix.sum()==192
        counts=pred['counts'][ix]
        present=(np.diff(pred['ptr']).reshape(-1,7)[ix]>0).sum(axis=0)
        print('Noise H J D K B U T, total peaks over 384 inputs',counts.sum(axis=(0,2)))
        print('Noise inputs with peaks',(counts>0).sum(axis=(0,2)),'available pairs of 192',present)
    with (ROOT/'s72-scenes.csv').open(newline='') as f:
        rows=[v for v in csv.DictReader(f) if v['arm'] in ('H','D','U')]
    assert len(rows)==288
    stream=io.StringIO()
    writer=csv.DictWriter(stream,list(rows[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    content=stream.getvalue().encode('ascii')
    path=ROOT/'s72-selected.csv'
    if check:
        assert path.read_bytes()==content
    else:
        with path.open('xb') as f:
            f.write(content)
    print('PASS S72 compact table',sha(path.name))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Assertions required and optional --check only')
    main(bool(sys.argv[1:]))
