"""S42 paired draw summaries, using only sealed post-lock tables."""
import csv
import hashlib
import io
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
POS = ('Binary', 'M0', 'M2', 'Uniform')
NULL = ('Random', 'Drift', 'Wave', 'Spin', 'Noise', 'Flip')
CASES = POS + NULL
BLIND = ('H-U', 'H-X', 'A-U', 'P')
ARMS = BLIND + ('Oracle',)
KEY = ('draw', 'case', 'arm', 'view')
FILES = {
    'A': ('s42-results.csv', 's42-gates.csv', 's42-quality.csv'),
    'P': ('s42-known-results.csv', 's42-known-gates.csv', 's42-known-quality.csv'),
}


def read(name):
    with (ROOT / name).open(encoding='utf-8', newline='') as stream:
        return list(csv.DictReader(stream))


def index(rows, fields):
    out = {tuple(row[k] for k in fields): row for row in rows}
    assert len(out) == len(rows), 'duplicate keys'
    return out


def binary(value):
    assert value in ('0', '1'), value
    return int(value)


def write(name, rows):
    buffer = io.StringIO(newline='')
    writer = csv.DictWriter(buffer, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    content = buffer.getvalue().encode('utf-8')
    path = ROOT / name
    try:
        with path.open('xb') as stream:
            stream.write(content)
    except FileExistsError:
        assert path.read_bytes() == content, f'existing output differs: {name}'


def partition(left, right):
    return dict(both=len(left & right), left_only=len(left - right),
                right_only=len(right - left), neither=24-len(left | right))


def main():
    ledger = json.loads((ROOT / 's42-ledger.json').read_text(encoding='utf-8'))
    for names in FILES.values():
        for name in names:
            assert name in ledger['outputs'], f'unsealed input: {name}'
            assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == ledger['outputs'][name], name

    panels, gates, quality = {}, {}, {}
    for receiver, (result_file, gate_file, quality_file) in FILES.items():
        panels[receiver] = index(read(result_file), KEY)
        gates[receiver] = index(read(gate_file), ('arm',))
        quality[receiver] = index(read(quality_file), ('draw', 'case', 'receiver', 'region'))
        assert set(gates[receiver]) == {(arm,) for arm in ARMS}
        assert len(panels[receiver]) == 24 * 10 * (4 * 4 + 1)
        assert set(row['draw'] for row in panels[receiver].values()) == set(map(str, range(24)))
        assert set(row['case'] for row in panels[receiver].values()) == set(CASES)
        assert set(row['arm'] for row in panels[receiver].values()) == set(ARMS)
        views = {r['view'] for r in panels[receiver].values() if r['arm'] != 'Oracle'}
        assert len(views) == 4
        expected = {(str(d), c, arm, v) for d in range(24) for c in CASES
                    for arm in ARMS for v in (('O',) if arm == 'Oracle' else views)}
        assert set(panels[receiver]) == expected
        streams = {r['receiver'] for r in quality[receiver].values()}
        regions = {r['region'] for r in quality[receiver].values()}
        assert len(streams) == 2 and regions == {'Bridge', 'Future'}
        assert set(quality[receiver]) == {(str(d), c, s, region) for d in range(24)
                                          for c in CASES for s in streams for region in regions}
    assert set(panels['A']) == set(panels['P'])
    # Only quantities fixed at the prefix lock belong here: continuation scores differ.
    locked = ('window', 'L', 'k', 'a', 'q', 'n', 'e', 'rule', 'call', 'counts', 'paths')
    for key, first in panels['A'].items():
        second = panels['P'][key]
        for field in locked:
            assert (field in first) == (field in second)
            if field in first:
                assert first[field] == second[field], (key, field)

    hits = {}
    for receiver, panel in panels.items():
        for c in CASES:
            for arm in ARMS:
                found = set()
                for d in range(24):
                    rows = [r for (draw, case, a, _), r in panel.items()
                            if draw == str(d) and case == c and a == arm]
                    flag = 'detected' if c in POS else 'transfer'
                    if (all if c in POS else any)(binary(r[flag]) for r in rows):
                        found.add(d)
                hits[receiver, c, arm] = found
                assert int(gates[receiver][arm,][c]) == len(found), (receiver, c, arm)
        for arm in ARMS:
            positive = all(len(hits[receiver, c, arm]) >= 20 for c in POS)
            negative = all(len(hits[receiver, c, arm]) <= 3 for c in NULL)
            gate = gates[receiver][arm,]
            assert binary(gate['positive']) == positive
            assert binary(gate['negative']) == negative
            assert binary(gate['overall']) == (positive and negative)

    pairs, switches, measures, noise = [], [], [], []
    for receiver in FILES:
        for case in CASES:
            for left, right in (('H-U', 'A-U'), ('P', 'A-U'), ('H-U', 'H-X')):
                pairs.append(dict(receiver=receiver, case=case, left=left, right=right,
                                  **partition(hits[receiver, case, left], hits[receiver, case, right])))
        totals = {}
        for row in quality[receiver].values():
            key = row['case'], row['region']
            totals.setdefault(key, Counter()).update({k: int(row[k]) for k in
                                                       ('events', 'matched', 'missed', 'extra', 'wrong')})
        for case in CASES:
            for region in ('Bridge', 'Future'):
                measures.append(dict(case=case, receiver=receiver, region=region, **totals[case, region]))
        for arm in BLIND:
            rows = [r for r in panels[receiver].values() if r['case'] == 'Noise' and r['arm'] == arm]
            assert len(rows) == 96
            noise.append(dict(receiver=receiver, arm=arm, peaks=sum(int(r['L']) for r in rows),
                              nonempty_views=sum(int(r['L']) > 0 for r in rows),
                              prefix_draws=sum(any(binary(r['call']) for r in rows if int(r['draw']) == d)
                                               for d in range(24)),
                              transfer_draws=sum(any(binary(r['transfer']) for r in rows if int(r['draw']) == d)
                                                 for d in range(24))))
    for case in CASES:
        for arm in ARMS:
            a, p = hits['A', case, arm], hits['P', case, arm]
            switches.append(dict(case=case, arm=arm, A=len(a), P=len(p), both=len(a & p),
                                 A_only=len(a-p), P_only=len(p-a), neither=24-len(a | p)))
    for name, rows in (('s42-pairs.csv', pairs), ('s42-switch.csv', switches),
                       ('s42-measurement.csv', measures), ('s42-noise.csv', noise)):
        write(name, rows)
    advantage = all(binary(gates[r]['A-U',]['overall']) and
                    all(len(hits[r, c, 'A-U']) > len(hits[r, c, 'H-U']) for c in POS[1:])
                    for r in FILES)
    print('Registered A-U advantage:', 'PASS' if advantage else 'FAIL')
    cross = all(binary(gates[r]['H-X',]['overall']) and
                all(len(hits[r, c, 'H-X']) > len(hits[r, c, 'H-U']) for c in POS[1:])
                for r in FILES)
    print('Registered H-X advantage:', 'PASS' if cross else 'FAIL')
    print('Verified six sealed inputs; wrote or compared four summaries.')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    main()
