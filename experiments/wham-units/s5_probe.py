"""S5 projection fit. Synthetic development caches only, no audio or new weights."""
import os
for key in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
            'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS'):
    os.environ[key] = '2'
from pathlib import Path
import csv
import hashlib
import json
import sys
import time
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import numpy as np
from scipy import linalg
from threadpoolctl import threadpool_limits
from s5_score import evaluate, METHODS, INPUT_VIEWS, VIEWS
from s4_curvature import NAMES

IMPLEMENTATION = '70f009af703ea99e824871e1fe6d72a9608b15baafe47a36226fd448ba735f5d'
TABLE = '27036b0c2edf5d0077d4f241e555d444afe133e3eef810ba897c6891ab09ee61'
MODELS = ('H', 'D')


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def checksum(path):
    with path.open('rb') as stream:
        return hashlib.sha256(stream.read()).hexdigest()


def arrays():
    data = {key: {} for key in (*MODELS, 'spectral')}
    inputs = {}
    matched = {}
    for f in range(3):
        previous = json.loads((ROOT/f's4-dev-{f}.json').read_text())['ledger']['cache_sha256']
        require(len(previous) == 64, 'incomplete S4 ledger')
        for i in range(16):
            for v in INPUT_VIEWS:
                key = f, i, v
                path = ROOT/'s4_cache'/f'f{f}-i{i:02d}-{v}.npz'
                stamp = json.loads(path.with_suffix('.json').read_text())
                digest = checksum(path)
                require(digest == previous[f'{i}:{v}'] == stamp['digest'], 'unverified input')
                require(stamp['implementation'] == IMPLEMENTATION, 'wrong collector')
                require((stamp['f'], stamp['i'], stamp['view']) == key, 'incorrect identity')
                require(matched.setdefault(i, stamp['matched']) == stamp['matched'], 'unmatched')
                inputs[key] = digest
                n = 25 if v == 'clean' else 3
                with np.load(path, allow_pickle=False) as z:
                    # No truth, forecast target, oracle, period or nuisance values are read.
                    positions = np.arange(25) if v == 'clean' else [2,12,22]
                    require(np.array_equal(z['positions'], positions), 'incorrect positions')
                    for arm, d in (('H',1280), ('D',32), ('I',8)):
                        x = z[arm]
                        require(x.shape == (n,40,d) and np.isfinite(x).all(), arm)
                        if arm == 'I':
                            y = x[:, :, :4].astype(np.float64)
                            data['spectral'][key] = y-y.mean(2, keepdims=True)
                        else:
                            data[arm][key] = x
    return data, inputs


def read_truth(inputs):
    truth = {}
    for i in range(16):
        path = ROOT/'s4_cache'/f'f0-i{i:02d}-clean.npz'
        require(checksum(path) == inputs[0,i,'clean'], 'input changed after projection')
        with np.load(path, allow_pickle=False) as z:
            truth[i] = z['truth']
    return truth


def regularize(g):
    ridge = .1*np.trace(g)/len(g)
    require(ridge > 0 and np.isfinite(ridge), 'invalid variance')
    out = g.copy()
    out.flat[::len(g)+1] += ridge
    return out


def temporal(x, g):
    # x shape is (windows,40,d), and each window is centered separately.
    d = x.shape[-1]
    b = x[:, :-1].reshape(-1,d).T @ x[:, 1:].reshape(-1,d)
    b = (b+b.T)/(2*len(x)*39)
    metric = regularize(g)
    w, v = linalg.eigh(b, metric, subset_by_index=[d-2, d-1])
    w, v = w[::-1], v[:, ::-1]
    require(np.allclose(b@v, (metric@v)*w, atol=1e-8, rtol=1e-7), 'eigen residual')
    variance = (v*(g@v)).sum(0)
    require((variance>0).all(), 'zero direction variance')
    v = v/np.sqrt(variance)
    require(np.allclose((v*(g@v)).sum(0), 1), 'direction scaling')
    return v, w.tolist()


def time_maps(source, shuffle):
    x = source.copy()
    x -= x.mean(1, keepdims=True)
    z = x.reshape(-1, x.shape[-1])
    g = (z.T@z)/len(z)
    aligned = temporal(x, g)
    permuted = temporal(x[np.arange(len(x))[:,None], shuffle], g)
    return aligned, permuted


def decode_maps(source, targets):
    x = source.reshape(-1, source.shape[-1])
    xm = x.mean(0)
    x = x-xm
    y = targets.reshape(-1,4)
    shifted = np.roll(targets, -12, axis=1).reshape(-1,4)
    ym = y.mean(0)
    rhs = np.column_stack((y-ym, shifted-ym))
    beta = linalg.solve(regularize((x.T@x)/len(x)), (x.T@rhs)/len(x), assume_a='pos')
    return beta, xm, ym


def project(data, start):
    out = {name: {} for name in METHODS}
    out['spectral'] = data['spectral']
    training_mean, logs = {}, []
    for fold in range(4):
        train = [i for i in range(16) if i%4 != fold]
        hold = [i for i in range(16) if i%4 == fold]
        require(not set(train).intersection(hold) and len(train)==12 and len(hold)==4, 'split')
        keys = [(f,i,'clean') for i in train for f in range(3)]
        test = [(f,i,v) for i in hold for f in range(3) for v in INPUT_VIEWS]
        rng = np.random.default_rng(np.random.SeedSequence([26122671,fold]))
        shuffle = np.stack([rng.permutation(40) for _ in range(25*len(keys))])
        targets = np.stack([data['spectral'][k] for k in keys])
        log = dict(fold=fold, training=train, hold=hold, eig={})
        for arm in MODELS:
            check_time(start)
            source = np.concatenate([data[arm][k] for k in keys], dtype=np.float64)
            temporal_fit, control_fit = time_maps(source, shuffle)
            log['eig'][arm] = dict(time=temporal_fit[1], perm=control_fit[1])
            beta, xm, ym = decode_maps(source, targets)
            del source
            training_mean[fold] = ym
            for key in test:
                x = data[arm][key].astype(np.float64, copy=False)
                out[arm+'_time'][key] = x@temporal_fit[0]
                out[arm+'_perm'][key] = x@control_fit[0]
                recon = (x-xm)@beta
                out[arm+'_decode'][key] = recon[:,:,:4]+ym
                out[arm+'_shift'][key] = recon[:,:,4:]+ym
        logs.append(log)
        print('finished projection fold', fold, round(time.monotonic()-start,1), flush=True)
    return out, training_mean, logs


def reconstruction(projected, means):
    results = {}
    for arm in MODELS:
        gain = np.zeros((16,3,2))
        for i in range(16):
            for f in range(3):
                key = (f,i,'clean')
                y = projected['spectral'][key]
                denom = np.sum((y-means[i%4])**2)
                require(denom>0, 'invalid reference loss')
                for j, method in enumerate(('decode','shift')):
                    gain[i,f,j] = 1-np.sum((y-projected[arm+'_'+method][key])**2)/denom
        require(np.isfinite(gain).all(), 'reconstruction gain')
        wins = ((gain[:,:,0] > .1) & (gain[:,:,0] > gain[:,:,1])).sum(0)
        results[arm] = dict(median=np.median(gain, axis=0).tolist(), wins=wins.tolist(),
                            accessible=bool((wins[:2]>=13).all()), gains=gain.tolist())
    return results


def check_spectral(report, table):
    lines = list(csv.DictReader(table.splitlines()))
    require(len(lines)==48, 'wrong table size')
    keys = set()
    for row in lines:
        i, f = int(row['component']), NAMES.index(row['family'])
        keys.add((i,f))
        observed = report['spectral']['rows'][i]
        require(observed['pred'][f] == f and row['spectral_pred'] == NAMES[f], 'class mismatch')
        for k in ('S','R'):
            ref = row['spectral_'+k]
            val = observed[k][f]
            require((val is None and not ref) or
                    (val is not None and ref and abs(float(ref)-val)<1e-8), 'curvature mismatch')
        for v in VIEWS:
            ref = float(row['spectral_auc_'+v])
            require(abs(observed['auc'][v][f]-ref)<1e-8, 'AUC mismatch')
    require(len(keys)==48, 'duplicate component')


def gates(summary):
    cells = summary['confusion']
    changes = summary['change']
    orig = changes['clean']
    return dict(classification=all(cells[j][j]>=13 for j in range(3)),
                selectivity=orig['wins']>=13, localization=orig['auc'][0]>=.70,
                robustness=all(changes[v]['delta']>0 for v in INPUT_VIEWS[1:]))


def paired(report, suffix):
    def values(arm):
        rows = report[arm+'_'+suffix]['rows']
        return np.array([[sum(k==f for f,k in enumerate(x['pred'])), x['auc']['clean'][0]]
                         for x in rows])
    diff = values('H')-values('D')
    return {name: [int((x>0).sum()), int((x==0).sum()), int((x<0).sum())]
            for name,x in zip(('correct','switched_auc'),diff.T)}


def decisions(report):
    result = {}
    for arm in MODELS:
        for method, ctrl in [('time','perm'),('decode','shift')]:
            key = arm+'_'+method
            rule = gates(report[key]['summary'])
            negative = gates(report[arm+'_'+ctrl]['summary'])
            result[key] = dict(criteria=rule, control=negative,
                               passed=all(rule.values()) and not all(negative.values()))
    return result


def check_time(start):
    if time.monotonic()-start > 1200:
        raise TimeoutError('S5 CPU budget exhausted')


def main():
    start = time.monotonic()
    output = ROOT/'s5-ledger.json'
    require(not output.exists(), 'Existing run. Do not overwrite.')
    table = (ROOT/'s4-table.csv').read_text(encoding='utf8')
    require(hashlib.sha256(table.encode()).hexdigest()==TABLE, 'wrong S4 table')
    raw, refs = arrays()
    # With the locked maximum dimensions, reserve nine 36,000 by 1,280 buffers
    # (original fold, centering, permutation, pair copies and workspace).
    base = sum(a.nbytes for inputs in raw.values() for a in inputs.values())
    require(base+9*36000*1280*8+128*2**20 < 4*2**30, 'array budget')
    projected, means, folds = project(raw, start)
    del raw
    recovery = reconstruction(projected, means)
    check_time(start)
    report = evaluate(projected, read_truth(refs))
    check_spectral(report, table)
    result = dict(families=NAMES, views=VIEWS, folds=folds, reconstruction=recovery,
                  projections=report, decisions=decisions(report),
                  paired={s:paired(report,s) for s in ('time','perm','decode','shift')},
                  sha256={f'{f}:{i}:{v}':sha for (f,i,v),sha in refs.items()},
                  seconds=time.monotonic()-start)
    text = json.dumps(result, allow_nan=False, indent=2)+'\n'
    require(len(text.encode())<9*2**20, 'ledger budget')
    check_time(start)
    with output.open('x', encoding='utf8', newline='\n') as stream:
        stream.write(text)
    print('S5 complete with spectral replay verified', round(result['seconds'],1))


if __name__ == '__main__':
    with threadpool_limits(limits=2), np.errstate(invalid='raise', divide='raise', over='raise'):
        main()
