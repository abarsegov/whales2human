"""DE-03. One selected sw15_061 pair. No localization or response inference."""
from contextlib import redirect_stdout
import io
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
import depth_envelope as de

PINS = ('3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861',
        'be609b63d2a8ba9a4d7e23b41a7eacd070009fd6d3e4eaf0a24536f62df9caa2')
NS = 10**9
SAMPLE = NS//10
START = 19160
DAY = 'sw15_061'


def pressure(paths):
    result = []
    for k,(path,pin) in enumerate(zip(paths,PINS,strict=True)):
        assert sha256(path.read_bytes()).hexdigest()==pin
        m = loadmat(path,variable_names=['p','fs'],squeeze_me=True)
        assert m['fs']==10 and m['p'].ndim==1
        z = np.asarray(m['p'],dtype=float)
        result.append(z[:268000] if k==0 else z)
    return result


def window(z, t, ceil):
    start = (t+(SAMPLE-1)*ceil)//SAMPLE
    values = z[start:start+100]
    assert start >= 0 and len(values)==100 and np.isfinite(values).all()
    return values


def audit(ref, records, traces, shift):
    print('second tag clock shift',shift,'s')
    offsets = [0,383384*10**7+shift*NS]
    true_start = [START*NS-x for x in offsets]
    b,c = traces
    for z,t in zip(traces,true_start):
        for left in range(-20,40,10):
            for rounding in (0,1):
                window(z,t+left*NS,rounding)
    rows = list(ref.cases(records, shift=shift))
    indices = [i for i,x in enumerate(rows) if x[:3]==(DAY,'bc',START)]
    marks = [{row:(t,z) for t,z,row in records[DAY+tag]} for tag in 'bc']
    observed = None
    if indices:
        i, = indices
        row = rows[i]
        q,y,*cols = np.array([v[7:] for v in rows]).T
        test = np.array([v[0]==DAY for v in rows])
        base = ref.forecast(np.array(cols).T,y,q,~test,test)[0][sum(test[:i])]
        axis = int(row[9+9])
        observed = y[i]
        residual = observed-base
        print('rows', *row[3:7], 'axis',axis,'history %.6f target %.6f residual %+.6f fixed change %+.6f'%
              (base,observed,residual,.5*q[i]))
        if shift in [0,-2]:
            assert abs(residual-({0:-4.8328212,-2:-5.7925752}[shift]))<1e-6
        for j,k in enumerate(row[3:5]):
            t,z = marks[j][k]
            val = traces[j][t//SAMPLE]
            assert abs(z-row[9+6+j])<1e-8
            print('history','bc'[j], 'mark %.4f pressure %.4f delta %+.4f'%(z,val,val-z))
        (a,_),(d,_) = [marks[1][v] for v in row[5:7]]
        speed = axis*(c[d//SAMPLE]-c[a//SAMPLE])*10*NS/(d-a)
        print('at scored times pressure %.6f delta %+.6f'%(speed,speed-observed))
    else:
        assert shift==2
        axis = int(np.sign(b[(true_start[0]+30*NS-1)//SAMPLE]-c[(true_start[1]+30*NS-1)//SAMPLE]))
        print('not scored, pressure axis',axis)
    assert abs(axis)==1
    print('c bins at', *(int(x) for x in range(-20,40,10)))
    for ceil in (0,1):
        windows = [window(c,true_start[1]+j*NS,ceil) for j in range(-20,40,10)]
        dx = np.arange(100)/10-4.95
        endpoints = np.array([axis*(v[-1]-v[0])*100/99 for v in windows])
        slope = np.array([axis*10*(dx@(v-v.mean()))/(dx@dx) for v in windows])
        prefix = ('floor','ceiling')[ceil]
        for name,vec in [('ends',endpoints),('slope',slope)]:
            print(prefix,name,*(('%+.4f'%v) for v in vec))
            if observed is not None:
                delta = vec[-1]-base
                print('  pressure residual %+.5f same sign and >= half'%delta,
                      bool(residual*delta>0 and abs(delta)>=.5*abs(residual)))
    print()


def main(table,program,*paths):
    if not __debug__:
        raise RuntimeError('requires assertions')
    ref = de.reference(program)
    with redirect_stdout(io.StringIO()):
        records = ref.load(table)
    z = pressure(paths)
    print('S06 and S429C hashes agree')
    for j in (0,10):
        ts = [t for t,_,_ in records[DAY+'b'] if (START+j)*NS <= t < (START+j+10)*NS]
        gaps = np.diff(ts)/NS
        print('bin',j,'count',len(ts),'median %.6f'%np.median(gaps),'gaps',*('%.5f'%v for v in gaps))
    for shift in [0,-2,2]:
        audit(ref,records,z,shift)
    print('all checks passed')


if __name__ == '__main__':
    main(*map(Path,sys.argv[1:]))
