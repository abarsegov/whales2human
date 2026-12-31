"""Package the S141 frozen synthetic inputs, calculations and audit."""
import hashlib,json,zipfile,shutil,sys
from pathlib import Path

P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
OUT=P.parent/'outputs'
ZIP=OUT/'peleng-s141.zip'
PIC=OUT/'peleng-s141.png'
COPY=P/'s141-bundle-check'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    assert not any(p.exists() for p in (COPY,PIC,ZIP))
    logs={'examples':'PASS S141 pure','extract':'PASS S141 crossed and interpolated','raw':'PASS S141 raw clocks',
          'fit':'PASS S141 sealed predictions','score':'PASS S141 score','verify':'PASS S141 direct refit'}
    for name,check in logs.items():
        assert (P/f's141-{name}.log').read_bytes().replace(b'\x00',b'').count(check.encode())==1
    read=lambda n:json.loads((P/n).read_bytes())
    log,lock,cells=map(read,['s141-ledger.json','s141-lock.json','s141-cell-lock.json'])
    assert len(cells['inputs'])==42 and len(cells['code'])==8 and len(log['outputs'])==4
    pins={**cells['inputs'],**cells['code'],**log['outputs'],
          's141-lock.json':log['lock'],'s141-ledger.json':'62e9bab2ea16d87cf8eb84cd166f95fa09548b019008ee75f6bbcb4759fbe998',
          's141-cell-lock.json':lock['cells'],'s141-cells.npz':cells['cells'],
          's141-predictions.npy':lock['predictions']}
    files=list(pins)+['s141-status.md','s141-readme-ru.md','s141_package.py','s141-plot.ps1',
                      's141-figure.png','s141-audit.json']
    assert len(files)==len(set(files))==65
    assert all(Path(n).name==n and n.startswith('s') for n in files)
    hashes={k:sha(P/k) for k in files}
    assert all(hashes[n]==v for n,v in pins.items())
    with zipfile.ZipFile(ZIP,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=1) as z:
        for name in files:
            z.write(P/name,name)
        z.writestr('sha256.json',json.dumps(hashes,indent=2))
    with zipfile.ZipFile(ZIP) as z:
        assert z.namelist()==files+['sha256.json'] and z.testzip() is None
        z.extractall(COPY)
    assert hashes==json.loads((COPY/'sha256.json').read_bytes())=={n:sha(COPY/n) for n in files}
    shutil.copyfile(COPY/'s141-figure.png',PIC)
    assert sha(PIC)==hashes['s141-figure.png']
    size=sum(f.stat().st_size for f in (*P.glob('s141*'),*COPY.rglob('*'),ZIP,PIC) if f.is_file())
    assert size<=7*2**30
    print('PASS S141 files',len(files)+1,'retained',size,'bytes')
    print(ZIP.name,ZIP.stat().st_size,sha(ZIP))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    main()
