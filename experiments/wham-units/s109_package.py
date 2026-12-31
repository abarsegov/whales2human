"""S109 verified replay with S108 locked matrices and synthetic I paths."""
import hashlib,json,zipfile,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT.parent/'outputs'
ARCH=OUT/'peleng-s109.zip'
PIC=OUT/'peleng-s109.png'
COPY=ROOT/'s109-bundle-check'


def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(2**20),b''):
            h.update(b)
    return h.hexdigest()


def main():
    assert not any(f.exists() for f in (ARCH,PIC,COPY))
    ledger=json.loads((ROOT/'s109-ledger.json').read_bytes())
    lock=json.loads((ROOT/'s109-lock.json').read_bytes())
    assert digest(ROOT/'s109-ledger.json')=='7fc259aac1da11b535020e2c2cf0711196fd0e66686bb6b98eb64b3b2556d727'
    old=(ROOT/'s109_verify.py').read_bytes()
    fixed=old.replace(b'from pathlib import Path',b'from pathlib import Path\nfrom decimal import Decimal')
    fixed=fixed.replace(b'assert int(row[k])==v',b'assert Decimal(row[k])==int(v)')
    assert fixed==(ROOT/'s109_audit.py').read_bytes() and fixed!=old
    error=(ROOT/'s109-verify.log').read_bytes().replace(b'\0',b'')
    assert b"ValueError: invalid literal for int() with base 10: '0.0'" in error
    checks={**lock,**ledger['outputs'],'s109-lock.json':ledger['lock']}
    files=list(checks)+['s109-ledger.json','s109_audit.py','s109-audit.md','s109_package.py','s109-status.md',
                        's109-readme-ru.md','s109-plot.ps1','s109-figure.png']
    assert len(files)==len(set(files))==28
    hashes={f:digest(ROOT/f) for f in files}
    assert all(hashes[n]==v for n,v in checks.items())
    logs=dict(examples='PASS S109 continuous',score='PASS S109 decomposition',audit='PASS S109 independent edges')
    for name,record in logs.items():
        assert (ROOT/('s109-'+name+'.log')).read_bytes().replace(b'\0',b'').count(record.encode())==1
    with zipfile.ZipFile(ARCH,'x',compression=zipfile.ZIP_DEFLATED) as z:
        for n in files:
            z.write(ROOT/n,n,compress_type=zipfile.ZIP_STORED if n.endswith('.npz') else zipfile.ZIP_DEFLATED)
        z.writestr('sha256.json',json.dumps(hashes,indent=2))
    with zipfile.ZipFile(ARCH) as z:
        assert z.namelist()==files+['sha256.json'] and z.testzip() is None
        z.extractall(COPY)
    assert json.loads((COPY/'sha256.json').read_text())==hashes=={f:digest(COPY/f) for f in files}
    shutil.copyfile(COPY/'s109-figure.png',PIC)
    assert digest(PIC)==hashes['s109-figure.png']
    size=sum(p.stat().st_size for p in (*ROOT.glob('s109*'),*COPY.iterdir(),ARCH,PIC) if p.is_file())
    assert size<=2**30
    print('PASS',len(files)+1,'verified files. Total bytes',size)
    print(ARCH.name,ARCH.stat().st_size,digest(ARCH))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    main()
