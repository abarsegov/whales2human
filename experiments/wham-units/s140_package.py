"""Package the S140 frozen synthetic inputs, calculations and audit."""
import hashlib,json,zipfile,shutil,sys
from pathlib import Path

P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
OUT=P.parent/'outputs'
ZIP=OUT/'peleng-s140.zip'
PIC=OUT/'peleng-s140.png'
COPY=P/'s140-bundle-check'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    assert not any(p.exists() for p in (COPY,PIC,ZIP))
    logs={'examples':'PASS S140 pure','extract':'PASS S140 crossed cells','raw':'PASS S140 raw clocks',
          'fit':'PASS S140 sealed predictions','score':'PASS S140 score','verify':'PASS S140 direct refit'}
    for name,check in logs.items():
        assert (P/f's140-{name}.log').read_bytes().replace(b'\x00',b'').count(check.encode())==1
    read=lambda n:json.loads((P/n).read_bytes())
    log,lock,cells=map(read,['s140-ledger.json','s140-lock.json','s140-cell-lock.json'])
    assert len(cells['inputs'])==21 and len(cells['code'])==9 and len(log['outputs'])==6
    pins={**cells['inputs'],**cells['code'],**log['outputs'],
          's140-lock.json':log['lock'],'s140-ledger.json':'83c939f02c507dd6ce49f6d3f1291bebb60109c905acc16f4d94c43037e03199',
          's140-cell-lock.json':lock['cells'],'s140-cells.npz':cells['cells'],
          's140-scales.npz':lock['scales'],'s140-predictions.npy':lock['predictions']}
    files=list(pins)+['s140-status.md','s140-readme-ru.md','s140_package.py','s140-plot.ps1',
                      's140-figure.png','s140-audit.json']
    assert len(files)==len(set(files))==48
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
    shutil.copyfile(COPY/'s140-figure.png',PIC)
    assert sha(PIC)==hashes['s140-figure.png']
    size=sum(f.stat().st_size for f in (*P.glob('s140*'),*COPY.rglob('*'),ZIP,PIC) if f.is_file())
    assert size<=4*2**30
    print('PASS S140 files',len(files)+1,'retained',size,'bytes')
    print(ZIP.name,ZIP.stat().st_size,sha(ZIP))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    main()
