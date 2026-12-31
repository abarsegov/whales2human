"""S108 event geometry replay including the locked matrices and frame audit code."""
import hashlib,json,zipfile,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT.parent/'outputs'
ARCH=OUT/'peleng-s108.zip'
PIC=OUT/'peleng-s108.png'
COPY=ROOT/'s108-bundle-check'


def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(2**20),b''):
            h.update(b)
    return h.hexdigest()


def main():
    assert not any(f.exists() for f in (ARCH,PIC,COPY))
    ledger=json.loads((ROOT/'s108-ledger.json').read_bytes())
    lock=json.loads((ROOT/'s108-lock.json').read_bytes())
    checks={**lock['files'],**ledger['outputs'],'s108-lock.json':ledger['lock'],'s108-blind.npz':lock['grams']}
    files=list(checks)+['s108-ledger.json','s108_verify.py','s108_package.py','s108-status.md',
                        's108-readme-ru.md','s108-plot.ps1','s108-figure.png','s108_framecheck.py',
                        's108-framecheck.json']
    assert len(files)==len(set(files))==35
    hashes={f:digest(ROOT/f) for f in files}
    assert all(hashes[n]==v for n,v in checks.items())
    logs=dict(examples='PASS S108 sinc',lock='PASS S108 anonymous',score='PASS S108 geometry',
              verify='PASS S108 independent',framecheck='PASS S108 independent frame')
    for name,record in logs.items():
        assert (ROOT/('s108-'+name+'.log')).read_bytes().replace(b'\0',b'').count(record.encode())==1
    with zipfile.ZipFile(ARCH,'x',compression=zipfile.ZIP_DEFLATED) as z:
        for n in files:
            z.write(ROOT/n,n,compress_type=zipfile.ZIP_STORED if n.endswith('.npz') else zipfile.ZIP_DEFLATED)
        z.writestr('sha256.json',json.dumps(hashes,indent=2))
    with zipfile.ZipFile(ARCH) as z:
        assert z.namelist()==files+['sha256.json'] and z.testzip() is None
        z.extractall(COPY)
    assert json.loads((COPY/'sha256.json').read_text())==hashes=={f:digest(COPY/f) for f in files}
    shutil.copyfile(COPY/'s108-figure.png',PIC)
    assert digest(PIC)==hashes['s108-figure.png']
    size=sum(p.stat().st_size for p in (*ROOT.glob('s108*'),*COPY.iterdir(),ARCH,PIC) if p.is_file())
    assert size<=3*2**30
    print('PASS',len(files)+1,'verified files. Total bytes',size)
    print(ARCH.name,ARCH.stat().st_size,digest(ARCH))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    main()
