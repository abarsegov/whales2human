"""S4c exploratory separation of phase tracking and boundary localization."""
from pathlib import Path
import json
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from s4_metrics import load, POSITIONS, VIEWS
import numpy as np
from sklearn.metrics import roc_auc_score
from threadpoolctl import threadpool_limits

ARMS = ('H', 'D', 'spectral')
FAMILIES = ('switched', 'smooth', 'randomized')


def features(data):
    band = data['I'][:, :, :4].astype(np.float64)
    return dict(H=data['H'].astype(np.float64), D=data['D'].astype(np.float64),
                spectral=band-band.mean(axis=-1, keepdims=True))


def distance(x, y):
    x, y = (a.reshape(1000, -1) for a in (x, y))
    result = (x*x).sum(1)[:, None] + (y*y).sum(1)[None, :] - 2*x@y.T
    if not np.all(np.isfinite(result)) or result.min() < -1e-6:
        raise ValueError('Invalid distances')
    return np.maximum(result, 0.)


def advantage(distances, labels):
    weights = []
    for octant in labels:
        groups = np.eye(8)[octant.ravel()]
        if not groups.sum(0).all():
            raise ValueError('Missing octant')
        weights.append(groups/groups.sum(0))
    means = weights[0].T @ distances @ weights[1]
    same = np.diag(means).mean()
    other = means[~np.eye(8, dtype=bool)].mean()
    if other <= 0:
        raise ValueError('No between-octant variation')
    return float(1-same/other)


def main():
    hashes = {}
    def inputs(f, i, v):
        data, hashes[f'{f}:{i}:{v}'] = load(f, i, v)
        return features(data)

    pair = {a: [] for a in ARMS}
    local = {a: {v: [] for v in ('clean', 'same_three') + VIEWS} for a in ARMS}
    for base in range(0, 16, 2):
        steps, across = {}, {}
        for f in range(3):
            clean = []
            for i in (base, base+1):
                for v in ('clean',) + VIEWS:
                    data = inputs(f, i, v)
                    if v == 'clean':
                        clean.append(data)
                    for a in ARMS:
                        score = (np.diff(data[a], axis=1)**2).sum(axis=2)
                        steps[a, i, f, v] = score
                        if v == 'clean':
                            steps[a, i, f, 'same_three'] = score[POSITIONS]
            for a in ARMS:
                across[a, f] = distance(clean[0][a], clean[1][a])
        # Only now use the matched schedule for scoring, never for distances.
        truth = [load(0, i, 'clean')[0]['truth'] for i in (base, base+1)]
        for a in ARMS:
            pair[a].append([advantage(across[a, f], truth) for f in range(3)])
            for i in (base, base+1):
                switches = np.diff(truth[i-base], axis=1) != 0
                for v in local[a]:
                    target = switches if v == 'clean' else switches[POSITIONS]
                    if np.unique(target).size != 2:
                        raise ValueError('Undefined AUC')
                    local[a][v].append([
                        float(roc_auc_score(target.ravel(), steps[a, i, f, v].ravel()))
                        for f in range(3)])
    summary = {}
    for a in ARMS:
        p = np.asarray(pair[a])
        if p.shape != (8,3):
            raise ValueError('Invalid pairing')
        summary[a] = dict(phase_median=np.median(p, axis=0).tolist(),
                          positive_pairs=(p>0).sum(0).tolist(), changes={})
        for v, values in local[a].items():
            m = np.asarray(values)
            if m.shape != (16,3):
                raise ValueError('Incomplete local scores')
            w = (m[:,0] > .5) & (m[:,0] > m[:,1]) & (m[:,0] > m[:,2])
            summary[a]['changes'][v] = dict(
                auc=np.median(m, axis=0).tolist(), wins=int(w.sum()),
                delta=float(np.median(m[:,0]-m[:,1])))
    result = dict(columns=FAMILIES, summary=summary, phase_pairs=pair, auc=local,
                  cache_sha256=hashes)
    (ROOT/'s4-local.json').write_text(json.dumps(result, indent=2, allow_nan=False)+'\n')
    print('S4c complete')


if __name__ == '__main__':
    with threadpool_limits(limits=1):
        main()
