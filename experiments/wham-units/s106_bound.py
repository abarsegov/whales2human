"""S106 post-run order bound. Summary counts only. No refit or threshold search."""
from pathlib import Path
import csv,math,hashlib,json,itertools,sys,io
BASE=Path(__file__).resolve().parent
LEDGER='0dbce4d7aada7bf8e5685b51ea0568077d56b26f5054f3ffeeafe872543e94ee'


def cap(p,n,twice):
    assert p>0 and n>0 and 0<=twice<=2*p*n
    deficit=min(twice,2*p*n-twice)
    # At most max(p,n) pair losses per wrong sign. Allow both orientations.
    m=2*max(p,n)
    e=(deficit+m-1)//m
    return e,p+n-e


def fixtures():
    # Check all weak score orders over a three-level alphabet for a small fixed label set.
    for s in itertools.product(range(3),repeat=6):
        twice=sum(2*int(a>b)+int(a==b) for a in s[:2] for b in s[2:])
        _,maximum=cap(2,4,twice)
        for cut in range(4):
            ok=sum(x>=cut for x in s[:2])+sum(x<cut for x in s[2:])
            assert max(ok,6-ok)<=maximum
    assert cap(2,4,16)==cap(2,4,0)==(0,6)


def main(check):
    fixtures()
    book=(BASE/'s106-ledger.json').read_bytes()
    assert hashlib.sha256(book).hexdigest()==LEDGER
    data=(BASE/'s106-summary.csv').read_bytes()
    assert hashlib.sha256(data).hexdigest()==json.loads(book)['outputs']['s106-summary.csv']
    out=[]
    for row in csv.DictReader(io.StringIO(data.decode())):
        if row['panel']!='all':
            continue
        total=int(row['central'])
        p=int(row['positive'])
        n=total-p
        value=2*p*n*float(row['auc'])
        twice=round(value)
        assert abs(value-twice)<1.e-7
        errors,hits=cap(p,n,twice)
        out.append(dict(arm=row['arm'],fold=row['fold'],k=row['k'],positive=p,negative=n,
            twice_concordant=twice,min_errors=errors,max_correct=hits,max_rate=hits/total,
            excludes_80=int(5*hits<4*total)))
    assert len(out)==42
    buf=io.StringIO()
    w=csv.DictWriter(buf,fieldnames=list(out[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(out)
    path=BASE/'s106-bound.csv'
    if check:
        assert path.read_bytes()==buf.getvalue().encode()
    else:
        with path.open('xb') as f:
            f.write(buf.getvalue().encode())
    print('PASS S106 analytical monotone ceiling',len(out),'rows')


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Use assertions')
    main('--check' in sys.argv)
