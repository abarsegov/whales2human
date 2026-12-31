"""S113 compact reproduction using fixed S112 synthetic projections."""
import hashlib,json,zipfile,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT.parent/'outputs'
ARCH=OUT/'peleng-s113.zip'
PIC=OUT/'peleng-s113.png'
COPY=ROOT/'s113-bundle-check'


def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(2**20),b''):
            h.update(b)
    return h.hexdigest()


def main():
    assert not any(f.exists() for f in (ARCH,PIC,COPY))
    ledger=json.loads((ROOT/'s112-ledger.json').read_bytes())
    lock=json.loads((ROOT/'s112-lock.json').read_bytes())
    checks={**lock['files'],**ledger['outputs'],'s112-lock.json':ledger['lock'],'s112-blind.npz':lock['projections']}
    log=json.loads((ROOT/'s113-ledger.json').read_bytes())
    assert log['lock']==ledger['lock'] and log['prior']==digest(ROOT/'s112-ledger.json')
    checks.update({**log['code'],**log['outputs'],'s112-ledger.json':log['prior']})
    files=list(checks)+['s112_axischeck.py','s112-axischeck.json','s112_verify.py','s113-ledger.json',
                        's113_verify.py','s113_package.py','s113-status.md','s113-readme-ru.md',
                        's113-plot.ps1','s113-figure.png']
    assert len(files)==len(set(files))==36
    hashes={f:digest(ROOT/f) for f in files}
    assert all(hashes[n]==v for n,v in checks.items())
    logs=dict(examples='PASS S113 signs',score='PASS S113 stratified magnitude',verify='PASS S113 3072 strata')
    for name,record in logs.items():
        assert (ROOT/('s113-'+name+'.log')).read_bytes().replace(b'\0',b'').count(record.encode())==1
    with zipfile.ZipFile(ARCH,'x',compression=zipfile.ZIP_DEFLATED) as z:
        for n in files:
            z.write(ROOT/n,n,compress_type=zipfile.ZIP_STORED if n.endswith('.npz') else zipfile.ZIP_DEFLATED)
        z.writestr('sha256.json',json.dumps(hashes,indent=2))
    with zipfile.ZipFile(ARCH) as z:
        assert z.namelist()==files+['sha256.json'] and z.testzip() is None
        z.extractall(COPY)
    assert json.loads((COPY/'sha256.json').read_text())==hashes=={f:digest(COPY/f) for f in files}
    shutil.copyfile(COPY/'s113-figure.png',PIC)
    assert digest(PIC)==hashes['s113-figure.png']
    size=sum(p.stat().st_size for p in (*ROOT.glob('s113*'),*COPY.iterdir(),ARCH,PIC) if p.is_file())
    assert size<=128*2**20
    print('PASS',len(files)+1,'verified files. Total bytes',size)
    print(ARCH.name,ARCH.stat().st_size,digest(ARCH))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    main()
