"""Package S98 witnesses and both pinned synthetic feature banks."""
import hashlib,json,zipfile,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT.parent/'outputs'
ARCH=OUT/'peleng-s98.zip'
PIC=OUT/'peleng-s98.png'
COPY=ROOT/'s98-bundle-check'


def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(2**20),b''):
            h.update(b)
    return h.hexdigest()


def main():
    assert not any(f.exists() for f in (ARCH,PIC,COPY))
    ledger=json.loads((ROOT/'s98-ledger.json').read_bytes())
    checks={**ledger['inputs'],**ledger['outputs']}
    files=list(checks)+['s98-ledger.json','s98_verify.py','s98_package.py','s98-status.md',
                        's98-readme-ru.md','s98-plot.ps1','s98-figure.png']
    assert len(files)==len(set(files))==25
    hashes={f:digest(ROOT/f) for f in files}
    assert all(hashes[n]==v for n,v in checks.items())
    logs=dict(examples='PASS S98 exact',oracle='PASS S98 oracle',verify='PASS S98 independent')
    for name,record in logs.items():
        assert (ROOT/('s98-'+name+'.log')).read_bytes().replace(b'\0',b'').count(record.encode())==1
    with zipfile.ZipFile(ARCH,'x',compression=zipfile.ZIP_DEFLATED) as z:
        for n in files:
            z.write(ROOT/n,n,compress_type=zipfile.ZIP_STORED if n.endswith('.npz') else zipfile.ZIP_DEFLATED)
        z.writestr('sha256.json',json.dumps(hashes,indent=2))
    with zipfile.ZipFile(ARCH) as z:
        assert z.namelist()==files+['sha256.json'] and z.testzip() is None
        z.extractall(COPY)
    assert json.loads((COPY/'sha256.json').read_text())==hashes=={f:digest(COPY/f) for f in files}
    shutil.copyfile(COPY/'s98-figure.png',PIC)
    assert digest(PIC)==hashes['s98-figure.png']
    size=sum(p.stat().st_size for p in (*ROOT.glob('s98*'),*COPY.iterdir(),ARCH,PIC) if p.is_file())
    assert size<=2*2**30
    print('PASS',len(files)+1,'verified files. Total bytes',size)
    print(ARCH.name,ARCH.stat().st_size,digest(ARCH))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    main()
