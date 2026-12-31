"""S107 cached-event replay including both complementary blocks and frame audit code."""
import hashlib,json,zipfile,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT.parent/'outputs'
ARCH=OUT/'peleng-s107.zip'
PIC=OUT/'peleng-s107.png'
COPY=ROOT/'s107-bundle-check'


def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(2**20),b''):
            h.update(b)
    return h.hexdigest()


def main():
    assert not any(f.exists() for f in (ARCH,PIC,COPY))
    ledger=json.loads((ROOT/'s107-ledger.json').read_bytes())
    lock=json.loads((ROOT/'s107-lock.json').read_bytes())
    checks={**lock['files'],**ledger['outputs'],'s107-lock.json':ledger['lock'],'s107-blind.npz':lock['predictions']}
    files=list(checks)+['s107-ledger.json','s107_verify.py','s107_package.py','s107-status.md',
                        's107-readme-ru.md','s107-plot.ps1','s107-figure.png','s107_framecheck.py',
                        's107-framecheck.json']
    assert len(files)==len(set(files))==41
    hashes={f:digest(ROOT/f) for f in files}
    assert all(hashes[n]==v for n,v in checks.items())
    logs=dict(examples='PASS S107 regression',lock='PASS S107 training',score='PASS S107 held-out',
              verify='PASS S107 independent',extract='PASS S107 frame',framecheck='PASS S107 independent frame')
    for name,record in logs.items():
        assert (ROOT/('s107-'+name+'.log')).read_bytes().replace(b'\0',b'').count(record.encode())==1
    with zipfile.ZipFile(ARCH,'x',compression=zipfile.ZIP_DEFLATED) as z:
        for n in files:
            z.write(ROOT/n,n,compress_type=zipfile.ZIP_STORED if n.endswith('.npz') else zipfile.ZIP_DEFLATED)
        z.writestr('sha256.json',json.dumps(hashes,indent=2))
    with zipfile.ZipFile(ARCH) as z:
        assert z.namelist()==files+['sha256.json'] and z.testzip() is None
        z.extractall(COPY)
    assert json.loads((COPY/'sha256.json').read_text())==hashes=={f:digest(COPY/f) for f in files}
    shutil.copyfile(COPY/'s107-figure.png',PIC)
    assert digest(PIC)==hashes['s107-figure.png']
    size=sum(p.stat().st_size for p in (*ROOT.glob('s107*'),*COPY.iterdir(),ARCH,PIC) if p.is_file())
    assert size<=5*2**30
    print('PASS',len(files)+1,'verified files. Total bytes',size)
    print(ARCH.name,ARCH.stat().st_size,digest(ARCH))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    main()
