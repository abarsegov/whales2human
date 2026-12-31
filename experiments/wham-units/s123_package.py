"""S123 compact reproduction using the frozen sign archive and information calculations."""
import hashlib,json,zipfile,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT.parent/'outputs'
ARCH=OUT/'peleng-s123.zip'
PIC=OUT/'peleng-s123.png'
COPY=ROOT/'s123-bundle-check'


def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(2**20),b''):
            h.update(b)
    return h.hexdigest()


def main():
    assert not any(f.exists() for f in (ARCH,PIC,COPY))
    axis=json.loads((ROOT/'s112-lock.json').read_bytes())
    source=json.loads((ROOT/'s112-ledger.json').read_bytes())
    ref=json.loads((ROOT/'s119-lock.json').read_bytes())
    older=json.loads((ROOT/'s119-ledger.json').read_bytes())
    prior=json.loads((ROOT/'s120-ledger.json').read_bytes())
    spec=json.loads((ROOT/'s121-lock.json').read_bytes())
    current=json.loads((ROOT/'s121-ledger.json').read_bytes())
    assert spec['axis']==source['lock']
    checks={**axis['files'],**source['outputs'],'s112-lock.json':spec['axis'],'s112-blind.npz':axis['projections'],
            's112-ledger.json':'ab097dd6a588f502b3debb6541d16e447d70cd683ddabc4e9fa7de5db78f1714',
            's119-ledger.json':prior['prior'],'s119-lock.json':older['lock'],'s119_core.py':ref['code']['s119_core.py'],
            's120_core.py':prior['code']['s120_core.py'],'s120-ledger.json':spec['prior'],
            's120-gates.json':prior['outputs']['s120-gates.json'],**spec['code'],**current['outputs'],
            's121-lock.json':current['lock'],'s121-raw.npy':spec['raw'],'s121-ranks.npy':spec['ranks'],
            's121-scales.csv':spec['scales']}
    new=json.loads((ROOT/'s122-lock.json').read_bytes())
    ledger=json.loads((ROOT/'s122-ledger.json').read_bytes())
    checks.update({**new['code'],**new['files'],**ledger['outputs'],
                   's122-lock.json':ledger['lock'],'s121-ledger.json':new['previous']})
    final=json.loads((ROOT/'s123-ledger.json').read_bytes())
    checks.update({**final['code'],**final['outputs'],'s122-ledger.json':final['prior']})
    files=list(checks)+['s112_axischeck.py','s112-axischeck.json','s112_verify.py','s119_verify.py',
                        's123-ledger.json','s123_verify.py','s123_package.py','s123-status.md',
                        's123-readme-ru.md','s123-plot.ps1','s123-figure.png']
    assert len(files)==len(set(files)) and 60<=len(files)<=85
    hashes={f:digest(ROOT/f) for f in files}
    assert all(hashes[n]==v for n,v in checks.items())
    logs=dict(examples='PASS S123 exhaustive',score='PASS S123 evaluation',audit='PASS S123 adaptive')
    for name,record in logs.items():
        assert (ROOT/('s123-'+name+'.log')).read_bytes().replace(b'\0',b'').count(record.encode())==1
    with zipfile.ZipFile(ARCH,'x',compression=zipfile.ZIP_DEFLATED) as z:
        for n in files:
            z.write(ROOT/n,n,compress_type=zipfile.ZIP_STORED if n.endswith('.npz') else zipfile.ZIP_DEFLATED)
        z.writestr('sha256.json',json.dumps(hashes,indent=2))
    with zipfile.ZipFile(ARCH) as z:
        assert z.namelist()==files+['sha256.json'] and z.testzip() is None
        z.extractall(COPY)
    assert json.loads((COPY/'sha256.json').read_text())==hashes=={f:digest(COPY/f) for f in files}
    shutil.copyfile(COPY/'s123-figure.png',PIC)
    assert digest(PIC)==hashes['s123-figure.png']
    size=sum(p.stat().st_size for p in (*ROOT.glob('s123*'),*COPY.iterdir(),ARCH,PIC) if p.is_file())
    assert size<=128*2**20
    print('PASS',len(files)+1,'verified files. Total bytes',size)
    print(ARCH.name,ARCH.stat().st_size,digest(ARCH))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    main()
