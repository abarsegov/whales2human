"""Locked S4 development screens; no field or complete robustness decision."""
import os
for _key in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
             'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS'):
    os.environ[_key] = '1'
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import json
import hashlib
import numpy as np
from sklearn.metrics import adjusted_rand_score
from threadpoolctl import threadpool_limits
from unit_probes import fit, fit_codes, InvalidMap
from unit_controls import component
from unit_checks import stability
from unit_decision import BASE, QREF, inventory, recurring

INPUTS = ('A', 'I', 'H', 'D')
VIEWS = ('earlier', 'receiver', 'added')
POSITIONS = np.array([2, 12, 22])


def median(values):
    return float(np.median(values)) if values else None


def load(f, i, view):
    path = ROOT / 's4_cache' / f'f{f}-i{i:02d}-{view}.npz'
    stamp = json.loads(path.with_suffix('.json').read_text())
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if (stamp['digest'] != digest or (stamp['f'],stamp['i'],stamp['view']) != (f,i,view)
            or stamp['implementation'] != '70f009af703ea99e824871e1fe6d72a9608b15baafe47a36226fd448ba735f5d'):
        raise ValueError('Wrong or corrupted cache input')
    base = json.loads((ROOT/'s4_cache'/f'f0-i{i:02d}-clean.json').read_text())
    if stamp['matched'] != base['matched']:
        raise ValueError('Unmatched schedule or background')
    n = 25 if view == 'clean' else 3
    with np.load(path, allow_pickle=False) as archive:
        names = INPUTS + ('y',) + (('ratio', 'oracle') if view == 'clean' else ())
        if view == 'clean' and f == 0:
            names += ('truth',)
        data = {k: archive[k].copy() for k in names}
        if not np.array_equal(archive['positions'], np.arange(25) if view=='clean' else POSITIONS):
            raise ValueError(f'{path.name}: diagnostic positions differ')
    shapes = {'A': (n,100,8), 'I': (n,40,8), 'H': (n,40,1280),
              'D': (n,40,32), 'y': (n,40), 'oracle': (n,40),
              'ratio': (), 'truth': (n,40)}
    for key, value in data.items():
        if value.shape != shapes[key] or not np.isfinite(value).all():
            raise ValueError(f'{path.name}: invalid {key}')
    if 'truth' in data and (data['truth'].dtype.kind not in 'iu' or
                          np.any((data['truth'] < 0) | (data['truth'] > 7))):
        raise ValueError('Invalid discrete truth')
    if 'ratio' in data and data['ratio'] <= 0:
        raise ValueError('Invalid RMS ratio')
    return data, digest


def losses(prediction, target):
    out = {'loss': {}, 'errors': []}
    for key, value in prediction.items():
        loss = float(np.mean((value - target)**2))
        out['loss'][key] = loss if np.isfinite(loss) else None
        if not np.isfinite(loss):
            out['errors'].append('nonfinite_loss:' + key)
    for name, refs in (('C', BASE), ('Q', QREF)):
        needed = (name,) + refs
        if any(out['loss'].get(k) is None for k in needed):
            out[name] = {'gain': None, 'best': None, 'vote': False}
        else:
            best = min(refs, key=lambda k: out['loss'][k])
            denominator = out['loss'][best]
            gain = 1-out['loss'][name]/denominator if denominator > 1e-12 else 0.
            out[name] = {'gain': gain, 'best': best, 'vote': gain > .02,
                         'denominator_floor': denominator <= 1e-12}
    for key in ('A', 'B0', 'oracle'):
        if key in out['loss']:
            a, b = out['loss'][key], out['loss']['P0']
            gain = (1-a/b if b > 1e-12 else 0.) if a is not None and b is not None else None
            out[key + '_vs_P0'] = {'gain': gain, 'vote': gain is not None and gain > 0}
    return out


def partition_report(labels, truth=None):
    cuts = np.count_nonzero(np.diff(labels, axis=1), axis=1)
    out = {'windows': len(labels), 'cuts': int(cuts.sum()),
           'changes_per_window': cuts.tolist(), 'mean_changes_per_window': float(cuts.mean())}
    if truth is not None:
        out['ari'] = float(adjusted_rand_score(truth.ravel(), labels.ravel()))
        out['boundary'] = component(labels, truth)
    return out


def _evaluate(f, diagnostic):
    if f not in (0,1,2):
        raise ValueError('Family must be 0, 1 or 2')
    clean, digests, diagnostics = {}, {}, {}
    for i in range(16):
        clean[i], digests[f'{i}:clean'] = load(f, i, 'clean')
        if diagnostic:
            diagnostics[i] = {}
            for view in VIEWS:
                diagnostics[i][view], digests[f'{i}:{view}'] = load(f, i, view)
    rows, folds = [], []
    for fold in range(4):
        train = [i for i in range(16) if i % 4 != fold]
        hold = [i for i in range(16) if i % 4 == fold]
        if set(train).intersection(hold):
            raise ValueError('Split overlap')
        data = {k: np.concatenate([clean[i][k] for i in train]) for k in INPUTS + ('y',)}
        info = {'fold': fold, 'training': train, 'held_out': hold, 'errors': []}
        folds.append(info)
        try:
            model = fit(data)
        except (ValueError, np.linalg.LinAlgError) as error:
            info['errors'].append('fit:' + str(error))
            for i in hold:
                rows.append({'number': i, 'fold': fold, 'rms': float(clean[i]['ratio']),
                             'errors': info['errors'].copy(), 'views': {}, 'partitions': {},
                             'stability': {}, 'votes': {'C': False, 'Q': False},
                             'truth': clean[i]['truth'].tolist() if f == 0 else None})
            continue
        if model.hidden_error:
            info['errors'].append('H_map:' + model.hidden_error)
        maps = {'H': model.hidden_codes, 'A': model.acoustic_codes}
        try:
            maps['D'] = fit_codes(data['D'])
        except InvalidMap as error:
            maps['D'] = None
            info['errors'].append('D_partition:' + str(error))
        fold_rows = []
        for i in hold:
            item = clean[i]
            row = {'number': i, 'fold': fold, 'rms': float(item['ratio']),
                   'errors': info['errors'].copy(), 'views': {}, 'partitions': {},
                   'stability': {}, 'truth': item['truth'].tolist() if f == 0 else None}
            fold_rows.append(row)
            # Only the four explicit predictor arrays cross this boundary.
            pred, _ = model.predict({k: item[k] for k in INPUTS})
            pred['oracle'] = model.standard_y(item['oracle'])
            y = model.standard_y(item['y'])
            row['views']['clean'] = losses(pred, y)
            row['views']['rotated'] = losses(pred, np.roll(y, -12, axis=0))
            row['votes'] = {k: row['views']['clean'][k]['vote'] for k in ('C','Q')}
            row['clean_minus_rotated'] = {}
            for k in ('C','Q'):
                a, b = [row['views'][v][k]['gain'] for v in ('clean','rotated')]
                row['clean_minus_rotated'][k] = a-b if a is not None and b is not None else None
            labels = {}
            for name, mapping in maps.items():
                if mapping is None:
                    row['partitions'][name] = {'error': 'invalid_map'}
                    continue
                key = 'I' if name == 'A' else name
                labels[name] = mapping.labels(item[key])
                row['partitions'][name] = partition_report(labels[name], item.get('truth'))
            if 'H' in labels:
                row['inventory'] = inventory(labels['H'])
            if diagnostic:
                for view in VIEWS:
                    alt = diagnostics[i][view]
                    predictions, _ = model.predict({k: alt[k] for k in INPUTS})
                    row['views'][view + '_3_only'] = losses(predictions, model.standard_y(alt['y']))
                    row['stability'][view] = {}
                    for name, mapping in maps.items():
                        if mapping is not None:
                            key = 'I' if name == 'A' else name
                            row['stability'][view][name] = component(labels[name][POSITIONS], mapping.labels(alt[key]))
            rows.append(row)
        if model.hidden_codes is not None:
            train_labels = model.hidden_codes.labels(data['H']).reshape(12,25,40)
            info['recurrence'] = recurring([inventory(x) for x in train_labels],
                                           [r['inventory'] for r in fold_rows], False)
    rows.sort(key=lambda x: x['number'])
    summary = {'contrasts': {}, 'positive_control': {}, 'partitions': {},
               'diagnostic_stability': {}, 'full_gate_complete': False,
               'scope': 'early-screen eligibility only; full robustness and new components untested'}
    order = sorted(range(16), key=lambda j: (rows[j]['rms'], rows[j]['number']))
    for name in ('C','Q'):
        plus = [r['views'].get('clean', {}).get(name, {}).get('gain') for r in rows]
        rotated = [r['views'].get('rotated', {}).get(name, {}).get('gain') for r in rows]
        valid = all(v is not None for v in plus + rotated)
        gates = {'complete_finite_losses': valid}
        stats = {'votes': sum(v is not None and v > .02 for v in plus), 'n':16}
        if valid:
            halves = [median([plus[j] for j in part]) for part in (order[:8], order[8:])]
            delta = median([a-b for a,b in zip(plus, rotated)])
            stats.update(median=median(plus), rms_halves=halves, rotated_median=median(rotated),
                         clean_minus_rotated_median=delta)
            gates.update(votes=stats['votes'] >= 11, median=median(plus) > .02,
                         rms_halves=min(halves) > 0, rotated_gain=median(rotated) < .02,
                         rotated_difference=delta > 0)
        if name == 'Q':
            gates['recurrence'] = all(x.get('recurrence', {}).get('passed', False) for x in folds)
            if diagnostic:
                for view in VIEWS:
                    for partition in ('H','D','A'):
                        values = [r['stability'].get(view, {}).get(partition) for r in rows]
                        s = stability(values) if all(x is not None for x in values) else {'pass':False, 'error':'incomplete_map'}
                        summary['diagnostic_stability'].setdefault(view, {})[partition] = s
                    # Three positions are descriptive, never an eligibility veto.
        stats.update(gates=gates, failed=[k for k,v in gates.items() if not v], early_eligible=all(gates.values()))
        summary['contrasts'][name] = stats
    for arm in ('oracle','A','B0'):
        values = [r['views'].get('clean', {}).get(arm + '_vs_P0', {}).get('gain') for r in rows]
        valid = all(x is not None for x in values)
        summary['positive_control'][arm] = {'median':median(values) if valid else None,
            'votes':sum(x is not None and x > 0 for x in values), 'complete':valid,
            'detectably_predictive':valid and median(values)>0 and sum(x>0 for x in values)>=11}
    for name in ('H','D','A'):
        parts = [r['partitions'].get(name, {}) for r in rows]
        valid = all('cuts' in p for p in parts)
        stats = {'complete': valid}
        if valid:
            stats.update(total_cuts=sum(p['cuts'] for p in parts),
                         median_component_changes_per_window=median([p['mean_changes_per_window'] for p in parts]))
            if f == 0:
                nr = sum(p['boundary']['nref'] for p in parts)
                na = sum(p['boundary']['nalt'] for p in parts)
                matched = sum(p['boundary']['matches'] for p in parts)
                stats.update(median_ari=median([p['ari'] for p in parts]),
                             pooled_truth_f1=2*matched/(nr+na) if nr+na else 0.,
                             truth_counts={'nref':nr, 'nalt':na, 'matches':matched})
        summary['partitions'][name] = stats
    return {'family': f, 'diagnostic': diagnostic,
            'advanced': [k for k,v in summary['contrasts'].items() if v['early_eligible']],
            'summary':summary, 'ledger':{'components':rows, 'folds':folds, 'cache_sha256':digests}}


def evaluate(f, diagnostic=False):
    with threadpool_limits(limits=1):
        return _evaluate(f, diagnostic)


if __name__ == '__main__':
    if len(sys.argv) != 3 or sys.argv[2] not in ('clean','diagnostic'):
        raise SystemExit('Usage: python -I -B work/s4_metrics.py FAMILY clean|diagnostic')
    family = int(sys.argv[1])
    report = evaluate(family, sys.argv[2] == 'diagnostic')
    output = ROOT / f's4-dev-{family}.json'
    output.write_text(json.dumps(report, indent=2, allow_nan=False)+'\n', encoding='utf8')
    print(json.dumps({'family': family, 'advanced':report['advanced'], 'full_gate_complete':False}))
