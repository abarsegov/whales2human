import csv
import json
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
PANELS = ('Real', 'Binary')
ARMS = ('H', 'HR', 'D', 'U', 'V', 'P')
CONDS = ('Cal', 'A', 'B', 'E', 'Missing', 'Reverse', 'Orphan', 'Null', 'Noise')
POS = ('A', 'B', 'E')
NEG = ('Missing', 'Reverse', 'Orphan', 'Null', 'Noise')
RULES = ('Triangle', 'Edge')

def require(ok, message):
    if not ok:
        raise AssertionError(message)

def integer(s):
    require(isinstance(s, str), 'integer is not text')
    try:
        value = int(s)
    except ValueError:
        raise AssertionError('invalid integer: ' + repr(s))
    require(str(value) == s, 'noncanonical integer: ' + repr(s))
    return value

def read(name, fields, keys, domain):
    with (ROOT / name).open(newline='', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        require(reader.fieldnames == fields.split(), name + ': header mismatch')
        result = {}
        for row in reader:
            require(None not in row and all(v is not None for v in row.values()), name + ': malformed row')
            key = tuple(integer(row[k]) if k == 'draw' else row[k] for k in keys)
            require(key in domain and key not in result, name + ': unexpected or duplicate key ' + str(key))
            result[key] = row
        require(set(result) == domain, name + ': missing keys')
        return result

def expect(row, field, value, context):
    require(row[field] == ('' if value is None else str(int(value))), context + ': wrong ' + field)

def unique(pairs):
    obj = {}
    for k, v in pairs:
        require(k not in obj, 'duplicate JSON key ' + k)
        obj[k] = v
    return obj

def main():
    keys = {(p, a, c, m, d) for p in PANELS for a in ARMS for c in CONDS for m in ('pair', 'triple') for d in (range(24) if c == 'Cal' else range(24, 48))}
    picks = read('s26-picks.csv', 'panel arm condition method draw n q j t k s qt qs ts score', ('panel', 'arm', 'condition', 'method', 'draw'), keys)
    numeric = ('n', 'q', 'j', 't', 'qt', 'score')
    for key, row in picks.items():
        for f in numeric:
            integer(row[f])
        n = int(row['n'])
        require(12 <= n <= 28 and all(0 <= int(row[f]) <= 40-n for f in ('q', 't')) and 0 <= int(row['j']) < 24, str(key) + ': invalid geometry')
        if key[3] == 'pair':
            require(all(row[f] == '' for f in ('k', 's', 'qs', 'ts')) and row['score'] == row['qt'], str(key) + ': invalid pair')
        else:
            for f in ('k', 's', 'qs', 'ts'):
                integer(row[f])
            require(0 <= int(row['k']) < 24 and 0 <= int(row['s']) <= 40-n and int(row['score']) == min(int(row[f]) for f in ('qt', 'qs', 'ts')), str(key) + ': invalid triple')
    for a in ARMS:
        for d in range(24, 48):
            for p in PANELS:
                x, y = (picks[p, a, c, 'pair', d] for c in ('A', 'Missing'))
                require(all(x[f] == y[f] for f in numeric + ('k', 's', 'qs', 'ts')), f'{p}/{a}/{d}: A/Missing pair differs')
            for m in ('pair', 'triple'):
                x, y = (picks[p, a, 'Noise', m, d] for p in PANELS)
                require(all(x[f] == y[f] for f in numeric + ('k', 's', 'qs', 'ts')), f'{a}/{d}: Noise picks differ')
    with (ROOT / 's26-limits.json').open(encoding='utf-8-sig') as f:
        limits = json.load(f, object_pairs_hook=unique)
    require(isinstance(limits, dict) and set(limits) == set(ARMS), 'limits: arms')
    for a in ARMS:
        obj = limits[a]
        require(isinstance(obj, dict) and set(obj) == set(RULES + PANELS), 'limits: keys')
        for p in PANELS:
            require(isinstance(obj[p], dict) and set(obj[p]) == set(RULES), 'limits: panel keys')
            for rule, method in (('Triangle', 'triple'), ('Edge', 'pair')):
                value = obj[p][rule]
                require(type(value) is int and value == max(int(picks[p, a, 'Cal', method, d]['score']) for d in range(24)), f'limits: {p}/{a}/{rule}')
        for rule in RULES:
            require(type(obj[rule]) is int and obj[rule] == max(obj[p][rule] for p in PANELS), f'limits: pooled {a}/{rule}')
        require(obj['Edge'] >= obj['Triangle'], f'limits: Edge below Triangle {a}')
    perms = [np.random.default_rng(np.random.SeedSequence([26122726, 1000, side])).permutation(24) for side in (0, 1)]
    truth = {}
    for d in range(24, 48):
        g = np.random.Generator(np.random.PCG64(np.random.SeedSequence([26122726, d, 0])))
        length = int(g.integers(16, 25))
        starts = tuple(int(x) for x in g.integers(1, 40-length, size=3))
        while True:
            motif = g.uniform(-.9, .9, length)
            motif[-1] = motif[0]
            signs = motif >= 0
            if not np.array_equal(signs, signs[::-1]):
                break
        truth[d] = length, starts
    domain = {(p, a, c, d) for p in PANELS for a in ARMS for c in CONDS[1:] for d in range(24, 48)}
    table = read('s26-table.csv', 'panel arm condition draw target support local score Triangle Edge', ('panel', 'arm', 'condition', 'draw'), domain)
    results = {}
    for key, row in table.items():
        p, a, c, d = key
        pick = picks[p, a, c, 'triple', d]
        n = int(pick['n'])
        target = int(perms[0][int(pick['j'])]) + 24
        support = int(perms[1][int(pick['k'])]) + 24
        length, starts = truth[d]
        local = int(target == d and support == d and all(abs(x-y) <= 2 and abs(x+n-y-length) <= 2 for x, y in zip((int(pick['q']), int(pick['t']), int(pick['s'])), starts))) if c in POS else None
        calls = {rule: int(int(pick['score']) > limits[a][rule]) for rule in RULES}
        for f, v in dict(target=target, support=support, local=local, score=int(pick['score']), **calls).items():
            expect(row, f, v, str(key))
        require(calls['Edge'] <= calls['Triangle'], str(key) + ': nested calls')
        results[key] = (local, calls)
    summaries = read('s26-summary.csv', 'panel arm rule localized detected declared A B E Missing Reverse Orphan Null Noise lost rmMissing rmReverse rmOrphan usable repair specific', ('panel', 'arm', 'rule'), {(p, a, r) for p in PANELS for a in ARMS for r in RULES})
    computed = {}
    for p in PANELS:
        for a in ARMS:
            joint_local = {d for d in range(24, 48) if all(results[p, a, c, d][0] for c in POS)}
            for rule in RULES:
                declared = {d for d in range(24, 48) if all(results[p, a, c, d][1][rule] for c in POS)}
                detected = joint_local & declared
                calls = {c: {d for d in range(24, 48) if results[p, a, c, d][1][rule]} for c in CONDS[1:]}
                computed[p, a, rule] = (declared, detected, calls)
    for p in PANELS:
        for a in ARMS:
            for rule in RULES:
                declared, detected, calls = computed[p, a, rule]
                tri_declared, tri_detected, tri_calls = computed[p, a, 'Triangle']
                localized = sum(all(results[p, a, c, d][0] for c in POS) for d in range(24, 48))
                lost = len(tri_detected - detected) if rule == 'Edge' else 0
                removed = {c: len(tri_calls[c] - calls[c]) if rule == 'Edge' else 0 for c in ('Missing', 'Reverse', 'Orphan')}
                usable = int(len(detected) >= 20 and all(len(calls[c]) <= 3 for c in NEG))
                repair = int(rule == 'Edge' and usable and max(removed.values()) >= 5 and lost <= 2)
                specific = None if p == 'Real' else int(usable and all(len(computed['Real', a, rule][2][c]) <= 3 for c in POS))
                vals = dict(localized=localized, detected=len(detected), declared=len(declared), lost=lost, usable=usable, repair=repair, specific=specific, **{c: len(calls[c]) for c in CONDS[1:]}, **{'rm'+c: removed[c] for c in removed})
                for field, value in vals.items():
                    expect(summaries[p, a, rule], field, value, f'summary {p}/{a}/{rule}')
    paired = read('s26-paired.csv', 'arm rule neither binary_only real_only both', ('arm', 'rule'), {(a, r) for a in ARMS for r in RULES})
    for a in ARMS:
        for rule in RULES:
            binary = computed['Binary', a, rule][0]
            real = computed['Real', a, rule][0]
            universe = set(range(24, 48))
            vals = dict(neither=len(universe - binary - real), binary_only=len(binary-real), real_only=len(real-binary), both=len(binary & real))
            for field, value in vals.items():
                expect(paired[a, rule], field, value, f'paired {a}/{rule}')
    print('PASS: S26 reporting, thresholds, geometry, paired outcomes and gates agree; search optimality and feature integrity not assessed.')

if __name__ == '__main__':
    main()
