"""S119 compact reproduction using fixed S112 synthetic projections."""
import hashlib,json,zipfile,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT.parent/'outputs'
ARCH=OUT/'peleng-s119.zip'
PIC=OUT/'peleng-s119.png'
COPY=ROOT/'s119-bundle-check'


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
    assert digest(ROOT/'s112-ledger.json')=='ab097dd6a588f502b3debb6541d16e447d70cd683ddabc4e9fa7de5db78f1714'
    prior=json.loads((ROOT/'s118-lock.json').read_bytes())
    prev=json.loads((ROOT/'s118-ledger.json').read_bytes())
    spec=json.loads((ROOT/'s119-lock.json').read_bytes())
    log=json.loads((ROOT/'s119-ledger.json').read_bytes())
    assert prior['inputs']==ledger['lock']
    checks.update({**prior['code'],**prior['source'],'s118-lock.json':prev['lock'],'s118-ledger.json':spec['prior'],
                   **spec['code'],**log['outputs'],'s119-lock.json':log['lock'],'s119-blind.npy':spec['scores']})
    files=list(checks)+['s112-ledger.json','s112_axischeck.py','s112-axischeck.json','s112_verify.py',
                        's119-ledger.json','s119_verify.py','s119_package.py','s119-status.md','s119-readme-ru.md',
                        's119-plot.ps1','s119-figure.png']
    assert len(files)==len(set(files)) and 40<=len(files)<=65
    hashes={f:digest(ROOT/f) for f in files}
    assert all(hashes[n]==v for n,v in checks.items())
    logs=dict(fixtures='PASS S119 sign enumeration',lock='PASS S119 anonymous',score='PASS S119 calculations',
              verify='PASS S119 alternate')
    for name,record in logs.items():
        assert (ROOT/('s119-'+name+'.log')).read_bytes().replace(b'\0',b'').count(record.encode())==1
    with zipfile.ZipFile(ARCH,'x',compression=zipfile.ZIP_DEFLATED) as z:
        for n in files:
            z.write(ROOT/n,n,compress_type=zipfile.ZIP_STORED if n.endswith('.npz') else zipfile.ZIP_DEFLATED)
        z.writestr('sha256.json',json.dumps(hashes,indent=2))
    with zipfile.ZipFile(ARCH) as z:
        assert z.namelist()==files+['sha256.json'] and z.testzip() is None
        z.extractall(COPY)
    assert json.loads((COPY/'sha256.json').read_text())==hashes=={f:digest(COPY/f) for f in files}
    shutil.copyfile(COPY/'s119-figure.png',PIC)
    assert digest(PIC)==hashes['s119-figure.png']
    size=sum(p.stat().st_size for p in (*ROOT.glob('s119*'),*COPY.iterdir(),ARCH,PIC) if p.is_file())
    assert size<=256*2**20
    print('PASS',len(files)+1,'verified files. Total bytes',size)
    print(ARCH.name,ARCH.stat().st_size,digest(ARCH))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    main()
