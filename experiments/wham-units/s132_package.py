"""Compact S132 replay with the pinned S131 scalar archive."""
import hashlib,json,zipfile,shutil
from pathlib import Path

P=Path(__file__).resolve().parent
OUT=P.parent/'outputs'
ZIP=OUT/'peleng-s132.zip'
PIC=OUT/'peleng-s132.png'
COPY=P/'s132-bundle-check'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    assert not any(p.exists() for p in (COPY,PIC,ZIP))
    logs={'examples':'PASS S132 examples','score':'PASS S132 evaluation',
          'verify':'PASS S132 independent'}
    for name,check in logs.items():
        assert (P/f's132-{name}.log').read_bytes().replace(b'\x00',b'').count(check.encode())==1
    prev=P/'s131-bundle-check'/'sha256.json'
    assert sha(prev)=='e883301df875665a10ce4b1ba66739f908d42674f2e794f2765063d4df97d429'
    inputs=json.loads(prev.read_bytes())
    step=json.loads((P/'s132-ledger.json').read_bytes())
    assert step['prior']==inputs['s131-ledger.json']
    pins={**inputs,**step['code'],**step['outputs'],'s132-ledger.json':'5047ab59a83317e1a358d092a42ca8f5ca33be59b68393f0a6ca5ee3fefd783e'}
    files=list(pins)+['s132-status.md','s132-readme-ru.md','s132_package.py','s132-plot.ps1','s132-figure.png']
    assert len(files)==len(set(files))==63 and all(Path(n).name==n and n.startswith('s') for n in files)
    hashes={k:sha(P/k) for k in files}
    assert all(hashes[n]==v for n,v in pins.items())
    with zipfile.ZipFile(ZIP,'x',compression=zipfile.ZIP_DEFLATED) as z:
        for name in files:
            z.write(P/name,name)
        z.writestr('sha256.json',json.dumps(hashes,indent=2))
    with zipfile.ZipFile(ZIP) as z:
        assert z.namelist()==files+['sha256.json'] and z.testzip() is None
        z.extractall(COPY)
    assert hashes==json.loads((COPY/'sha256.json').read_bytes())=={n:sha(COPY/n) for n in files}
    shutil.copyfile(COPY/'s132-figure.png',PIC)
    assert sha(PIC)==hashes['s132-figure.png']
    size=sum(f.stat().st_size for f in (*P.glob('s132*'),*COPY.rglob('*'),ZIP,PIC) if f.is_file())
    assert size<=128*2**20
    print('PASS S132 files',len(files)+1,'retained',size,'bytes')
    print(ZIP.name,ZIP.stat().st_size,sha(ZIP))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    main()
