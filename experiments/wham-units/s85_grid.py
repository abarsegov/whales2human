"""S85. Generator-only check of the digital delay grid and a smooth witness."""
from pathlib import Path
from fractions import Fraction
import hashlib,json,math,sys,time
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
PINS={'s80_source.py':'51ef75e806556eea926d500ff01d1562ee13e3fe3bcaf7c8501e556f8784e5da',
      's59_source.py':'dccb3bfafc10e0ba274e14d71f7258a2d82c3e1fe33ca09815dc4112d90d0c95'}
RESULT=ROOT/'s85-grid.json'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def equal_bits(x,y):
    assert x.dtype==y.dtype==np.float64 and x.shape==y.shape
    return x.tobytes(order='C')==y.tobytes(order='C')


def evaluate():
    assert all(sha(ROOT/k)==h for k,h in PINS.items())
    from s80_source import parameters,delays,curves
    # pi > 3 and e > 2.7. Twice the smallest tanh argument is above 51.
    assert 2*Fraction(10,27)**51<Fraction(1,2**54)
    a=math.sqrt(899/2700)
    slope=256*math.pi
    pattern=np.array([-1.,1.,1.,-1.])
    counts=dict(recordings=0,events=0,directEqual=0,rmsEqual=0,sharpDistinct=0)
    sizes=set()
    for draw in range(24):
        for receiver in range(2):
            z=parameters(draw,receiver)[1]
            u=z[2]
            assert np.array_equal(np.sort(u),np.arange(-29,30,2)/30)
            match=delays(draw,z)[1]
            assert equal_bits(match,80*(a*np.sign(u))[:,None]*pattern)
            y=np.tanh(slope*u)
            direct=a*y
            norm=y*math.sqrt((899/2700)/np.mean(y*y))
            counts['recordings']+=1
            counts['events']+=len(u)
            counts['directEqual']+=int(equal_bits(80*direct[:,None]*pattern,match))
            counts['rmsEqual']+=int(equal_bits(80*norm[:,None]*pattern,match))
            sharp=curves(u)[0]
            counts['sharpDistinct']+=int(not equal_bits(80*sharp[:,None]*pattern,match))
            sizes.add((len(np.unique(y)),len(np.unique(sharp))))
    b=1/1024
    points=np.array([-b,b])
    separation=np.abs(a*np.sign(points)-a*np.tanh(slope*points))
    guarantee=a-a*slope*b
    assert np.all(separation>guarantee) and guarantee>0
    assert math.isclose(float(separation.min()),a*(1-math.tanh(math.pi/4)),abs_tol=1e-15)
    return dict(files={**PINS,**{n:sha(ROOT/n) for n in ('s85-plan.md','s85_grid.py')}},
                counts=counts,distinct=sorted([list(v) for v in sizes]),
                grid=dict(amplitude=a,upperRelative=2*math.exp(-2*slope/30),
                          halfSpacingBelowOne=2.**-54,minimumExactSlope=30*a),
                probe=dict(radius=b,witnessGap=float(separation.min()),slopeCap=a*slope,
                           guaranteedMaxGap=guarantee),numpy=np.__version__)


def main(check):
    start=time.process_time()
    assert check or not RESULT.exists()
    result=evaluate()
    if check:
        assert json.loads(RESULT.read_text())==result
    else:
        with RESULT.open('x',encoding='utf8',newline='') as f:
            json.dump(result,f,indent=2,allow_nan=False)
    print('Grid',result['counts'],result['distinct'],flush=True)
    assert result['counts']==dict(recordings=48,events=1440,directEqual=48,rmsEqual=48,sharpDistinct=48)
    assert all(x==2 and y>2 for x,y in result['distinct'])
    print('PASS generator and design bounds',sha(RESULT),'CPU',round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main(bool(sys.argv[1:]))
