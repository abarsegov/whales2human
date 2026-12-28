"""Produce the compact public per-draw table from the locked ledger."""
import csv,json,io,hashlib,sys
import numpy as np
from pathlib import Path
ROOT=Path(__file__).resolve().parent


def sha(name):
    return hashlib.sha256((ROOT/name).read_bytes()).hexdigest()


def main(check):
    ledger=json.loads((ROOT/'s78-ledger.json').read_text())
    assert sha('s78-locked.json')==ledger['lock']
    assert all(sha(n)==h for n,h in ledger['files'].items())
    with (ROOT/'s78-scenes.csv').open(newline='') as f:
        rows=[v for v in csv.DictReader(f) if v['arm'] in ('H','D','U') and v['mode']=='V4']
    assert len(rows)==648
    stream=io.StringIO()
    writer=csv.DictWriter(stream,list(rows[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    content=stream.getvalue().encode('ascii')
    path=ROOT/'s78-selected.csv'
    if check:
        assert path.read_bytes()==content
    else:
        with path.open('xb') as f:
            f.write(content)
    print('PASS S78 compact table',sha(path.name))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Assertions required and optional --check only')
    main(bool(sys.argv[1:]))
