"""Compact S134 replay with S125 calibration, S131 scalar archive and S133 checks."""
import hashlib,json,zipfile,shutil
from pathlib import Path

P=Path(__file__).resolve().parent
OUT=P.parent/'outputs'
ZIP=OUT/'peleng-s134.zip'
PIC=OUT/'peleng-s134.png'
COPY=P/'s134-bundle-check'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    assert not any(p.exists() for p in (COPY,PIC,ZIP))
    logs={'examples':'PASS S134 missing, common error, permutation direction, broken pair and conditional proxy','score':'PASS S134 result',
          'verify':'PASS S134 independent'}
    for name,check in logs.items():
        assert (P/f's134-{name}.log').read_bytes().replace(b'\x00',b'').count(check.encode())==1
    prev=P/'s131-bundle-check'/'sha256.json'
    assert sha(prev)=='e883301df875665a10ce4b1ba66739f908d42674f2e794f2765063d4df97d429'
    inputs=json.loads(prev.read_bytes())
    step=json.loads((P/'s134-ledger.json').read_bytes())
    assert step['inputs']['s131-ledger.json']==inputs['s131-ledger.json']
    assert sha(P/'s133-ledger.json')==step['inputs']['s133-ledger.json']
    law=json.loads((P/'s133-ledger.json').read_bytes())
    pins={**inputs,**step['inputs'],**law['code'],**law['output'],**step['code'],
          **step['outputs'],'s134-ledger.json':'9b59084413e7de4d4a9e2db91b55dcec5812d84644d3a7741005fc01126ec543'}
    pins['s133-proof.md']='fc9a88db4a00b3f52d47249e380cd311440f8145be1849e1cdca93323b80d626'
    files=list(pins)+['s134-status.md','s134-readme-ru.md','s134-proof.md',
                      's134_package.py','s134-plot.ps1','s134-figure.png']
    assert len(files)==len(set(files))==70 and all(Path(n).name==n and n.startswith('s') for n in files)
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
    shutil.copyfile(COPY/'s134-figure.png',PIC)
    assert sha(PIC)==hashes['s134-figure.png']
    size=sum(f.stat().st_size for f in (*P.glob('s134*'),*COPY.rglob('*'),ZIP,PIC) if f.is_file())
    assert size<=128*2**20
    print('PASS S134 files',len(files)+1,'retained',size,'bytes')
    print(ZIP.name,ZIP.stat().st_size,sha(ZIP))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    main()
