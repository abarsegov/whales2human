"""Package S102 compact event-level replay. Original frames and weights excluded."""
import hashlib,json,zipfile,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT.parent/'outputs'
ARCH=OUT/'peleng-s102.zip'
PIC=OUT/'peleng-s102.png'
COPY=ROOT/'s102-bundle-check'
CAL=OUT/'peleng-s102-calibration.png'


def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda:f.read(2**20),b''):
            h.update(block)
    return h.hexdigest()


def main():
    assert not any(f.exists() for f in (ARCH,PIC,COPY,CAL))
    pre=json.loads((ROOT/'s102-preflight.json').read_bytes())
    lock=json.loads((ROOT/'s102-lock.json').read_bytes())
    ledger=json.loads((ROOT/'s102-ledger.json').read_bytes())
    files=list(pre['scripts'])+list(ledger['files'])+[
        's102-preflight.json','s102-seal.json','s102-lock.json','s102-ledger.json','s102-truth.json',
        's102-blind.npz','s102-events.npz','s102_raw.py','s102_verify.py','s102-prefix.jsonl',
        's80_source.py','s59_source.py','s102-resolution.md','s102_resolution.py','s102_package.py',
        's102-calibration-plan.md','s102_calibration.py','s102_calcheck.py','s102-calibration.json',
        's102-calibration.md','s102-calplot.ps1','s102-calibration.png',
        's102-stop.json','s102_stop.py','s102_diagnose.py','s102_fields.py','s102-diagnosis.json','s102-noise-erratum.csv',
        's102-status.md','s102-readme-ru.md','s102-plot.ps1','s102-figure.png']
    assert len(files)==len(set(files))==48
    hashes={f:digest(ROOT/f) for f in files}
    for n,v in {**pre['scripts'],**ledger['files']}.items():
        assert hashes[n]==v
    assert hashes['s102-prefix.jsonl']==pre['prefix']
    assert hashes['s102-lock.json']==ledger['lock'] and hashes['s102-truth.json']==ledger['truth']
    for n,k in [('seal.json','seal'),('preflight.json','preflight'),('events.npz','events'),('blind.npz','predictions')]:
        assert hashes['s102-'+n]==lock[k]
    assert digest(ROOT/'s102-calibration.json')=='2430ce50d7272751bd1d13fc3246086588d80fd9898d905c0d6c9a86006f488d'
    for file,value in json.loads((ROOT/'s102-calibration.json').read_bytes())['inputs'].items():
        assert hashes[file]==value
    stop=json.loads((ROOT/'s102-stop.json').read_bytes())
    assert stop['registered_result']=='STOP' and not stop['validation_claim']
    assert stop['original_failure_log_sha256']==digest(ROOT/'s102-verify.log')
    assert hashes['s102_verify.py']==stop['original_verifier_sha256']
    assert hashes['s102-ledger.json']==stop['ledger_sha256']
    diag=json.loads((ROOT/'s102-diagnosis.json').read_bytes())
    assert diag['post_stop_only'] and diag['corrected_noise']==hashes['s102-noise-erratum.csv']
    logs=dict(fields='PASS S102 future reporter',calibration='PASS S102 calibration',calcheck='PASS S102 calibration replay',
              resolution='PASS S102 sign bound',examples='PASS S102 theory',preflight='PASS 960 paired',collect='PASS 960 anonymous',
              lock='PASS S102 blind',score='PASS S102 registered',raw='PASS S102 raw',stop='PASS S102 original audit STOP',
              diagnose='PASS S102 forensic check only')
    for name,record in logs.items():
        assert (ROOT/('s102-'+name+'.log')).read_bytes().replace(b'\0',b'').count(record.encode())==1
    with zipfile.ZipFile(ARCH,'x',compression=zipfile.ZIP_DEFLATED) as z:
        for n in files:
            z.write(ROOT/n,n,compress_type=zipfile.ZIP_STORED if n.endswith('.npz') else zipfile.ZIP_DEFLATED)
        z.writestr('sha256.json',json.dumps(hashes,indent=2))
    with zipfile.ZipFile(ARCH) as z:
        assert z.namelist()==files+['sha256.json'] and z.testzip() is None
        z.extractall(COPY)
    assert json.loads((COPY/'sha256.json').read_text())==hashes=={f:digest(COPY/f) for f in files}
    shutil.copyfile(COPY/'s102-figure.png',PIC)
    assert digest(PIC)==hashes['s102-figure.png']
    shutil.copyfile(COPY/'s102-calibration.png',CAL)
    assert digest(CAL)==hashes['s102-calibration.png']
    size=sum(p.stat().st_size for p in (*ROOT.glob('s102*'),*COPY.iterdir(),ARCH,PIC,CAL) if p.is_file())
    assert size<=8*2**30
    print('PASS',len(files)+1,'verified files. Total bytes',size)
    print(ARCH.name,ARCH.stat().st_size,digest(ARCH))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    main()
