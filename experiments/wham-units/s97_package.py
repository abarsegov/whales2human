"""Package S97 compact event-level replay. Original frames and weights excluded."""
import hashlib,json,zipfile,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT.parent/'outputs'
ARCH=OUT/'peleng-s97.zip'
PIC=OUT/'peleng-s97.png'
COPY=ROOT/'s97-bundle-check'


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    assert not any(f.exists() for f in (ARCH,PIC,COPY))
    read=lambda key:json.loads((ROOT/('s97-'+key+'.json')).read_bytes())
    fit=read('fit')
    ledger=read('ledger')
    native=read('native')
    model=(ROOT/'s97-lock.json').exists()
    files=list(fit['code'])+list(ledger['files'])+[
        's97-fit.json','s97-maps.npz','s97-native.json','s97-acoustic.npz','s97-ledger.json',
        's97_traincheck.py','s97_nativecheck.py','s97_raw.py','s97_verify.py','s97_package.py','s95_guard.py',
        's97-status.md','s97-readme-ru.md','s97-plot.ps1','s97-figure.png']
    logs=dict(examples='PASS S97 frozen',fit='PASS S97 fit',traincheck='PASS S97 training',native='PASS S97 native 240',
              nativecheck='PASS S97 native reconstruction',score='PASS S97 registered',verify='PASS S97 independent')
    if model:
        files.extend(['s97-preflight.json','s97-seal.json','s97-lock.json','s97-truth.json',
                      's97-events.npz','s97-predictions.npz','s97-preflight.sha256'])
        logs.update(preflight='PASS 384 paired',collect='PASS 384 anonymous',lock='PASS S97 blind',raw='PASS S97 raw')
    else:
        files.append('s97-model-stop.json')
    assert len(files)==len(set(files))==(39 if model else 29)
    hashes={f:digest(ROOT/f) for f in files}
    for n,v in {**fit['code'],**ledger['files']}.items():
        assert hashes[n]==v
    assert hashes['s97-native.json']==ledger['native'] and hashes['s97-acoustic.npz']==native['bank']
    assert hashes['s97-fit.json']==ledger['fit']==native['fit'] and hashes['s97-maps.npz']==fit['maps']
    if model:
        pre=read('preflight')
        lock=read('lock')
        assert hashes['s95_guard.py']==pre['pins']['s95_guard.py']
        assert hashes['s97-lock.json']==ledger['model'] and hashes['s97-truth.json']==read('seal')['truth']
        for n,k in [('seal.json','seal'),('preflight.json','preflight'),('events.npz','events'),('predictions.npz','predictions')]:
            assert hashes['s97-'+n]==lock[k]
    else:
        assert hashes['s97-model-stop.json']==ledger['model']
    for name,record in logs.items():
        assert (ROOT/('s97-'+name+'.log')).read_bytes().replace(b'\0',b'').count(record.encode())==1
    with zipfile.ZipFile(ARCH,'x',compression=zipfile.ZIP_DEFLATED) as z:
        for n in files:
            z.write(ROOT/n,n)
        z.writestr('sha256.json',json.dumps(hashes,indent=2))
    with zipfile.ZipFile(ARCH) as z:
        assert z.namelist()==files+['sha256.json'] and z.testzip() is None
        z.extractall(COPY)
    assert json.loads((COPY/'sha256.json').read_text())==hashes=={f:digest(COPY/f) for f in files}
    shutil.copyfile(COPY/'s97-figure.png',PIC)
    assert digest(PIC)==hashes['s97-figure.png']
    size=sum(p.stat().st_size for p in (*ROOT.glob('s97*'),*COPY.iterdir(),ARCH,PIC) if p.is_file())
    assert size<=5*2**30
    print('PASS',len(files)+1,'verified files. Total bytes',size)
    print(ARCH.name,ARCH.stat().st_size,digest(ARCH))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    main()
