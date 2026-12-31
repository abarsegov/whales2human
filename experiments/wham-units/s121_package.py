"""S121 compact reproduction using S121 raw scalars with fixed S112 checks."""
import hashlib,json,zipfile,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT.parent/'outputs'
ARCH=OUT/'peleng-s121.zip'
PIC=OUT/'peleng-s121.png'
COPY=ROOT/'s121-bundle-check'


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
    files=list(checks)+['s112_axischeck.py','s112-axischeck.json','s112_verify.py','s119_verify.py',
                        's121-ledger.json','s121_verify.py','s121_package.py','s121-status.md','s121-readme-ru.md',
                        's121-plot.ps1','s121_plotdata.py','s121-points.bin','s121-figure.png']
    assert len(files)==len(set(files)) and 45<=len(files)<=60
    hashes={f:digest(ROOT/f) for f in files}
    assert all(hashes[n]==v for n,v in checks.items())
    logs=dict(examples='PASS S121 ranks',lock='PASS S121 global',score='PASS S121 evaluation',
              verify='PASS S121 verified sources True',plotdata='PASS S121 figure')
    for name,record in logs.items():
        assert (ROOT/('s121-'+name+'.log')).read_bytes().replace(b'\0',b'').count(record.encode())==1
    with zipfile.ZipFile(ARCH,'x',compression=zipfile.ZIP_DEFLATED) as z:
        for n in files:
            z.write(ROOT/n,n,compress_type=zipfile.ZIP_STORED if n.endswith('.npz') else zipfile.ZIP_DEFLATED)
        z.writestr('sha256.json',json.dumps(hashes,indent=2))
    with zipfile.ZipFile(ARCH) as z:
        assert z.namelist()==files+['sha256.json'] and z.testzip() is None
        z.extractall(COPY)
    assert json.loads((COPY/'sha256.json').read_text())==hashes=={f:digest(COPY/f) for f in files}
    shutil.copyfile(COPY/'s121-figure.png',PIC)
    assert digest(PIC)==hashes['s121-figure.png']
    size=sum(p.stat().st_size for p in (*ROOT.glob('s121*'),*COPY.iterdir(),ARCH,PIC) if p.is_file())
    assert size<=256*2**20
    print('PASS',len(files)+1,'verified files. Total bytes',size)
    print(ARCH.name,ARCH.stat().st_size,digest(ARCH))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    main()
