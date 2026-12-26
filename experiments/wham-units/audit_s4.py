"""Stdlib-only ledger audit, not a model rerun. Usage: python -I -B work/audit_s4.py 0"""
import argparse
import ast
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parent
IMPLEMENTATION = '70f009af703ea99e824871e1fe6d72a9608b15baafe47a36226fd448ba735f5d'
VIEWS = ('clean', 'earlier', 'receiver', 'added')


def reference_arms():
    values = {}
    for node in ast.parse((ROOT / 'unit_decision.py').read_text()).body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
            name = node.targets[0].id
            if name == 'BASE':
                values[name] = ast.literal_eval(node.value)
            elif name == 'QREF':
                assert isinstance(node.value, ast.BinOp) and isinstance(node.value.op, ast.Add)
                assert isinstance(node.value.left, ast.Name) and node.value.left.id == 'BASE'
                values[name] = values['BASE'] + ast.literal_eval(node.value.right)
    assert values['BASE'] == ('P0', 'P1', 'A', 'AQ', 'D', 'B0', 'KB0')
    assert values['QREF'] == values['BASE'] + ('C', 'KC', 'CS')
    return {'C': values['BASE'], 'Q': values['QREF']}


def audit(f):
    data = json.loads((ROOT / f's4-dev-{f}.json').read_text())
    ledger, summary = data['ledger'], data['summary']
    rows, folds = ledger['components'], ledger['folds']
    checks, failures = Counter(), []

    def check(group, condition, detail):
        checks[group] += 1
        if not condition:
            failures.append(detail)

    def equal(group, a, b, detail):
        if isinstance(a, (float, int)) and not isinstance(a, bool):
            check(group, isinstance(b, (float, int)) and math.isclose(a, b, rel_tol=1e-10, abs_tol=1e-12), detail)
        else:
            check(group, a == b, detail)

    check('ledger', data['family'] == f and data['diagnostic'], 'family/diagnostic')
    check('ledger', len(rows) == 16 and sorted(r['number'] for r in rows) == list(range(16)), 'component IDs')
    check('ledger', len(folds) == 4 and sorted(x['fold'] for x in folds) == list(range(4)), 'fold IDs')
    for row in rows:
        check('ledger', row['fold'] == row['number'] % 4, 'row fold')
    for fold in folds:
        k = fold['fold']
        check('ledger', fold['training'] == [i for i in range(16) if i % 4 != k]
              and fold['held_out'] == [i for i in range(16) if i % 4 == k]
              and not set(fold['training']) & set(fold['held_out']), 'split')
        rec = fold['recurrence']
        ids = [i for i, (a, b) in enumerate(zip(rec['train'], rec['test'])) if 2*a >= 12 and 2*b >= 4]
        check('recurrence', ids == rec['ids'] and rec['passed'] == (len(ids) >= 4), 'recurrence reduction')
        held = [r for r in rows if r['fold'] == k]
        check('recurrence', rec['test'] == [sum(r['inventory']['count'][j] >= 2 for r in held) for j in range(8)], 'held recurrence')
    digests = ledger['cache_sha256']
    check('digests', set(digests) == {f'{i}:{v}' for i in range(16) for v in VIEWS}, '64 cache keys')
    for i in range(16):
        matched = json.loads((ROOT / 's4_cache' / f'f{f}-i{i:02d}-clean.json').read_text())['matched']
        for view in VIEWS:
            path = ROOT / 's4_cache' / f'f{f}-i{i:02d}-{view}.npz'
            stamp = json.loads(path.with_suffix('.json').read_text())
            with path.open('rb') as stream:
                hasher = hashlib.sha256()
                for chunk in iter(lambda: stream.read(1024*1024), b''):
                    hasher.update(chunk)
                digest = hasher.hexdigest()
            check('digests', digest == digests[f'{i}:{view}'] == stamp['digest'], path.name)
            check('stamps', (stamp['f'], stamp['i'], stamp['view']) == (f, i, view)
                  and stamp['implementation'] == IMPLEMENTATION and stamp['matched'] == matched, path.stem)
    refs = reference_arms()
    winners, results = {}, {}
    order = sorted(range(16), key=lambda j: (rows[j]['rms'], rows[j]['number']))
    for name, arms in refs.items():
        gains = {'clean': [], 'rotated': []}
        wins = Counter()
        for row in rows:
            for view in gains:
                item = row['views'][view]
                losses = item['loss']
                check('losses', all(math.isfinite(losses[a]) and losses[a] >= 0 for a in arms + (name,)), 'finite losses')
                best = min(arms, key=lambda a: losses[a])
                den = losses[best]
                gain = 1 - losses[name]/den if den > 1e-12 else 0.
                gains[view].append(gain)
                for key, value in {'best': best, 'gain': gain, 'vote': gain > .02, 'denominator_floor': den <= 1e-12}.items():
                    equal('losses', value, item[name][key], f'{name}/{view}/{key}')
                if view == 'clean':
                    wins[best] += 1
                    equal('losses', gain > .02, row['votes'][name], 'row vote')
            equal('losses', gains['clean'][-1] - gains['rotated'][-1], row['clean_minus_rotated'][name], 'delta')
        clean, rotated = gains['clean'], gains['rotated']
        halves = [median([clean[j] for j in part]) for part in (order[:8], order[8:])]
        delta = median([a-b for a, b in zip(clean, rotated)])
        stats = dict(votes=sum(g > .02 for g in clean), n=16, median=median(clean), rotated_median=median(rotated), clean_minus_rotated_median=delta)
        gates = dict(complete_finite_losses=True, votes=stats['votes'] >= 11, median=stats['median'] > .02,
                     rms_halves=min(halves) > 0, rotated_gain=median(rotated) < .02, rotated_difference=delta > 0)
        if name == 'Q':
            gates['recurrence'] = all(x['recurrence']['passed'] for x in folds)
        report = summary['contrasts'][name]
        for key, value in stats.items():
            equal('summary', value, report[key], name + '/' + key)
        for a, b in zip(halves, report['rms_halves']):
            equal('summary', a, b, 'rms half')
        equal('gates', gates, report['gates'], name + '/gates')
        equal('gates', [k for k, v in gates.items() if not v], report['failed'], name + '/failed')
        equal('gates', all(gates.values()), report['early_eligible'], name + '/eligible')
        winners[name] = dict(wins.most_common())
        results[name] = dict(votes=stats['votes'], median=stats['median'], failed=report['failed'])
    check('gates', data['advanced'] == [k for k in ('C', 'Q') if summary['contrasts'][k]['early_eligible']], 'advanced')
    partitions = {}
    for name in ('H', 'D', 'A'):
        parts = [r['partitions'][name] for r in rows]
        report = summary['partitions'][name]
        for part in parts:
            check('partitions', part['windows'] == 25 and len(part['changes_per_window']) == 25 and part['cuts'] == sum(part['changes_per_window']), 'cut count')
            equal('partitions', part['cuts']/25, part['mean_changes_per_window'], 'mean cuts')
        equal('partitions', sum(p['cuts'] for p in parts), report['total_cuts'], 'total cuts')
        equal('partitions', median(p['mean_changes_per_window'] for p in parts), report['median_component_changes_per_window'], 'median changes')
        if f == 0:
            counts = {k: sum(p['boundary'][k] for p in parts) for k in ('nref', 'nalt', 'matches')}
            for row, p in zip(rows, parts):
                truth_cuts = sum(sum(a != b for a, b in zip(w, w[1:])) for w in row['truth'])
                check('partitions', p['boundary']['nref'] == p['cuts'] and p['boundary']['nalt'] == truth_cuts, 'boundary orientation')
                check('partitions', 0 <= p['boundary']['matches'] <= min(p['cuts'], truth_cuts), 'matches bound')
                equal('partitions', 2*p['boundary']['matches']/(p['cuts']+truth_cuts), p['boundary']['f1'], 'component F1')
            equal('partitions', counts, report['truth_counts'], 'pooled counts')
            equal('partitions', 2*counts['matches']/(counts['nref']+counts['nalt']), report['pooled_truth_f1'], 'pooled F1')
            equal('partitions', median(p['ari'] for p in parts), report['median_ari'], 'median ARI')
            partitions[name] = {k: report[k] for k in ('truth_counts', 'pooled_truth_f1', 'median_ari')}
    return dict(family=f, passed=not failures, checks=dict(checks), failures=failures[:12], failure_count=len(failures),
                reference_arms=refs, clean_reference_winners=winners, contrasts=results, switched_partitions=partitions,
                limitations='Ledger arithmetic and cache integrity only; labels/predictions absent, so raw ARI, boundary matches and MSE not independently recomputed. One-bin (100 ms) tolerance can inflate boundary matches for dense cuts; F1 alone is not recovery. Training recurrence counts not independently reconstructed; matched triplets across families not rechecked.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('family', type=int, choices=(0, 1, 2), nargs='+')
    args = parser.parse_args()
    reports = [audit(f) for f in args.family]
    print(json.dumps(reports, separators=(',', ':'), allow_nan=False))
    raise SystemExit(0 if all(r['passed'] for r in reports) else 1)
