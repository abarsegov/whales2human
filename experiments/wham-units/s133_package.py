"""S133 compact verification package. Run from the original work area only."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import hashlib,json

base=Path(__file__).resolve().parent
out=base.parent/'outputs'/'peleng-s133.zip'
check=base/'s133-bundle-check'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def package():
    assert not out.exists() and not check.exists()
    for step in ['score','verify']:
        assert (base/('s133-'+step+'.log')).read_bytes().replace(b'\x00',b'').count(b'PASS S133')==1
    ledger=base/'s133-ledger.json'
    assert sha(ledger)=='1c1545479c5bae8369b9ee1fa7ab59233e7bcef292ca5b0efa8cefdbadc085c7'
    data=json.loads(ledger.read_bytes())
    pins={**data['code'],**data['output']}
    names=list(pins)+[ledger.name,'s133-proof.md','s133-status.md','s133-readme-ru.md','s133_package.py']
    assert len(names)==len(set(names))==10
    hashes={n:sha(base/n) for n in names}
    assert all(hashes[n]==v for n,v in pins.items())
    with ZipFile(out,'x',compression=ZIP_DEFLATED) as z:
        for n in names:
            z.write(base/n,n)
        z.writestr('sha256.json',json.dumps(hashes,indent=2))
    with ZipFile(out) as z:
        assert z.testzip() is None and z.namelist()==names+['sha256.json']
        z.extractall(check)
    assert json.loads((check/'sha256.json').read_bytes())==hashes=={n:sha(check/n) for n in names}
    size=sum(p.stat().st_size for p in (*base.glob('s133*'),*check.glob('*'),out) if p.is_file())
    assert size<=16*2**20
    print('PASS S133 compact replay 11 files, retained bytes',size)
    print(out.name,out.stat().st_size,sha(out))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    package()
