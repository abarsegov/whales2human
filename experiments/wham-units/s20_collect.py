"""Run the S12 collector on fresh S20 draws after the unsupervised fit."""
import sys
import json
import time
from pathlib import Path
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from s20_fit import TRAIN, AXES, FIT, CACHE, COLLECTOR, sha, source, require
import s12_collect as base
import s20_source as src


def main():
    start = time.monotonic()
    fit = json.loads(FIT.read_text())
    require(sha(AXES) == fit['axes'] and fit['code'] == source(ROOT/'s20_fit.py')
            and TRAIN == fit['train'], 'unsealed training')
    old = (ROOT/'s12_source.py').read_text('utf8')
    new = (ROOT/'s20_source.py').read_text('utf8')
    require(old.count('26122712') == 1 and old.replace('26122712','26122720') == new
            and source(ROOT/'s12_collect.py') == COLLECTOR, 'source drift')
    require(not CACHE.exists(), 'test already started')
    previous = []
    for name, digest in TRAIN.items():
        p = ROOT / (name+'_cache') / 'complete.json'
        require(sha(p) == digest, 'development archive')
        previous.extend(json.loads(p.read_text()))
    base.CACHE, base.src = CACHE, src
    base.main()
    manifest = CACHE / 'complete.json'
    current = json.loads(manifest.read_text())
    for field in ('input', 'interior', 'matched'):
        seen = {r[field] for r in previous}
        require(all(r[field] not in seen for r in current), 'development overlap')
    stamp = dict(code=source(Path(__file__)), generator=source(ROOT/'s20_source.py'),
                 manifest=sha(manifest), fit=sha(FIT), seconds=time.monotonic()-start)
    require(stamp['seconds'] < 3600, 'collection budget')
    with (CACHE/'s20.json').open('x', encoding='utf8') as f:
        json.dump(stamp, f, indent=2)
    print('Verified test inputs against both training archives')


if __name__ == '__main__':
    main()
