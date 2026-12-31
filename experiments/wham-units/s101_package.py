"""Package S101 and the pinned S99 synthetic inputs."""
import hashlib,json,zipfile,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT.parent/'outputs'
ARCH=OUT/'peleng-s101.zip'
PIC=OUT/'peleng-s101.png'
COPY=ROOT/'s101-bundle-check'


def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(2**20),b''):
            h.update(b)
    return h.hexdigest()


def main():
    assert not any(f.exists() for f in (ARCH,PIC,COPY))
    ledger=json.loads((ROOT/'s101-ledger.json').read_bytes())
    checks={**ledger['inputs'],**ledger['outputs']}
    files=list(checks)+['s101-ledger.json','s101_verify.py','s101_package.py','s101-status.md',
                        's101-readme-ru.md','s101-plot.ps1','s101-figure.png']
    assert len(files)==len(set(files))==20
    hashes={f:digest(ROOT/f) for f in files}
    assert all(hashes[n]==v for n,v in checks.items())
    logs=dict(examples='PASS S101 phase',probe='PASS S101 registered',verify='PASS S101 independent')
    for name,record in logs.items():
        assert (ROOT/('s101-'+name+'.log')).read_bytes().replace(b'\0',b'').count(record.encode())==1
    with zipfile.ZipFile(ARCH,'x',compression=zipfile.ZIP_DEFLATED) as z:
        for n in files:
            z.write(ROOT/n,n,compress_type=zipfile.ZIP_STORED if n.endswith('.npz') else zipfile.ZIP_DEFLATED)
        z.writestr('sha256.json',json.dumps(hashes,indent=2))
    with zipfile.ZipFile(ARCH) as z:
        assert z.namelist()==files+['sha256.json'] and z.testzip() is None
        z.extractall(COPY)
    assert json.loads((COPY/'sha256.json').read_text())==hashes=={f:digest(COPY/f) for f in files}
    shutil.copyfile(COPY/'s101-figure.png',PIC)
    assert digest(PIC)==hashes['s101-figure.png']
    size=sum(p.stat().st_size for p in (*ROOT.glob('s101*'),*COPY.iterdir(),ARCH,PIC) if p.is_file())
    assert size<=2**30
    print('PASS',len(files)+1,'verified files. Total bytes',size)
    print(ARCH.name,ARCH.stat().st_size,digest(ARCH))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    main()
