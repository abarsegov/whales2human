"""S104 post-run geometry of sealed energy fractions. No inference or refitting."""
import csv,hashlib,io,json,math,statistics,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
LEDGER='079125fd995562043992198f57a06290bc42fe4906d0d824524c926749ec6af9'


def bounds(f,g):
    assert 0<=f<=1 and 0<=g<=1
    contrast=math.sqrt(f)
    full=math.sqrt(f*g)+math.sqrt((1-f)*(1-g))
    # Verify by unit-vector angles against the common subspace.
    alt=math.cos(math.asin(math.sqrt(f))-math.asin(math.sqrt(g)))
    assert abs(full-alt)<1.e-12
    return contrast,full


def main(check):
    assert bounds(0,1)==(0,0) and bounds(1,1)==(1,1)
    assert abs(bounds(.2,.2)[1]-1)<1.e-15
    ledger=(ROOT/'s104-ledger.json').read_bytes()
    assert hashlib.sha256(ledger).hexdigest()==LEDGER
    data=(ROOT/'s104-draws.csv').read_bytes()
    assert hashlib.sha256(data).hexdigest()==json.loads(ledger)['outputs']['s104-draws.csv']
    vals={(r['bank'],r['fold'],r['arm'],int(r['draw'])):float(r['fraction'])
          for r in csv.DictReader(io.StringIO(data.decode()))}
    assert len(vals)==768
    lines=[]
    for bank in ('102','99'):
        for r in '01':
            for arm in ['H','P','J','D','K','U','T','L0']:
                pairs=[bounds(vals[bank,r,arm,i],vals[bank,r,'L0',i]) for i in range(24)]
                item=dict(bank=bank,fold=r,arm=arm)
                for col,terms in zip(('contrast','full'),zip(*pairs)):
                    item[col+'_min']=min(terms)
                    item[col+'_median']=statistics.median(terms)
                    item[col+'_max']=max(terms)
                lines.append(item)
    s=io.StringIO()
    writer=csv.DictWriter(s,fieldnames=list(lines[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(lines)
    p=ROOT/'s104-geometry.csv'
    if check:
        assert p.read_bytes()==s.getvalue().encode()
    else:
        with p.open('xb') as f:
            f.write(s.getvalue().encode())
    print('PASS S104 post-run geometry',len(lines),hashlib.sha256(p.read_bytes()).hexdigest())


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Use assertions')
    main('--check' in sys.argv)
