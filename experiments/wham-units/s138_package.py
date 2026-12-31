"""Preserve S138 preflight rejection, control scripts and scalar witnesses."""
import hashlib,json,zipfile,shutil,sys
from pathlib import Path

P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
OUT=P.parent/'outputs'
ZIP=OUT/'peleng-s138.zip'
PIC=OUT/'peleng-s138.png'
COPY=P/'s138-bundle-check'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    assert not any(p.exists() for p in (COPY,PIC,ZIP))
    assert not any(P.glob('s138-chunk-*'))
    assert not any((P/n).exists() for n in ('s138-start.json','s138-seal.json','s138-ledger.json','s138-lock.json'))
    for key in ('diagnose','witness'):
        assert (P/f's138-{key}.log').read_bytes().replace(b'\x00',b'').count(b'PASS S138 ')==1
    data=json.loads((P/'s138-diagnostic.json').read_bytes())
    pins={**data['pins'],**data['checks'],**data['scalar_tables'],'s138-diagnostic.json':'961450a6f743549ca14425e0d10b3bbda4780447e901c0249a21bf06d90c2b57'}
    from s138_common import pins as code
    check=code()
    assert len(check)==11 and check['s138-plan.md']=='c87c6c3bcfb5f97017641c30ad0add2ef7b9e192ef6553dfa39081845808a70d'
    pins.update(check)
    files=list(pins)+['s138-status.md','s138-readme-ru.md','s138_package.py','s138-plot.ps1',
                      's138-figure.png']
    assert len(files)==len(set(files))==24
    assert all(Path(n).name==n and n.startswith('s') for n in files)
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
    shutil.copyfile(COPY/'s138-figure.png',PIC)
    assert sha(PIC)==hashes['s138-figure.png']
    size=sum(f.stat().st_size for f in (*P.glob('s138*'),*COPY.rglob('*'),ZIP,PIC) if f.is_file())
    assert size<=20*2**20
    print('PASS S138 files',len(files)+1,'retained',size,'bytes')
    print(ZIP.name,ZIP.stat().st_size,sha(ZIP))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    main()
