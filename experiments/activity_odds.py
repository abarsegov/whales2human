"""SH-02. python activity_odds.py INPUTS beside activity_history.py."""
from collections import defaultdict
import numpy as np
from activity_history import SYMBOLS, check, declarations, folds, forecasts, log_loss


def log_odds(p):
    return np.log(p) @ np.array([1.,-1.,-1.,1.])


def replace_odds(marg, log_ratio):
    a, b = marg.T
    lo, hi = np.maximum(0, a+b-1), np.minimum(a,b)
    target = np.exp(log_ratio)
    for _ in range(60):
        x = (lo + hi) * .5
        small = (1-a-b+x)*x < target*(a-x)*(b-x)
        lo = np.where(small, x, lo)
        hi = np.where(small, hi, x)
    x = (lo+hi)*.5
    p = np.column_stack([1-a-b+x, b-x, a-x, x])
    assert (p>0).all()
    check(p @ SYMBOLS, marg)
    check(log_odds(p), log_ratio)
    return p


def training_mean(parent, model, train):
    return np.concatenate([log_odds(parent['predict'](model,r[2])) for r in train]).mean()


def evaluate(models, rows, fixed):
    batch = []
    for _, _, bits, codes, _ in rows:
        y = bits[2:]
        idx = (np.arange(len(y)), codes[2:])
        indep = forecasts(models['product'], bits)[:,0]
        full = forecasts(models['coupled'], bits)
        marg = full @ SYMBOLS
        masked_loss = log_loss(marg[:,[1,2],[0,1]],y)
        full_loss = log_loss(marg[:,0],y)
        sep_loss = log_loss(indep @ SYMBOLS,y)
        change = sep_loss - masked_loss
        history = masked_loss - full_loss
        coupled = full[:,0]
        residual = np.log(coupled[idx]) + full_loss.sum(1)
        total = np.log(coupled[idx]/indep[idx])
        check(total, change.sum(1)+history.sum(1)+residual)
        ratios = log_odds(coupled)
        check(replace_odds(marg[:,0], ratios), coupled)
        base = indep @ SYMBOLS
        check(replace_odds(base, 0), indep)
        varying = replace_odds(base, ratios)
        constant = replace_odds(base, fixed)
        vs_product = np.log(varying[idx]/indep[idx])
        vs_fixed = np.log(varying[idx]/constant[idx])
        batch.append(np.column_stack([change,history,residual,total,vs_product,vs_fixed]))
    return np.vstack(batch)


def main():
    parent = declarations()
    print('day format: mode date n train_logOR sep-mask_W sep-mask_O mask-full_W mask-full_O association total varying_vs_product varying_vs_fixed')
    for mode in ('main','offset','two'):
        panels = defaultdict(list)
        for date, test, models, _, train in folds(parent,mode):
            fixed = training_mean(parent,models['coupled'],train)
            rows = evaluate(models,test,fixed)
            avg = rows.mean(0)
            print('day',mode,date,len(rows),f'{fixed:.9f}',*[f'{a:.10f}' for a in avg])
            panels['may' if date.year == 2018 else 'dev'].append((len(rows),avg))
        for label, data in panels.items():
            n, avg = zip(*data)
            scores = np.stack(avg)
            print('panel', mode, label, len(n), sum(n), *[f'{v:.8f}' for v in scores.mean(0)])
            print('summary wins vs product, fixed, both', *(scores[:,-2:]>0).sum(0),
                  (scores[:,-2:].min(axis=1)>0).sum())
    print('checks passed for decomposition, margins, odds, independent and coupled reconstruction')


if __name__ == '__main__':
    main()
