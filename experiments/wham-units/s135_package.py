"""Package the S135 frozen synthetic inputs, calculations and audit."""
import hashlib,json,zipfile,shutil,sys
from pathlib import Path

P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
OUT=P.parent/'outputs'
ZIP=OUT/'peleng-s135.zip'
PIC=OUT/'peleng-s135.png'
COPY=P/'s135-bundle-check'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    assert not any(p.exists() for p in (COPY,PIC,ZIP))
    logs={'examples':'PASS S135 paired errors','preflight':'PASS 288 paired inputs',
          'collect':'PASS 288 anonymous rows','lock':'PASS S135 lock',
          'raw':'PASS S135 raw','score':'PASS S135 evaluation','verify':'PASS S135 independent'}
    for name,check in logs.items():
        assert (P/f's135-{name}.log').read_bytes().replace(b'\x00',b'').count(check.encode())==1
    read=lambda n:json.loads((P/n).read_bytes())
    prior=P/'s131-bundle-check'/'sha256.json'
    assert sha(prior)=='e883301df875665a10ce4b1ba66739f908d42674f2e794f2765063d4df97d429'
    inputs=json.loads(prior.read_bytes())
    log=read('s135-ledger.json')
    lock=read('s135-lock.json')
    seal=read('s135-seal.json')
    assert inputs['s131-ledger.json']==log['inputs']['s131-ledger.json']
    assert log['inputs']['s134-ledger.json']==sha(P/'s134-ledger.json')
    pins={**inputs,**log['inputs'],**lock['code'],**log['outputs'],
          's134-events.csv':read('s134-ledger.json')['outputs']['s134-events.csv'],
          's135-lock.json':log['lock'],'s135-ledger.json':'e4f54cfa6c3da1f65dcd2f66a4bc6f684f2408292ff9ca79e5299ba7f3f2c85e',
          's135-seal.json':lock['seal'],'s135-truth.json':seal['truth'],
          's135-preflight.json':seal['preflight'],'s135-observations.npz':lock['observations'],
          's135-ranks.npy':lock['ranks']}
    assert set(log['outputs'])=={'s135-'+name+'.csv' for name in
          ('detectors','primary','pairs','draws','reference')}|{'s135-scores.npy','s135-gates.json'}
    assert len(inputs)==44 and len(lock['code'])==10
    files=list(pins)+['s135-status.md','s135-readme-ru.md','s135_package.py','s135-plot.ps1',
                      's135-figure.png','s135-audit.json','s135-interpretation.md']
    assert len(files)==len(set(files))==78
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
    shutil.copyfile(COPY/'s135-figure.png',PIC)
    assert sha(PIC)==hashes['s135-figure.png']
    size=sum(f.stat().st_size for f in (*P.glob('s135*'),*COPY.rglob('*'),ZIP,PIC) if f.is_file())
    assert size<=5*2**30
    print('PASS S135 files',len(files)+1,'retained',size,'bytes')
    print(ZIP.name,ZIP.stat().st_size,sha(ZIP))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    main()
