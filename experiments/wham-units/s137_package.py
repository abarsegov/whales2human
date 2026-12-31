"""Package the S137 frozen synthetic inputs, calculations and audit."""
import hashlib,json,zipfile,shutil,sys
from pathlib import Path

P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
OUT=P.parent/'outputs'
ZIP=OUT/'peleng-s137.zip'
PIC=OUT/'peleng-s137.png'
COPY=P/'s137-bundle-check'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    assert not any(p.exists() for p in (COPY,PIC,ZIP))
    logs={'examples':'PASS S137 artificial','preflight':'PASS 288 paired inputs',
          'collect':'PASS 288 anonymous rows','lock':'PASS S137 lock',
          'raw':'PASS S137 raw','match':'PASS S137 all-position lock',
          'score':'PASS S137 score','recheck':'PASS S137 primal refit'}
    for name,check in logs.items():
        assert (P/f's137-{name}.log').read_bytes().replace(b'\x00',b'').count(check.encode())==1
    read=lambda n:json.loads((P/n).read_bytes())
    log,match,lock,seal,old=map(read,['s137-ledger.json','s137-match.json','s137-lock.json',
                                     's137-seal.json','s136-lock.json'])
    assert len(old['inputs'])==10 and len(lock['code'])==11 and len(log['outputs'])==4
    pins={**old['inputs'],**lock['code'],**log['outputs'],
          's136_fit.py':old['code']['s136_fit.py'],'s136-lock.json':match['baseline'],
          's136-ledger.json':'3fd327ea1e65a4f9c3b8b6d60a7c3a46b4f7aae3628963c4104979dea9af29d1',
          's136-matrices.npy':old['matrices'],'s137-events.npz':lock['events'],
          's137-preflight.json':seal['preflight'],'s137-truth.json':seal['truth'],
          's137-seal.json':lock['seal'],'s137-lock.json':match['lock'],
          's137-detectors.csv':match['detectors'],'s137-similarity.npy':match['similarity'],
          's137-match.json':log['match'],'s137-ledger.json':'73a1cd56a20b2e58e73be4a2b77da0c945f32bfeab976d21fa3e13eca5ec2795'}
    pins['s137_recheck.py']=read('s137-audit.json')['sha256_recheck']
    files=list(pins)+['s137-recovery.md','s137-status.md','s137-readme-ru.md','s137_package.py','s137-plot.ps1',
                      's137-figure.png','s137-audit.json']
    assert len(files)==len(set(files))==46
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
    shutil.copyfile(COPY/'s137-figure.png',PIC)
    assert sha(PIC)==hashes['s137-figure.png']
    size=sum(f.stat().st_size for f in (*P.glob('s137*'),*COPY.rglob('*'),ZIP,PIC) if f.is_file())
    assert size<=5*2**30
    print('PASS S137 files',len(files)+1,'retained',size,'bytes')
    print(ZIP.name,ZIP.stat().st_size,sha(ZIP))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    main()
