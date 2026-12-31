"""Package the S136 frozen synthetic inputs, calculations and audit."""
import hashlib,json,zipfile,shutil,sys
from pathlib import Path

P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
OUT=P.parent/'outputs'
ZIP=OUT/'peleng-s136.zip'
PIC=OUT/'peleng-s136.png'
COPY=P/'s136-bundle-check'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    assert not any(p.exists() for p in (COPY,PIC,ZIP))
    logs={'examples':'PASS S136 synthetic ties','fit':'PASS S136 sealed shuffled scores',
          'score':'PASS S136 comparison','verify':'PASS S136 primal refit'}
    for name,check in logs.items():
        assert (P/f's136-{name}.log').read_bytes().replace(b'\x00',b'').count(check.encode())==1
    read=lambda n:json.loads((P/n).read_bytes())
    log,lock=map(read,['s136-ledger.json','s136-lock.json'])
    assert len(lock['inputs'])==10 and len(lock['code'])==5 and len(log['outputs'])==6
    pins={**lock['inputs'],**lock['code'],**log['outputs'],
          's136-lock.json':log['lock'],'s136-ledger.json':'3fd327ea1e65a4f9c3b8b6d60a7c3a46b4f7aae3628963c4104979dea9af29d1',
          's136-support.csv':lock['support'],'s136-matrices.npy':lock['matrices']}
    files=list(pins)+['s136-status.md','s136-readme-ru.md','s136_package.py','s136-plot.ps1',
                      's136-figure.png','s136-audit.json']
    assert len(files)==len(set(files))==31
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
    shutil.copyfile(COPY/'s136-figure.png',PIC)
    assert sha(PIC)==hashes['s136-figure.png']
    size=sum(f.stat().st_size for f in (*P.glob('s136*'),*COPY.rglob('*'),ZIP,PIC) if f.is_file())
    assert size<=1536*2**20
    print('PASS S136 files',len(files)+1,'retained',size,'bytes')
    print(ZIP.name,ZIP.stat().st_size,sha(ZIP))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    main()
