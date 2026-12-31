"""Package the S131 frozen synthetic inputs, calculations and audit."""
import hashlib,json,zipfile,shutil,sys
from pathlib import Path

P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from s131_common import COMPACT
OUT=P.parent/'outputs'
ZIP=OUT/'peleng-s131.zip'
PIC=OUT/'peleng-s131.png'
COPY=P/'s131-bundle-check'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    assert not any(p.exists() for p in (COPY,PIC,ZIP))
    logs={'examples':'PASS S131 fixtures','preflight':'PASS 288 paired inputs',
          'collect':'PASS 288 anonymous rows','lock':'PASS S131 lock',
          'raw':'PASS S131 raw','score':'PASS S131 evaluation','verify':'PASS S131 independent'}
    for name,check in logs.items():
        assert (P/f's131-{name}.log').read_bytes().replace(b'\x00',b'').count(check.encode())==1
    read=lambda n:json.loads((P/n).read_bytes())
    refs=read('s131-inputs.json')
    lock=read('s131-lock.json')
    seal=read('s131-seal.json')
    log=read('s131-ledger.json')
    pins={**{k:refs[k] for k in COMPACT},**lock['code'],**log['outputs'],
          's131-lock.json':log['lock'],'s131-ledger.json':'5fbd56fc30decd9528f92a6227bf1b70505c84e160993766e736de91b36cbddb',
          's131-seal.json':lock['seal'],'s131-truth.json':seal['truth'],
          's131-preflight.json':seal['preflight'],'s131-observations.npz':lock['observations'],
          's131-ranks.npy':lock['ranks']}
    files=list(pins)+['s131-status.md','s131-readme-ru.md','s131_package.py','s131-plot.ps1',
                      's131-figure.png','s131-audit.json']
    assert len(files)==len(set(files)) and 40<=len(files)<=48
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
    shutil.copyfile(COPY/'s131-figure.png',PIC)
    assert sha(PIC)==hashes['s131-figure.png']
    size=sum(f.stat().st_size for f in (*P.glob('s131*'),*COPY.rglob('*'),ZIP,PIC) if f.is_file())
    assert size<=5*2**30
    print('PASS S131 files',len(files)+1,'retained',size,'bytes')
    print(ZIP.name,ZIP.stat().st_size,sha(ZIP))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    main()
