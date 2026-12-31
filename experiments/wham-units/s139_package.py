"""Package the S139 frozen synthetic inputs, calculations and audit."""
import hashlib,json,zipfile,shutil,sys
from pathlib import Path

P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
OUT=P.parent/'outputs'
ZIP=OUT/'peleng-s139.zip'
PIC=OUT/'peleng-s139.png'
COPY=P/'s139-bundle-check'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    assert not any(p.exists() for p in (COPY,PIC,ZIP))
    logs={'examples':'PASS S139 strict','fit':'PASS S139 sealed predictions',
          'score':'PASS S139 score','verify':'PASS S139 direct refit'}
    for name,check in logs.items():
        assert (P/f's139-{name}.log').read_bytes().replace(b'\x00',b'').count(check.encode())==1
    read=lambda n:json.loads((P/n).read_bytes())
    log,lock=map(read,['s139-ledger.json','s139-lock.json'])
    assert len(lock['inputs'])==15 and len(lock['code'])==5 and len(log['outputs'])==5
    pins={**lock['inputs'],**lock['code'],**log['outputs'],
          's139-lock.json':log['lock'],'s139-ledger.json':'2e28c699c786b43f071f0aa85e6f657f3bc9f289c35de206a98d8160ac7e31a5',
          's139-support.csv':lock['support'],'s139-predictions.npy':lock['predictions']}
    files=list(pins)+['s139-status.md','s139-readme-ru.md','s139_package.py','s139-plot.ps1',
                      's139-figure.png','s139-audit.json']
    assert len(files)==len(set(files))==35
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
    shutil.copyfile(COPY/'s139-figure.png',PIC)
    assert sha(PIC)==hashes['s139-figure.png']
    size=sum(f.stat().st_size for f in (*P.glob('s139*'),*COPY.rglob('*'),ZIP,PIC) if f.is_file())
    assert size<=2*2**30
    print('PASS S139 files',len(files)+1,'retained',size,'bytes')
    print(ZIP.name,ZIP.stat().st_size,sha(ZIP))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    main()
