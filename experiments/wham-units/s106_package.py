"""Package S106 and the S103, S102 and S99 event-level replay."""
import hashlib,json,zipfile,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT.parent/'outputs'
ARCH=OUT/'peleng-s106.zip'
PIC=OUT/'peleng-s106.png'
COPY=ROOT/'s106-bundle-check'


def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(2**20),b''):
            h.update(b)
    return h.hexdigest()


def main():
    assert not any(f.exists() for f in (ARCH,PIC,COPY))
    ledger=json.loads((ROOT/'s106-ledger.json').read_bytes())
    lock=json.loads((ROOT/'s106-lock.json').read_bytes())
    checks={**lock['files'],**ledger['outputs'],'s106-lock.json':ledger['lock'],'s106-blind.npz':lock['predictions']}
    files=list(checks)+['s106-ledger.json','s106_verify.py','s106_package.py','s106-status.md',
                        's106-readme-ru.md','s106-plot.ps1','s106-figure.png','s106-bound.md',
                        's106_bound.py','s106-bound.csv']
    assert len(files)==len(set(files))==36
    hashes={f:digest(ROOT/f) for f in files}
    assert all(hashes[n]==v for n,v in checks.items())
    logs=dict(examples='PASS S106 regression',lock='PASS S106 training',score='PASS S106 held-out',
              verify='PASS S106 independent',bound='PASS S106 analytical')
    for name,record in logs.items():
        assert (ROOT/('s106-'+name+'.log')).read_bytes().replace(b'\0',b'').count(record.encode())==1
    with zipfile.ZipFile(ARCH,'x',compression=zipfile.ZIP_DEFLATED) as z:
        for n in files:
            z.write(ROOT/n,n,compress_type=zipfile.ZIP_STORED if n.endswith('.npz') else zipfile.ZIP_DEFLATED)
        z.writestr('sha256.json',json.dumps(hashes,indent=2))
    with zipfile.ZipFile(ARCH) as z:
        assert z.namelist()==files+['sha256.json'] and z.testzip() is None
        z.extractall(COPY)
    assert json.loads((COPY/'sha256.json').read_text())==hashes=={f:digest(COPY/f) for f in files}
    shutil.copyfile(COPY/'s106-figure.png',PIC)
    assert digest(PIC)==hashes['s106-figure.png']
    size=sum(p.stat().st_size for p in (*ROOT.glob('s106*'),*COPY.iterdir(),ARCH,PIC) if p.is_file())
    assert size<=3*2**30
    print('PASS',len(files)+1,'verified files. Total bytes',size)
    print(ARCH.name,ARCH.stat().st_size,digest(ARCH))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    main()
