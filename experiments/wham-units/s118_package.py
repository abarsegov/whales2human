"""S118 compact reproduction using fixed S112 synthetic projections."""
import hashlib,json,zipfile,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT.parent/'outputs'
ARCH=OUT/'peleng-s118.zip'
PIC=OUT/'peleng-s118.png'
COPY=ROOT/'s118-bundle-check'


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
    prior=json.loads((ROOT/'s114-ledger.json').read_bytes())
    spec=json.loads((ROOT/'s115-lock.json').read_bytes())
    log=json.loads((ROOT/'s115-ledger.json').read_bytes())
    checks.update({**prior['code'],'s114-ledger.json':spec['prior'],'s115-lock.json':log['lock']})
    assert prior['lock']==ledger['lock'] and 'ab097dd6a588f502b3debb6541d16e447d70cd683ddabc4e9fa7de5db78f1714'==digest(ROOT/'s112-ledger.json')
    checks.update({**spec['code'],**{n:log['outputs'][n] for n in ('s115-draws.csv','s115-observed.csv','s115-gates.json')},'s112-ledger.json':'ab097dd6a588f502b3debb6541d16e447d70cd683ddabc4e9fa7de5db78f1714'})
    current=json.loads((ROOT/'s116-ledger.json').read_bytes())
    assert digest(ROOT/'s115-ledger.json')==current['prior']
    latest=json.loads((ROOT/'s117-ledger.json').read_bytes())
    assert digest(ROOT/'s116-ledger.json')==latest['prior']
    checks.update({**current['code'],**latest['code'],**{n:latest['outputs'][n] for n in ('s117-gates.json','s117-summary.csv')}})
    spec=json.loads((ROOT/'s118-lock.json').read_bytes())
    log=json.loads((ROOT/'s118-ledger.json').read_bytes())
    assert spec['inputs']==ledger['lock']
    checks.update({**spec['code'],**spec['source'],**log['outputs'],'s118-lock.json':log['lock'],
                   's117-ledger.json':spec['prior'],'s118-lag.npy':spec['lag']})
    files=list(checks)+['s112_axischeck.py','s112-axischeck.json','s112_verify.py','s114_verify.py','s115-ledger.json',
                        's116-ledger.json','s117_verify.py','s118-ledger.json','s118_verify.py','s118_package.py',
                        's118-status.md','s118-readme-ru.md','s118-plot.ps1','s118-figure.png']
    assert len(files)==len(set(files)) and 50<=len(files)<=85
    hashes={f:digest(ROOT/f) for f in files}
    assert all(hashes[n]==v for n,v in checks.items())
    logs=dict(examples='PASS S118 exhaustive',lock='PASS S118 anonymous',score='PASS S118 evaluation',verify='PASS S118 all')
    for name,record in logs.items():
        assert (ROOT/('s118-'+name+'.log')).read_bytes().replace(b'\0',b'').count(record.encode())==1
    with zipfile.ZipFile(ARCH,'x',compression=zipfile.ZIP_DEFLATED) as z:
        for n in files:
            z.write(ROOT/n,n,compress_type=zipfile.ZIP_STORED if n.endswith('.npz') else zipfile.ZIP_DEFLATED)
        z.writestr('sha256.json',json.dumps(hashes,indent=2))
    with zipfile.ZipFile(ARCH) as z:
        assert z.namelist()==files+['sha256.json'] and z.testzip() is None
        z.extractall(COPY)
    assert json.loads((COPY/'sha256.json').read_text())==hashes=={f:digest(COPY/f) for f in files}
    shutil.copyfile(COPY/'s118-figure.png',PIC)
    assert digest(PIC)==hashes['s118-figure.png']
    size=sum(p.stat().st_size for p in (*ROOT.glob('s118*'),*COPY.iterdir(),ARCH,PIC) if p.is_file())
    assert size<=256*2**20
    print('PASS',len(files)+1,'verified files. Total bytes',size)
    print(ARCH.name,ARCH.stat().st_size,digest(ARCH))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    main()
