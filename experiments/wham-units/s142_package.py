"""Package the complete S142 graph workflow, including the S131 and S135 event banks."""
from pathlib import Path
import hashlib,json,zipfile,shutil,sys
P=Path(__file__).resolve().parent
OUT=P.parent/'outputs'
ZIP=OUT/'peleng-s142.zip'
PIC=OUT/'peleng-s142.png'
COPY=P/'s142-bundle-check'


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    assert not any(p.exists() for p in (COPY,PIC,ZIP))
    for stage,line in [('examples','copies'),('graph','locked 1152'),('audit','detector summaries'),
                       ('score','score'),('verify','alternate projection')]:
        raw=(P/f's142-{stage}.log').read_bytes().replace(b'\x00',b'')
        assert raw.count(('PASS S142 '+line).encode())==1
    load=lambda n:json.loads((P/n).read_bytes())
    ledger=load('s142-ledger.json')
    lock=load('s142-lock.json')
    assert len(lock['inputs'])==12 and len(lock['code'])==6 and len(ledger['outputs'])==6
    pins={**lock['inputs'],**lock['code'],**ledger['outputs'],'s142-lock.json':ledger['lock'],
          's142-ledger.json':'adb3d43feca2290ea95ce024154205c020e726c02f5ec40fe0c898ff4dbcc418','s142-graphs.npz':lock['graphs'],'s142-support.csv':lock['support']}
    files=[*pins,'s142-status.md','s142-readme-ru.md','s142-plot.ps1','s142-figure.png',
           's142_package.py','s142-audit.json']
    assert len(files)==len(set(files))==34 and all(Path(n).name==n and n.startswith('s') for n in files)
    hashes={n:digest(P/n) for n in files}
    assert all(hashes[n]==h for n,h in pins.items())
    with zipfile.ZipFile(ZIP,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=1) as z:
        for n in files:
            z.write(P/n,n)
        z.writestr('sha256.json',json.dumps(hashes,indent=2))
    with zipfile.ZipFile(ZIP) as z:
        assert z.namelist()==files+['sha256.json'] and z.testzip() is None
        z.extractall(COPY)
    assert hashes==json.loads((COPY/'sha256.json').read_bytes())=={n:digest(COPY/n) for n in files}
    shutil.copyfile(COPY/'s142-figure.png',PIC)
    assert digest(PIC)==hashes['s142-figure.png']
    total=sum(f.stat().st_size for f in (*P.glob('s142*'),*COPY.rglob('*'),PIC,ZIP) if f.is_file())
    assert total<3*2**30
    print('PASS S142 files',len(files)+1,'retained',total,'bytes')
    print(ZIP.name,ZIP.stat().st_size,digest(ZIP))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    main()
