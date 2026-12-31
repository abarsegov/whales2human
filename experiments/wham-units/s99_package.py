"""Package S99 compact event-level replay. Original frames and weights excluded."""
import hashlib,json,zipfile,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT.parent/'outputs'
ARCH=OUT/'peleng-s99.zip'
PIC=OUT/'peleng-s99.png'
COPY=ROOT/'s99-bundle-check'


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    assert not any(f.exists() for f in (ARCH,PIC,COPY))
    pre=json.loads((ROOT/'s99-preflight.json').read_bytes())
    lock=json.loads((ROOT/'s99-lock.json').read_bytes())
    ledger=json.loads((ROOT/'s99-ledger.json').read_bytes())
    files=list(pre['scripts'])+list(ledger['files'])+[
        's99-preflight.json','s99-seal.json','s99-lock.json','s99-ledger.json','s99-truth.json',
        's99-blind.npz','s99-events.npz','s99_raw.py','s99_verify.py','s95_guard.py',
        's99-limit.md','s99_limit.py','s99_package.py','s99-curves.csv','s99-theory.json','s99_curves.py',
        's99-status.md','s99-readme-ru.md','s99-plot.ps1','s99-figure.png']
    assert len(files)==len(set(files))==33
    hashes={f:digest(ROOT/f) for f in files}
    for n,v in {**pre['scripts'],**ledger['files']}.items():
        assert hashes[n]==v
    assert hashes['s95_guard.py']==pre['pins']['s95_guard.py']
    assert hashes['s99-lock.json']==ledger['lock'] and hashes['s99-truth.json']==ledger['truth']
    for n,k in [('seal.json','seal'),('preflight.json','preflight'),('events.npz','events'),('blind.npz','predictions')]:
        assert hashes['s99-'+n]==lock[k]
    logs=dict(limit='PASS S99 bound',curvesfix='PASS S99 transition',examples='PASS S99 theory',preflight='PASS 480 paired',collect='PASS 480 anonymous',
              lock='PASS S99 blind',score='PASS S99 registered',raw='PASS S99 raw',verify='PASS S99 independent')
    for name,record in logs.items():
        assert (ROOT/('s99-'+name+'.log')).read_bytes().replace(b'\0',b'').count(record.encode())==1
    with zipfile.ZipFile(ARCH,'x',compression=zipfile.ZIP_DEFLATED) as z:
        for n in files:
            z.write(ROOT/n,n)
        z.writestr('sha256.json',json.dumps(hashes,indent=2))
    with zipfile.ZipFile(ARCH) as z:
        assert z.namelist()==files+['sha256.json'] and z.testzip() is None
        z.extractall(COPY)
    assert json.loads((COPY/'sha256.json').read_text())==hashes=={f:digest(COPY/f) for f in files}
    shutil.copyfile(COPY/'s99-figure.png',PIC)
    assert digest(PIC)==hashes['s99-figure.png']
    size=sum(p.stat().st_size for p in (*ROOT.glob('s99*'),*COPY.iterdir(),ARCH,PIC) if p.is_file())
    assert size<=5*2**30
    print('PASS',len(files)+1,'verified files. Total bytes',size)
    print(ARCH.name,ARCH.stat().st_size,digest(ARCH))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    main()
