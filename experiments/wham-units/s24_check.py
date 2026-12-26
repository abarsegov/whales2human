import csv
import json
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
ARMS = ('H', 'HR', 'D', 'U', 'V', 'P')
CONDS = ('Cal', 'A', 'B', 'E', 'Missing', 'Reverse', 'Null', 'Noise')
METHODS = ('pair', 'triple')
POSITIVE = ('A', 'B', 'E')


def fail(message):
    raise AssertionError(message)


def require(condition, message):
    if not condition:
        fail(message)


def read_csv(name, fields):
    with (ROOT / name).open(newline='', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        require(reader.fieldnames is not None and len(reader.fieldnames) == len(set(reader.fieldnames)), name + ': duplicate/missing header')
        require(set(fields) <= set(reader.fieldnames), name + ': missing columns')
        return list(reader)


def integer(value, label):
    require(isinstance(value, str) and value.strip() == value and value not in ('', '+', '-'), label + ': missing integer')
    try:
        n = int(value)
    except ValueError:
        fail(label + ': invalid integer')
    require(str(n) == value, label + ': noncanonical integer')
    return n


def expected(row, field, value, label):
    if value is None:
        require(row[field] == '', label + ': ' + field + ' must be blank')
    else:
        require(integer(row[field], label + ':' + field) == int(value), label + ': wrong ' + field)


def indexed(rows, fields, expected_keys, label):
    out = {}
    for row in rows:
        key = tuple(integer(row[f], label + ':' + f) if f == 'draw' else row[f] for f in fields)
        require(key in expected_keys, label + ': unexpected key ' + str(key))
        require(key not in out, label + ': duplicate key ' + str(key))
        out[key] = row
    require(set(out) == expected_keys, label + ': incomplete coverage')
    return out


def main():
    pick_fields = ('arm', 'condition', 'method', 'draw', 'n', 'q', 'j', 't', 'k', 's', 'qt', 'qs', 'ts', 'score')
    all_keys = {(a, c, m, d) for a in ARMS for c in CONDS for m in METHODS for d in (range(24) if c == 'Cal' else range(24, 48))}
    picks = indexed(read_csv('s24-picks.csv', pick_fields), ('arm', 'condition', 'method', 'draw'), all_keys, 'picks')
    perm = [np.random.Generator(np.random.PCG64(np.random.SeedSequence([26122724, 1000, side]))).permutation(24) for side in (0, 1)]
    truth = {}
    for d in range(24, 48):
        rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence([26122724, d, 0])))
        length = int(rng.integers(16, 25))
        q, t, s = (int(x) for x in rng.integers(1, 40 - length, size=3))
        truth[d] = (length, q, t, s)
    for key, row in picks.items():
        a, c, m, d = key
        n = integer(row['n'], str(key) + ':n')
        require(12 <= n <= 28, str(key) + ': illegal length')
        for f in ('q', 't') + (('s',) if m == 'triple' else ()):
            v = integer(row[f], str(key) + ':' + f)
            require(0 <= v <= 40 - n, str(key) + ': illegal start ' + f)
        for f in ('j',) + (('k',) if m == 'triple' else ()):
            v = integer(row[f], str(key) + ':' + f)
            require(0 <= v < 24, str(key) + ': illegal bank index ' + f)
        qt = integer(row['qt'], str(key) + ':qt')
        score = integer(row['score'], str(key) + ':score')
        if m == 'pair':
            for f in ('k', 's', 'qs', 'ts'):
                require(row[f] == '', str(key) + ': pair ' + f + ' must be blank')
            require(score == qt, str(key) + ': pair score mismatch')
        else:
            qs = integer(row['qs'], str(key) + ':qs')
            ts = integer(row['ts'], str(key) + ':ts')
            require(score == min(qt, qs, ts), str(key) + ': triple score mismatch')
    for a in ARMS:
        for d in range(24, 48):
            x, y = (picks[(a, c, 'pair', d)] for c in ('A', 'Missing'))
            require(all(x[f] == y[f] for f in ('n', 'q', 'j', 't', 'k', 's', 'qt', 'qs', 'ts', 'score')), f'{a} {d}: A/Missing pair differs')
    with (ROOT / 's24-limits.json').open(encoding='utf-8-sig') as f:
        limits = json.load(f, object_pairs_hook=unique_object)
    require(set(limits) == set(ARMS), 'limits: wrong arms')
    for a in ARMS:
        require(isinstance(limits[a], dict) and set(limits[a]) == set(METHODS), 'limits: wrong methods')
        for m in METHODS:
            threshold = limits[a][m]
            require(type(threshold) is int, 'limits: threshold must be integer')
            require(threshold == max(int(picks[(a, 'Cal', m, d)]['score']) for d in range(24)), f'{a}/{m}: incorrect calibration threshold')
    table_fields = ('arm', 'condition', 'method', 'draw', 'target', 'support', 'call', 'target_ok', 'qt_local', 'identity', 'local', 'detected')
    test_keys = {k for k in all_keys if k[1] != 'Cal'}
    table = indexed(read_csv('s24-table.csv', table_fields), ('arm', 'condition', 'method', 'draw'), test_keys, 'table')
    result = {}
    for key, row in table.items():
        a, c, m, d = key
        p = picks[key]
        n, q, t = (int(p[f]) for f in ('n', 'q', 't'))
        target = int(perm[0][int(p['j'])]) + 24
        support = int(perm[1][int(p['k'])]) + 24 if m == 'triple' else None
        call = int(int(p['score']) > limits[a][m])
        expected(row, 'target', target, str(key))
        expected(row, 'support', support, str(key))
        expected(row, 'call', call, str(key))
        if c not in ('A', 'B', 'E', 'Missing'):
            for f in ('target_ok', 'qt_local', 'identity', 'local', 'detected'):
                expected(row, f, None, str(key))
            result[key] = {'call': call}
            continue
        L, tq, tt, ts = truth[d]
        target_ok = int(target == d)
        qt_local = int(target_ok and abs(q - tq) <= 2 and abs(q + n - (tq + L)) <= 2 and abs(t - tt) <= 2 and abs(t + n - (tt + L)) <= 2)
        if m == 'triple' and c == 'Missing':
            identity = local = detected = None
        elif m == 'pair':
            identity, local = target_ok, qt_local
            detected = int(local and call)
        else:
            s = int(p['s'])
            identity = int(target_ok and support == d)
            local = int(qt_local and support == d and abs(s - ts) <= 2 and abs(s + n - (ts + L)) <= 2)
            detected = int(local and call)
        vals = dict(target_ok=target_ok, qt_local=qt_local, identity=identity, local=local, detected=detected)
        for f, value in vals.items():
            expected(row, f, value, str(key))
        result[key] = dict(vals, call=call)
    summary_fields = ('arm', 'method', 'target_all', 'qt_all', 'identity_all', 'local_all', 'detected_all', 'A_qt', 'Missing_qt', 'Missing_calls', 'Reverse_calls', 'Null_calls', 'Noise_calls', 'gains', 'losses', 'advantage', 'reliable', 'detection')
    summaries = indexed(read_csv('s24-summary.csv', summary_fields), ('arm', 'method'), {(a, m) for a in ARMS for m in METHODS}, 'summary')
    for a in ARMS:
        sets = {}
        for m in METHODS:
            sets[m] = {field: {d for d in range(24, 48) if all(result[(a, c, m, d)][field] for c in POSITIVE)} for field in ('target_ok', 'qt_local', 'identity', 'local', 'detected')}
        for m in METHODS:
            row = summaries[(a, m)]
            st = sets[m]
            vals = {'target_all': len(st['target_ok']), 'qt_all': len(st['qt_local']), 'identity_all': len(st['identity']), 'local_all': len(st['local']), 'detected_all': len(st['detected'])}
            for c in ('A', 'Missing'):
                vals[c + '_qt'] = sum(result[(a, c, m, d)]['qt_local'] for d in range(24, 48))
            for c in ('Missing', 'Reverse', 'Null', 'Noise'):
                vals[c + '_calls'] = sum(result[(a, c, m, d)]['call'] for d in range(24, 48))
            if m == 'triple':
                pair, triple = sets['pair'], sets['triple']
                vals['gains'] = len(triple['qt_local'] - pair['qt_local'])
                vals['losses'] = len(pair['qt_local'] - triple['qt_local'])
                vals['advantage'] = int(len(triple['qt_local']) >= len(pair['qt_local']) + 5 and len(triple['target_ok']) >= len(pair['target_ok']))
            else:
                vals.update(gains=None, losses=None, advantage=None)
            vals['reliable'] = int(vals['local_all'] >= 20)
            negatives = ('Reverse', 'Null', 'Noise', 'Missing') if m == 'triple' else ('Reverse', 'Null', 'Noise')
            vals['detection'] = int(vals['detected_all'] >= 20 and all(vals[c + '_calls'] <= 3 for c in negatives))
            for f, value in vals.items():
                expected(row, f, value, f'summary {a}/{m}')
    print('PASS: 2304 proposals, 12 calibrated thresholds, 2016 decision rows, 12 summaries; truth replay and gates agree.')
    print('Scope: audit checks sealed proposals and decisions, not feature arithmetic or global search optimality.')


def unique_object(pairs):
    out = {}
    for key, value in pairs:
        require(key not in out, 'JSON duplicate key: ' + key)
        out[key] = value
    return out


if __name__ == '__main__':
    main()
