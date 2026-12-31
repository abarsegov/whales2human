"""Package only the S129 proof, two checks and illustration."""
import hashlib,json,zipfile,shutil
from pathlib import Path

P=Path(__file__).resolve().parent
OUT=P.parent/'outputs'
ZIP=OUT/'peleng-s129.zip'
PIC=OUT/'peleng-s129.png'
COPY=P/'s129-bundle-check'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    assert not any(p.exists() for p in (COPY,PIC,ZIP))
    for name,check in [('exact','PASS S129 adaptive'),('verify2','PASS S129 independent')]:
        assert (P/f's129-{name}.log').read_bytes().replace(b'\x00',b'').count(check.encode())==1
    base=json.loads((P/'s129-ledger.json').read_bytes())
    files=[*base['sha256'],'s129-status.md','s129-readme-ru.md','s129-ledger.json','s129_package.py','s129-figure.png']
    assert len(files)==len(set(files))==12 and all(Path(n).name==n and n.startswith('s129') for n in files)
    hashes={n:sha(P/n) for n in files}
    assert all(hashes[n]==h for n,h in base['sha256'].items())
    with zipfile.ZipFile(ZIP,'x',compression=zipfile.ZIP_DEFLATED) as z:
        for name in files:
            z.write(P/name,name)
        z.writestr('sha256.json',json.dumps(hashes,indent=2))
    with zipfile.ZipFile(ZIP) as z:
        assert z.namelist()==files+['sha256.json'] and z.testzip() is None
        z.extractall(COPY)
    assert hashes==json.loads((COPY/'sha256.json').read_bytes())=={n:sha(COPY/n) for n in files}
    shutil.copyfile(COPY/'s129-figure.png',PIC)
    assert sha(PIC)==hashes['s129-figure.png']
    size=sum(f.stat().st_size for f in (*P.glob('s129*'),*COPY.rglob('*'),ZIP,PIC) if f.is_file())
    assert size<=16*2**20
    print('PASS S129 files',len(files)+1,'retained',size,'bytes')
    print(ZIP.name,ZIP.stat().st_size,sha(ZIP))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    main()
