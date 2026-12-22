"""AP-02. Check sensitivity of positive decisions to a fourth second of adjustment."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import os
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from approach_audit import a, np, relocate, wilson

N = 160
DESIGNS = [(3,'accurate'),(3,'independent'),(2,'accurate'),(2,'independent'),
           (1,'independent'),(1,'day'),(1,'coincident')]


def log_times(near,starts,touch,errors,length):
    f,t = np.nonzero(starts)
    assert errors.min() >= 0 and errors.max() <= 4
    observed = near.copy()
    for step in range(4):
        k = (errors>step)&(t+step<observed.shape[1])
        observed[f[k],t[k]+step] = False
    note = a.begins(observed)
    r,u = np.nonzero(note)
    target = t+errors
    retained = target<length[f]
    assert np.array_equal(r,f[retained]) and np.array_equal(u,target[retained])
    assert starts[r,u-errors[retained]].all()
    return observed|touch,note


def evaluate(length,day,moving,note,sound,back,check):
    blind = np.zeros_like(sound)
    previous = a.BACK
    try:
        a.BACK = back
        placed,noted = a.both(length,moving,note,sound,blind)
        vote,_,_ = a.judge(day,placed,noted,np.random.default_rng(20261222),2000)
        if vote=='yes':
            assert placed[:,:,[1,3]].sum() >= 30
        if check:
            mv,st = a.earlier(moving,note)
            for i in range(12):
                for state,trigger,table in [(mv,st,placed),(moving,note,noted)]:
                    direct = a.plain(length[i],state[i],trigger[i],sound[i],blind[i])
                    np.testing.assert_array_equal(direct,table[i])
        return vote
    finally:
        a.BACK = previous


def one(task):
    i,effect,size = task
    params = {} if effect==1 else {'effect':effect}
    length,day,near,touch,coda = a.simulate(np.random.default_rng(4711000+i),rate=.0105,**size,**params)
    starts = a.begins(near)
    if effect==1:
        take = np.random.default_rng(5711000+i).random(near.shape)<.20
        coda = relocate(coda,starts,take&starts,6711000+i)
    f,t = np.nonzero(starts)
    coincident = coda[f,t]
    delays = {
        'accurate': np.zeros(t.shape,int),
        'independent': np.random.default_rng(7711000+i).integers(0,5,size=near.shape)[f,t],
        'day': np.random.default_rng(8711000+i).integers(0,5,size=114)[day[f]],
        'coincident': 4*coincident.astype(int),
    }
    answer = {}
    for k,label in DESIGNS:
        if k!=effect:
            continue
        lag = delays[label]
        moving,noted = log_times(near,starts,touch,lag,length)
        v3,v4 = (evaluate(length,day,moving,noted,coda,back,i in (0,N-1)) for back in [3,4])
        answer[k,label] = [int(v3=='yes'),int(v4=='yes'),int(v3=='no'),
                           len(t),int((lag==4).sum()),int(coincident.sum())]
    return answer


def main(workers):
    if not __debug__:
        raise ValueError('assertions required')
    sizes = {k:a.fitted(a.LOGS[1][1],{} if k==1 else {'effect':k},.0105,1) for k in [1,2,3]}
    tasks = [(i,k,sizes[k]) for i in range(N) for k in [1,2,3]]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(one,tasks,chunksize=2))
    print('retained lags, call counts, positive support and direct count checks passed')
    print('logs per row',N)
    for key in DESIGNS:
        mat = np.array([r[key] for r in results if key in r])
        assert len(mat)==N
        first,second,no,starts,four,overlap = mat.T
        keep = first*second
        loss = first-keep
        assert not (loss*no).any()
        print(*key,'original yes no unknown',first.sum(),no.sum(),N-first.sum()-no.sum(),
              'four alone',second.sum(),'both',keep.sum())
        print('fraction four seconds %.5f coincident %.5f' %
              (four.sum()/starts.sum(),overlap.sum()/starts.sum()),
              'lost %d of %d rate %.5f Wilson %.5f %.5f' %
              (loss.sum(),N,loss.mean(),*wilson(loss.mean(),N)))
        if key==(3,'accurate'):
            print('loss no greater than five points',bool(loss.mean()<=.05))


if __name__=='__main__':
    main(int(sys.argv[2]))
