"""LB-04. Weights and training leverage in the LB-03 forecasts."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import listener_forecast as f
import numpy as np


def evaluate(data, take, controls, pooled, timing=False):
    sub = f.COHORT(*(x[take] for x in data))
    days = np.unique(sub.day)
    x = sub.history if controls else sub.history[:,:-7]
    designs = [x] + [np.column_stack([x,sub.cues[:,i,:]]) for i in range(3 if timing else 1)]
    group = np.zeros(len(x)) if pooled else sub.day
    mse, counts = [], []
    for day in days:
        test = sub.day == day
        y = sub.target
        preds = [f.fit(d,y,~test,test,group)[0] for d in designs]
        mse.append([np.mean((y[test]-p)**2) for p in preds])
        counts.append(test.sum())
    return days, np.asarray(mse), np.asarray(counts)


def reduction(loss):
    return 100*(1-loss[1:]/loss[0])


def fmt(a):
    return ' '.join('%+.5f' % v for v in a)


def compare(data, omit, controls=True, pooled=False, spacing=True):
    print('omit 133', omit, 'B click terms', controls, 'training', 'rows' if pooled else 'dates')
    take = (data.day != 'sw16_133') if omit else np.ones(len(data.day),bool)
    days, err, n = evaluate(data,take,controls,pooled)
    assert len(days) == (5 if omit else 6)
    scores = reduction(err.mean(0))
    print('primary date, n, H MSE, F MSE, percent saved, 133 share of training rows and weight')
    for date, num, e in zip(days,n,err):
        share = (0 if omit or date=='sw16_133' else 44/(n.sum()-num))
        weight = share if pooled or share==0 else 1/(len(days)-1)
        print(date,num,'%.5f %.5f' % tuple(e),fmt(reduction(e)), '%.5f %.5f' % (share,weight))
    print('mean MSE',fmt(err.mean(0)))
    print('primary saving %, dates / rows',fmt(scores),fmt(reduction(np.average(err,0,n))))
    dropped = np.array([reduction(np.delete(err,i,axis=0).mean(0))[0] for i in range(len(days))])
    wins = sum(err[:,0]>err[:,1])
    print('winning dates',wins,'omit one score',fmt(dropped))
    if not omit and controls and not pooled:
        assert np.allclose(err.mean(0),[1276.08005,1297.22966],rtol=0,atol=1e-5)
        assert abs(dropped[-1]-.50617)<1e-5
    if spacing:
        d, e, w = evaluate(data,take & (data.time%60==0),controls,pooled)
        assert np.array_equal(d,days)
        minute = reduction(e.mean(0))[0]
        print('minute saving %, dates / rows',fmt([minute]),fmt(reduction(np.average(e,0,w))))
    d, e, w = evaluate(data,take & data.common,controls,pooled,timing=True)
    assert np.array_equal(d,days)
    timed = reduction(e.mean(0))
    print('common real, earlier, later %, dates',fmt(timed))
    print('common real, earlier, later %, rows',fmt(reduction(np.average(e,0,w))))
    if omit and controls and not pooled:
        print('five-date gates', [bool(x) for x in [scores[0]>=.5,wins>=4,min(dropped)>0,
                                                   minute>0,timed[0]>max(0,*timed[1:])]])


def main(root, clall, retag, *folders):
    if not __debug__:
        raise ValueError('assertions required')
    m = f.lb.checked(root)
    data = f.cohorts(m,clall,retag,folders)
    sparse = data.day=='sw16_133'
    assert len(data.day)==13818 and sum(sparse)==44
    assert np.array_equal(data.history[:,-1],sparse)
    print('missing click indicator identifies exactly the 44 rows from 133')
    compare(data,False)
    compare(data,True)
    for omit in [False,True]:
        compare(data,omit,controls=False,spacing=False)
    compare(data,False,pooled=True)
    print('all augmented fits agreed within 1e-6 m')


if __name__ == '__main__':
    main(*map(Path,sys.argv[1:]))
