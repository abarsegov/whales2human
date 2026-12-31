"""S120 compact reproduction using fixed S119 scores and freshly seeded matched paths."""
import hashlib,json,zipfile,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT.parent/'outputs'
ARCH=OUT/'peleng-s120.zip'
PIC=OUT/'peleng-s120.png'
COPY=ROOT/'s120-bundle-check'


def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(2**20),b''):
            h.update(b)
    return h.hexdigest()


def main():
    assert not any(f.exists() for f in (ARCH,PIC,COPY))
    spec=json.loads((ROOT/'s119-lock.json').read_bytes())
    last=json.loads((ROOT/'s119-ledger.json').read_bytes())
    current=json.loads((ROOT/'s120-ledger.json').read_bytes())
    checks={**current['code'],**current['outputs'],**spec['code'],'s119-lock.json':last['lock'],
            's119-ledger.json':current['prior'],'s119-gates.json':last['outputs']['s119-gates.json'],
            's119-archive.npy':last['outputs']['s119-archive.npy']}
    files=list(checks)+['s112_common.py','s112_verify.py','s119_verify.py','s120-ledger.json',
                        's120_verify.py','s120_package.py','s120-status.md','s120-readme-ru.md',
                        's120-plot.ps1','s120-figure.png']
    assert len(files)==len(set(files))==28
    hashes={f:digest(ROOT/f) for f in files}
    assert all(hashes[n]==v for n,v in checks.items())
    logs=dict(examples='PASS S120 subset',score='PASS S120 evaluation',verify='PASS S120 independent')
    for name,record in logs.items():
        assert (ROOT/('s120-'+name+'.log')).read_bytes().replace(b'\0',b'').count(record.encode())==1
    with zipfile.ZipFile(ARCH,'x',compression=zipfile.ZIP_DEFLATED) as z:
        for n in files:
            z.write(ROOT/n,n,compress_type=zipfile.ZIP_STORED if n.endswith('.npz') else zipfile.ZIP_DEFLATED)
        z.writestr('sha256.json',json.dumps(hashes,indent=2))
    with zipfile.ZipFile(ARCH) as z:
        assert z.namelist()==files+['sha256.json'] and z.testzip() is None
        z.extractall(COPY)
    assert json.loads((COPY/'sha256.json').read_text())==hashes=={f:digest(COPY/f) for f in files}
    shutil.copyfile(COPY/'s120-figure.png',PIC)
    assert digest(PIC)==hashes['s120-figure.png']
    size=sum(p.stat().st_size for p in (*ROOT.glob('s120*'),*COPY.iterdir(),ARCH,PIC) if p.is_file())
    assert size<=256*2**20
    print('PASS',len(files)+1,'verified files. Total bytes',size)
    print(ARCH.name,ARCH.stat().st_size,digest(ARCH))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    main()
