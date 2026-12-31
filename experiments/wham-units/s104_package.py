"""Package S104 and the S103, S102 and S99 event-level replay."""
import hashlib,json,zipfile,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT.parent/'outputs'
ARCH=OUT/'peleng-s104.zip'
PIC=OUT/'peleng-s104.png'
COPY=ROOT/'s104-bundle-check'


def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(2**20),b''):
            h.update(b)
    return h.hexdigest()


def main():
    assert not any(f.exists() for f in (ARCH,PIC,COPY))
    ledger=json.loads((ROOT/'s104-ledger.json').read_bytes())
    lock=json.loads((ROOT/'s104-lock.json').read_bytes())
    checks={**lock['files'],**ledger['outputs'],'s104-lock.json':ledger['lock'],'s104-blind.npz':lock['predictions']}
    files=list(checks)+['s104-ledger.json','s104_verify.py','s104_package.py','s104-status.md',
                        's104-readme-ru.md','s104-plot.ps1','s104-figure.png',
                        's104-geometry.md','s104_geometry.py','s104-geometry.csv']
    assert len(files)==len(set(files))==43
    hashes={f:digest(ROOT/f) for f in files}
    assert all(hashes[n]==v for n,v in checks.items())
    logs=dict(examples='PASS S104 reproducibility',lock='PASS S104 blind',score='PASS S104 registered',
              verify='PASS S104 independent',geometry='PASS S104 post-run geometry')
    for name,record in logs.items():
        assert (ROOT/('s104-'+name+'.log')).read_bytes().replace(b'\0',b'').count(record.encode())==1
    with zipfile.ZipFile(ARCH,'x',compression=zipfile.ZIP_DEFLATED) as z:
        for n in files:
            z.write(ROOT/n,n,compress_type=zipfile.ZIP_STORED if n.endswith('.npz') else zipfile.ZIP_DEFLATED)
        z.writestr('sha256.json',json.dumps(hashes,indent=2))
    with zipfile.ZipFile(ARCH) as z:
        assert z.namelist()==files+['sha256.json'] and z.testzip() is None
        z.extractall(COPY)
    assert json.loads((COPY/'sha256.json').read_text())==hashes=={f:digest(COPY/f) for f in files}
    shutil.copyfile(COPY/'s104-figure.png',PIC)
    assert digest(PIC)==hashes['s104-figure.png']
    size=sum(p.stat().st_size for p in (*ROOT.glob('s104*'),*COPY.iterdir(),ARCH,PIC) if p.is_file())
    assert size<=3*2**30
    print('PASS',len(files)+1,'verified files. Total bytes',size)
    print(ARCH.name,ARCH.stat().st_size,digest(ARCH))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    main()
