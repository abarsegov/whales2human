"""Package the S130 frozen synthetic inputs, calculations and audit."""
import hashlib,json,zipfile,shutil
from pathlib import Path

P=Path(__file__).resolve().parent
OUT=P.parent/'outputs'
ZIP=OUT/'peleng-s130.zip'
PIC=OUT/'peleng-s130.png'
COPY=P/'s130-bundle-check'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    assert not any(p.exists() for p in (COPY,PIC,ZIP))
    logs={'examples':'PASS S130 edges','lock':'PASS S130 support',
          'score':'PASS S130 evaluation','verify':'PASS S130 independent'}
    for name,check in logs.items():
        assert (P/f's130-{name}.log').read_bytes().replace(b'\x00',b'').count(check.encode())==1
    read=lambda n:json.loads((P/n).read_bytes())
    inp=read('s130-inputs.json')
    lock=read('s130-lock.json')
    log=read('s130-ledger.json')
    pins={**inp,**lock['code'],'s130-support.csv':lock['support'],'s130-lock.json':log['lock'],
          **log['outputs'],'s130-ledger.json':'3a7523eae245fd4f65a28f2512acb964ac23c2aca729e0309d91df72bcb52922'}
    files=list(pins)+['s130-status.md','s130-readme-ru.md','s130_package.py','s130-plot.ps1','s130-figure.png']
    assert len(files)==len(set(files))==38 and all(Path(n).name==n and n.startswith('s') for n in files)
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
    shutil.copyfile(COPY/'s130-figure.png',PIC)
    assert sha(PIC)==hashes['s130-figure.png']
    size=sum(f.stat().st_size for f in (*P.glob('s130*'),*COPY.rglob('*'),ZIP,PIC) if f.is_file())
    assert size<=128*2**20
    print('PASS S130 files',len(files)+1,'retained',size,'bytes')
    print(ZIP.name,ZIP.stat().st_size,sha(ZIP))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    main()
