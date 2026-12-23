"""SH-01. python activity_history.py INPUTS [PARENT_RUN_PY] in experiments/."""
import hashlib
from pathlib import Path
import sys
import numpy as np

SOURCE = Path(__file__).resolve().parent
SYMBOLS = np.array([[0,0],[0,1],[1,0],[1,1]])
ROLES = ('wearer', 'other')


def declarations():
    path = Path(sys.argv[2]) if len(sys.argv) > 2 else SOURCE/'shared-activity/run.py'
    data = path.read_bytes().replace(b'\r\n', b'\n')
    if hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest() != 'd2d07cb9393c0960234763cb5650664cb36265b2':
        raise ValueError('need run.py from Nafarion/whales2human a55797d58473704cebed8d9ef49f5de7d332e3b5')
    pre, sep, _ = data.partition(b"\nmain = list(segments('main'))")
    assert sep
    ns = {'__file__':str(path.resolve()), '__name__':'parent_declarations'}
    exec(compile(pre, str(path), 'exec'), ns)
    return ns


def forecasts(model, bits):
    """Run three filters in parallel, seeing both, wearer only or other only."""
    transition, p = model
    emits = np.where(SYMBOLS[:,None,:], p, 1-p)
    joint = emits.prod(2)
    likelihood = np.stack([joint, emits[:,:,0], emits[:,:,1]], axis=1)
    prior = np.full((3, len(p)), 1/len(p))
    out = []
    for k, code in enumerate(bits[:-1] @ [2,1]):
        post = prior * likelihood[code]
        prior = (post / post.sum(1, keepdims=True)) @ transition
        if k >= 1:
            out.append(prior @ joint.T)
    return np.array(out)


def folds(parent, mode):
    rows = list(parent['segments'](mode))
    cache = {}
    for date in sorted({r[0] for r in rows}):
        key = date if date.year < 2018 else 'may'
        train_rows = [r for r in rows if parent['split'](r[0], date)]
        if key not in cache:
            shared, (a,b), *_ = parent['train'](train_rows)
            product = (np.kron(a[0], b[0]),
                       np.array([[a[1][i,0], b[1][j,0]] for i,j in SYMBOLS]))
            coupled = parent['fit']([r[2] for r in train_rows], product)
            cache[key] = dict(product=product, shared=shared, coupled=coupled), (a,b)
        models, sep = cache[key]
        yield date, [r for r in rows if r[0] == date], models, sep, train_rows


def check(x,y):
    np.testing.assert_allclose(x, y, atol=1e-10, rtol=0)


def log_loss(p,y):
    return -np.log(np.where(y,p,1-p))


def evaluate(parent, test, models, sep):
    predict = parent['predict']
    batch = {name:[] for name in models}
    for _, _, bits, codes, _ in test:
        obs = bits[2:]
        ref = np.column_stack([predict(m,bits[:,i:i+1]) for i,m in enumerate(sep)])
        for name, model in models.items():
            prob = forecasts(model, bits)
            check(prob[:,0], predict(model,bits))
            check(prob.sum(2), 1)
            marg = prob @ SYMBOLS
            past_only = marg[:,[1,2],[0,1]]
            full = marg[:,0]
            if name == 'product':
                check(full, ref)
                check(past_only, ref)
                check(log_loss(past_only,obs), log_loss(full,obs))
            joint = -np.log(prob[np.arange(len(obs)),0,codes[2:]])
            batch[name].append(np.column_stack([joint,log_loss(full,obs),
                                                 log_loss(past_only,obs)]))
    daily = {name:np.vstack(rows) for name, rows in batch.items()}
    return len(daily['product']), {k:v.mean(0) for k,v in daily.items()}


def panel(mode, label, days):
    dates, n, scores = zip(*days)
    print('panel',mode,label,len(days),sum(n))
    agg = {key:np.stack([s[key] for s in scores]) for key in scores[0]}
    joint = [v[:,0].mean() for v in agg.values()]
    print('joint product shared coupled', *[f'{x:.8f}' for x in joint])
    if mode == 'main':
        count, expected = {'dev':(822,[1.20064,1.24043,1.20909]),
                           'may':(155,[1.25283,1.35742,1.24977])}[label]
        assert sum(n) == count
        np.testing.assert_allclose(joint, expected, atol=1e-5, rtol=0)
    for name in ['coupled','shared']:
        for i,role in enumerate(ROLES):
            full = agg[name][:,1+i]
            gain = agg[name][:,3+i] - full
            baseline = agg['product'][:,1+i] - full
            worst = np.delete(gain, gain.argmax()).mean()
            print(name,role,'mask-full %.8f wins %d range %.8f %.8f drop-best %.8f separate-full %.8f' %
                  (gain.mean(),(gain>0).sum(),gain.min(),gain.max(),worst,baseline.mean()))


def main():
    parent = declarations()
    print('day format: mode date n model joint full_w full_o masked_w masked_o')
    for mode in ('main','offset','two'):
        grouped = {'dev':[], 'may':[]}
        for date, test, models, sep, _ in folds(parent,mode):
            n, scores = evaluate(parent, test, models, sep)
            for name,x in scores.items():
                print('day',mode,date,n,name,*[f'{v:.10f}' for v in x])
            grouped['may' if date.year == 2018 else 'dev'].append((date,n,scores))
        for label,days in grouped.items():
            panel(mode,label,days)
    print('product, direction, filter and joint score checks passed')


if __name__ == '__main__':
    main()
