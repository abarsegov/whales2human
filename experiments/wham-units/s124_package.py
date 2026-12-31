"""S124 compact reproduction using the sign archive and a new matched simulation."""
import hashlib,json,zipfile,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT.parent/'outputs'
ARCH=OUT/'peleng-s124.zip'
PIC=OUT/'peleng-s124.png'
COPY=ROOT/'s124-bundle-check'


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
    audit=json.loads((ROOT/'s124-ledger.json').read_bytes())
    checks.update({**audit['code'],**audit['outputs'],'s123-ledger.json':audit['prior'],
                   's124-ledger.json':'c7cb765d813d736361be4242f65587b02b7e9de9d6815396a58c1994d0d4da7e',
                   's124-outer.csv':'3490fdde79110273d15849fbd4b79bd7dc0b4232a7b7e24719e6c669473fdae2'})
    files=list(checks)+['s112_axischeck.py','s112-axischeck.json','s112_verify.py','s119_verify.py',
                        's123_verify.py','s124_verify.py','s124_package.py','s124-status.md',
                        's124-readme-ru.md','s124_plotdata.py','s124-plot.ps1','s124-figure.png']
    assert len(files)==len(set(files)) and 78<=len(files)<=95
    hashes={f:digest(ROOT/f) for f in files}
    assert all(hashes[n]==v for n,v in checks.items())
    logs=dict(examples='PASS S124 exhaustive',score='PASS S124 evaluation',verify='PASS S124 hidden-state',
              plotdata='PASS S124 plot denominators')
    for name,record in logs.items():
        assert (ROOT/('s124-'+name+'.log')).read_bytes().replace(b'\0',b'').count(record.encode())==1
    with zipfile.ZipFile(ARCH,'x',compression=zipfile.ZIP_DEFLATED) as z:
        for n in files:
            z.write(ROOT/n,n,compress_type=zipfile.ZIP_STORED if n.endswith('.npz') else zipfile.ZIP_DEFLATED)
        z.writestr('sha256.json',json.dumps(hashes,indent=2))
    with zipfile.ZipFile(ARCH) as z:
        assert z.namelist()==files+['sha256.json'] and z.testzip() is None
        z.extractall(COPY)
    assert json.loads((COPY/'sha256.json').read_text())==hashes=={f:digest(COPY/f) for f in files}
    shutil.copyfile(COPY/'s124-figure.png',PIC)
    assert digest(PIC)==hashes['s124-figure.png']
    size=sum(p.stat().st_size for p in (*ROOT.glob('s124*'),*COPY.iterdir(),ARCH,PIC) if p.is_file())
    assert size<=128*2**20
    print('PASS',len(files)+1,'verified files. Total bytes',size)
    print(ARCH.name,ARCH.stat().st_size,digest(ARCH))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    main()
