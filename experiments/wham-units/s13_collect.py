"""Route the locked S12 collector to a new synthetic seed and isolated cache."""
import sys
import json
from pathlib import Path
from hashlib import sha256
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import s12_collect as base
import s13_source as fresh
from s13_fit import normalized_hash,require

CACHE=ROOT/'s13_cache'


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def main():
    require(normalized_hash(ROOT/'s12_collect.py')==
            'a982569c5d34263543cbc0d09e32e57532f880b9b87f12da46d8502fc62c3ced','base collector')
    old=(ROOT/'s12_source.py').read_text(encoding='utf8')
    new=(ROOT/'s13_source.py').read_text(encoding='utf8')
    require(old.count('26122712')==1 and new==old.replace('26122712','26122713'),
            'only seed prefix may change')
    fit=json.loads((ROOT/'s13-fit.json').read_text())
    require(fit['script_sha256_lf']==normalized_hash(ROOT/'s13_fit.py')
            and fit['maps_sha256']==sha(ROOT/'s13-maps.npz'),'fit must be frozen')
    oldfile=ROOT/'s12_cache'/'complete.json'
    previous=json.loads(oldfile.read_text())
    require(len(previous)==216 and len({x['matched'] for x in previous})==24,'S12 archive')
    # Only this process's source and output bindings change. S12 artifacts stay read-only.
    base.src=fresh
    base.CACHE=CACHE
    base.main()
    manifest=CACHE/'complete.json'
    entries=json.loads(manifest.read_text())
    for field in ['matched','input','interior']:
        prior={x[field] for x in previous}
        require(all(x[field] not in prior for x in entries),'S12 duplicate')
    stamp=dict(source=normalized_hash(ROOT/'s13_source.py'),
               collector=normalized_hash(Path(__file__)),maps=fit['maps_sha256'],
               manifest=sha(manifest),prior=sha(oldfile),fit=sha(ROOT/'s13-fit.json'))
    with (CACHE/'s13.json').open('x',encoding='utf8') as f:
        json.dump(stamp,f,indent=2)
    print('S13 archive complete and distinct from S12')


if __name__=='__main__':
    main()
