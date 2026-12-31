"""Package S103 and the S102 and S99 event-level replay."""
import hashlib,json,zipfile,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT.parent/'outputs'
ARCH=OUT/'peleng-s103.zip'
PIC=OUT/'peleng-s103.png'
BOUND=OUT/'peleng-s103-bound.png'
COPY=ROOT/'s103-bundle-check'


def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(2**20),b''):
            h.update(b)
    return h.hexdigest()


def main():
    assert not any(f.exists() for f in (ARCH,PIC,BOUND,COPY))
    ledger=json.loads((ROOT/'s103-ledger.json').read_bytes())
    lock=json.loads((ROOT/'s103-lock.json').read_bytes())
    checks={**lock['files'],**ledger['outputs'],'s103-lock.json':ledger['lock'],'s103-blind.npz':lock['predictions']}
    files=list(checks)+['s103-ledger.json','s103_verify.py','s103_package.py','s103-status.md',
                        's103-readme-ru.md','s103-plot.ps1','s103-figure.png',
                        's103-affine.md','s103_affine.py','s103-affine.csv','s103-bound.ps1','s103-bound.png']
    assert len(files)==len(set(files))==40
    hashes={f:digest(ROOT/f) for f in files}
    assert all(hashes[n]==v for n,v in checks.items())
    logs=dict(examples='PASS S103 shrinkage',lock='PASS S103 blind',score='PASS S103 registered',
              verify='PASS S103 independent',affine='PASS S103 affine')
    for name,record in logs.items():
        assert (ROOT/('s103-'+name+'.log')).read_bytes().replace(b'\0',b'').count(record.encode())==1
    with zipfile.ZipFile(ARCH,'x',compression=zipfile.ZIP_DEFLATED) as z:
        for n in files:
            z.write(ROOT/n,n,compress_type=zipfile.ZIP_STORED if n.endswith('.npz') else zipfile.ZIP_DEFLATED)
        z.writestr('sha256.json',json.dumps(hashes,indent=2))
    with zipfile.ZipFile(ARCH) as z:
        assert z.namelist()==files+['sha256.json'] and z.testzip() is None
        z.extractall(COPY)
    assert json.loads((COPY/'sha256.json').read_text())==hashes=={f:digest(COPY/f) for f in files}
    shutil.copyfile(COPY/'s103-figure.png',PIC)
    assert digest(PIC)==hashes['s103-figure.png']
    shutil.copyfile(COPY/'s103-bound.png',BOUND)
    assert digest(BOUND)==hashes['s103-bound.png']
    size=sum(p.stat().st_size for p in (*ROOT.glob('s103*'),*COPY.iterdir(),ARCH,PIC,BOUND) if p.is_file())
    assert size<=3*2**30
    print('PASS',len(files)+1,'verified files. Total bytes',size)
    print(ARCH.name,ARCH.stat().st_size,digest(ARCH))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    main()
