"""AP-01. Test a boundary of #1711's sound-blind review. No field records."""
from concurrent.futures import ProcessPoolExecutor
from collections import Counter
from hashlib import sha1
from pathlib import Path
import os
import sys

os.environ.update(OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1', OMP_NUM_THREADS='1')
import numpy as np

ROOT = Path(sys.argv[1]).resolve()
data = (ROOT/'next_approach.py').read_bytes().replace(b'\r\n',b'\n')
assert sha1(b'blob '+str(len(data)).encode()+b'\x00'+data).hexdigest() == '0e4aa1d383fcce4db874ae1d3a5cad5673911991'
sys.path.insert(0,str(ROOT))
import next_approach as a
assert Path(a.__file__).resolve() == ROOT/'next_approach.py'
assert a.BACK==3 and a.WIN==10

CASES = [('relocated20',3,3),('relocated20',4,3),('base',4,3),
         ('relocated10',4,3),('added20',4,3),('relocated20',4,4)]


def relocate(coda,start,pick,seed):
    rng = np.random.default_rng(seed)
    out = coda.copy()
    for i in range(len(start)):
        targets = rng.permutation(np.flatnonzero(pick[i] & ~coda[i]))
        donors = rng.permutation(np.flatnonzero(coda[i] & ~start[i]))
        n = min(len(donors),len(targets))
        out[i,donors[:n]] = False
        out[i,targets[:n]] = True
    np.testing.assert_array_equal(out.sum(axis=1),coda.sum(axis=1))
    assert not np.any(coda & start & ~out)
    return out


def log_moves(near,touch,start,lag):
    ticks = np.arange(near.shape[1])
    age = ticks-np.maximum.accumulate(np.where(start,ticks,-100),axis=1)
    noted = near & (age>=lag)
    begins = a.begins(noted)
    f,k = np.where(begins)
    assert (k>=lag).all() and start[f,k-lag].all() and (age[f,k]==lag).all()
    assert lag<=4
    truth = np.zeros_like(near)
    truth[f,k-lag] = True
    moving = noted|touch
    # Only truncated starts can disappear. The full shift must put
    # every retained event back on the original onset.
    return moving,begins,truth


def test_case(length,day,moving,begins,truth,coda,lag,back,check):
    blind = np.zeros_like(coda)
    prev = a.BACK
    try:
        a.BACK = back
        placed,noted = a.both(length,moving,begins,coda,blind)
        adjusted,shift = a.earlier(moving,begins)
        if lag==back:
            assert np.array_equal(shift,truth)
            expected = moving.copy()
            f,k = np.where(truth)
            for step in range(lag):
                expected[f,k+step]=True
            np.testing.assert_array_equal(expected,adjusted)
        if check:
            for i in range(12):
                for state,marks,table in [(moving,begins,noted),(adjusted,shift,placed)]:
                    r = a.plain(length[i],state[i],marks[i],coda[i],blind[i])
                    np.testing.assert_array_equal(r,table[i])
        say,res,_ = a.judge(day,placed,noted,np.random.default_rng(20261222),2000)
        compared = int(placed[:,:,[1,3]].sum())
        if say=='yes':
            assert compared>=30 and lag<=4
        return say,res['ratio'],compared
    finally:
        a.BACK=prev


def example():
    # Both logs have an approach from second 40 and a simultaneous coda.
    # Only the first visible second of the approach changes.
    z = np.zeros((1,80),bool)
    c,n = z.copy(),z.copy()
    c[:,40] = True
    n[:,40:50] = True
    totals = []
    for lag in [3,4]:
        v,b,true = log_moves(n,z,a.begins(n),lag)
        table,_ = a.both(np.array([80]),v,b,c,z)
        totals.append(int(table[:,:,1].sum()))
    assert totals==[0,1]
    print('one simultaneous start, counted as fresh with lag 3 and 4:',*totals)


def one(task):
    i,size = task
    length,day,near,touch,base = a.simulate(np.random.default_rng(1711000+i),rate=.0105,**size)
    starts = a.begins(near)
    u = np.random.default_rng(2711000+i).random(base.shape)
    pick = starts & (u<.20)
    signals = {'base':base,'added20':base|pick}
    for p in (10,20):
        signals['relocated'+str(p)] = relocate(base,starts,starts & (u<p/100),3711000+i)
    logs = {lag:log_moves(near,touch,starts,lag) for lag in (3,4)}
    stats = [int(starts.sum()),int(base.sum()),int(signals['added20'].sum())]
    for key in ['base','relocated10','relocated20','added20']:
        stats.append(int(np.sum(starts & signals[key])))
    values = []
    for key,lag,back in CASES:
        values.append(test_case(length,day,*logs[lag],signals[key],lag,back,
                                i in (0,199) and key=='relocated20'))
    return stats,values


def wilson(rate,n):
    z = 1.96
    m = rate+z*z/(2*n)
    r = z*np.sqrt(rate*(1-rate)/n + z*z/(4*n*n))
    return (np.array([m-r,m+r])/(1+z*z/n))


def main(workers):
    if not __debug__:
        raise ValueError('assertions required')
    a.self_test()
    example()
    size = a.fitted(a.LOGS[1][1],{},.0105,1)
    print('generator',size['films'],size['days'],size['mean_len'],'rate %.9f' % size['coda_rate'])
    n = 200
    with ProcessPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(one,[(i,size) for i in range(n)],chunksize=2))
    totals = np.array([s for s,v in results]).sum(axis=0)
    print('total true starts',totals[0],'mean codas original and added',*(totals[1:3]/n))
    print('coincident fractions base relocated10 relocated20 added20',
          ' '.join('%.5f' % q for q in totals[3:]/totals[0]))
    yes = []
    for j,(kind,lag,back) in enumerate(CASES):
        decisions,ratios,starts = zip(*(v[j] for s,v in results))
        c = Counter(decisions)
        positive = np.array([z=='yes' for z in decisions])
        yes.append(positive)
        print(kind,'lag',lag,'back',back,'yes no unknown',c['yes'],c['no'],c['cannot tell'],
              'ratio median %.4f starts median %.1f' % (np.median(ratios),np.median(starts)),
              'Wilson %.5f %.5f' % tuple(wilson(positive.mean(),n)))
    x,y = yes[:2]
    transitions = Counter((v[0][0],v[1][0]) for s,v in results)
    for pair,count in sorted(transitions.items()):
        print('lag 3 to 4',*pair,count)
    diff = y.astype(float)-x
    print('delta %.6f MCSE %.6f' % (diff.mean(),diff.std(ddof=1)/np.sqrt(n)))
    print('positive with both adjustments',np.sum(y & yes[5]),'of',n)
    print('errors over 4 seconds among any set of 30 compared starts: 0')
    print('criterion',bool(diff.mean()>=.10 and wilson(y.mean(),n)[0]>.05))


if __name__=='__main__':
    main(int(sys.argv[2]))
