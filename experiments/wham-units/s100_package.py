"""Archive the S100 stop evidence. Never evaluate a study input."""
from pathlib import Path
import json,hashlib,zipfile
ROOT=Path(__file__).resolve().parent
ARCH=ROOT.parent/'outputs'/'peleng-s100.zip'
COPY=ROOT/'s100-bundle-check'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    assert not any(v.exists() for v in (ARCH,COPY))
    stop=json.loads((ROOT/'s100-stop.json').read_bytes())
    assert all(sha(ROOT/n)==v for n,v in {**stop['public'],**stop['private']}.items())
    assert all(not (ROOT/('s100-'+n)).exists() for n in stop['absent'])
    cert=json.loads((ROOT/'s100-certificate.json').read_bytes())
    assert cert['rows']==0 and cert['scores'] is None
    files=list(stop['public'])+['s100-stop.json','s100-certificate.json','s100-sites.csv',
          's100_stop.py','s100_certificate.py','s100_verify.py','s100_raw.py','s100_package.py',
          's100-status.md','s100-readme-ru.md']
    assert len(files)==len(set(files))==21
    hashes={n:sha(ROOT/n) for n in files}
    with zipfile.ZipFile(ARCH,'x',compression=zipfile.ZIP_DEFLATED) as z:
        for n in files:
            z.write(ROOT/n,n)
        z.writestr('sha256.json',json.dumps(hashes,indent=1))
    with zipfile.ZipFile(ARCH) as z:
        assert z.testzip() is None and z.namelist()==files+['sha256.json']
        z.extractall(COPY)
    assert hashes==json.loads((COPY/'sha256.json').read_text())=={n:sha(COPY/n) for n in files}
    print('PASS S100 stop bundle',len(files)+1,ARCH.stat().st_size,sha(ARCH))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    main()
