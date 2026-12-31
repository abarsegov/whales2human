"""S111 reproduction from the locked S107 synthetic predictions."""
import hashlib,json,zipfile,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT.parent/'outputs'
ARCH=OUT/'peleng-s111.zip'
PIC=OUT/'peleng-s111.png'
COPY=ROOT/'s111-bundle-check'


def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(2**20),b''):
            h.update(b)
    return h.hexdigest()


def main():
    assert not any(f.exists() for f in (ARCH,PIC,COPY))
    ledger=json.loads((ROOT/'s111-ledger.json').read_bytes())
    lock=json.loads((ROOT/'s111-lock.json').read_bytes())
    checks={**lock,**ledger['outputs'],'s111-lock.json':ledger['lock']}
    files=list(checks)+['s111-ledger.json','s111_finish.py','s111-recovery.md','s111_package.py','s111-status.md',
                        's111-readme-ru.md','s111-plot.ps1','s111-figure.png']
    assert len(files)==len(set(files))==28
    assert b'AssertionError' in (ROOT/'s111-score.log').read_bytes().replace(b'\0',b'')
    hashes={f:digest(ROOT/f) for f in files}
    assert all(hashes[n]==v for n,v in checks.items())
    logs=dict(examples='PASS S111 common shift',finish='PASS S111 matched slots',verify='PASS S111 sorted pairs')
    for name,record in logs.items():
        assert (ROOT/('s111-'+name+'.log')).read_bytes().replace(b'\0',b'').count(record.encode())==1
    with zipfile.ZipFile(ARCH,'x',compression=zipfile.ZIP_DEFLATED) as z:
        for n in files:
            z.write(ROOT/n,n,compress_type=zipfile.ZIP_STORED if n.endswith('.npz') else zipfile.ZIP_DEFLATED)
        z.writestr('sha256.json',json.dumps(hashes,indent=2))
    with zipfile.ZipFile(ARCH) as z:
        assert z.namelist()==files+['sha256.json'] and z.testzip() is None
        z.extractall(COPY)
    assert json.loads((COPY/'sha256.json').read_text())==hashes=={f:digest(COPY/f) for f in files}
    shutil.copyfile(COPY/'s111-figure.png',PIC)
    assert digest(PIC)==hashes['s111-figure.png']
    size=sum(p.stat().st_size for p in (*ROOT.glob('s111*'),*COPY.iterdir(),ARCH,PIC) if p.is_file())
    assert size<=256*2**20
    print('PASS',len(files)+1,'verified files. Total bytes',size)
    print(ARCH.name,ARCH.stat().st_size,digest(ARCH))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    main()
