"""S110 reproduction from two locked synthetic input designs."""
import hashlib,json,zipfile,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT.parent/'outputs'
ARCH=OUT/'peleng-s110.zip'
PIC=OUT/'peleng-s110.png'
COPY=ROOT/'s110-bundle-check'


def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(2**20),b''):
            h.update(b)
    return h.hexdigest()


def main():
    assert not any(f.exists() for f in (ARCH,PIC,COPY))
    ledger=json.loads((ROOT/'s110-ledger.json').read_bytes())
    lock=json.loads((ROOT/'s110-lock.json').read_bytes())
    checks={**lock,**ledger['outputs'],'s110-lock.json':ledger['lock']}
    files=list(checks)+['s110-ledger.json','s110-proof.md','s110_package.py','s110-status.md',
                        's110-readme-ru.md','s110-plot.ps1','s110-figure.png']
    assert len(files)==len(set(files))==21
    hashes={f:digest(ROOT/f) for f in files}
    assert all(hashes[n]==v for n,v in checks.items())
    logs=dict(examples='PASS S110 hand',score='PASS S110 fixed and active',verify='PASS S110 isotonic')
    for name,record in logs.items():
        assert (ROOT/('s110-'+name+'.log')).read_bytes().replace(b'\0',b'').count(record.encode())==1
    with zipfile.ZipFile(ARCH,'x',compression=zipfile.ZIP_DEFLATED) as z:
        for n in files:
            z.write(ROOT/n,n,compress_type=zipfile.ZIP_STORED if n.endswith('.npz') else zipfile.ZIP_DEFLATED)
        z.writestr('sha256.json',json.dumps(hashes,indent=2))
    with zipfile.ZipFile(ARCH) as z:
        assert z.namelist()==files+['sha256.json'] and z.testzip() is None
        z.extractall(COPY)
    assert json.loads((COPY/'sha256.json').read_text())==hashes=={f:digest(COPY/f) for f in files}
    shutil.copyfile(COPY/'s110-figure.png',PIC)
    assert digest(PIC)==hashes['s110-figure.png']
    size=sum(p.stat().st_size for p in (*ROOT.glob('s110*'),*COPY.iterdir(),ARCH,PIC) if p.is_file())
    assert size<=256*2**20
    print('PASS',len(files)+1,'verified files. Total bytes',size)
    print(ARCH.name,ARCH.stat().st_size,digest(ARCH))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    main()
