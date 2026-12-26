"""Audit pinned strangers pools; default uses invented records only, no depth scoring.

Python 3 with numpy==2.2.6 and git. Field inspection requires --field.
"""
import argparse
import ast
import csv
import datetime as dt
import io
import subprocess
from pathlib import Path

import numpy as np

REV = '7db71c20e8e1c1e0c22dfd33562076ea35899f2d'
REPO = None
BASE = 'experiments/'
SEASONS = {'ble508', 'ble501', 'sav505', 'sav509', 'sav510', 'sav679', 'wil379', 'wil504', 'wil511', 'wil532'}


def blob(path):
    return subprocess.check_output(['git', '-C', str(REPO), 'show', REV + ':' + BASE + path], text=True, encoding='utf-8')


def implementation(path):
    # Only definitions are executed: the guarded CLI never runs.
    namespace = {'__name__': 'rf_audit_module'}
    exec(compile(blob(path), path, 'exec'), namespace)
    return namespace['Whales']


def wrapper_init(original):
    source = blob('own-recorder/own_depth.py')
    tree = ast.parse(source)
    definitions = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == 'init']
    assert len(definitions) == 1 and 'm.Whales.__init__ = init' in source
    scope = {'first': original}
    exec(compile(ast.fix_missing_locations(ast.Module(body=definitions, type_ignores=[])), '<wrapper>', 'exec'), scope)
    return scope['init']


def rows(path, filtered=False):
    records = csv.DictReader(io.StringIO(blob(path)))
    return [(r['deployment'], r['file'], float(r['depth']), float(r['range']), float(r['bearing']))
            for r in records if not filtered or r['deployment'] in SEASONS]


def audit(label, cls, data):
    # Repeat for first-scored site and the correction's deployment identity.
    for mode in ('site', 'own'):
        original = cls.__init__
        try:
            if mode == 'own':
                cls.__init__ = wrapper_init(original)
            w = cls(data)
        finally:
            cls.__init__ = original
        expected_station = np.array([r[0][:3] if mode == 'site' else r[0] for r in data])
        if not np.array_equal(w.station, expected_station):
            raise RuntimeError('Wrapper station mismatch')
        # Independent scalar reconstruction from input columns, with no depth used.
        days = np.array([dt.datetime.strptime(r[1][:8], '%Y%m%d').date().toordinal() for r in data])
        dep = np.array([r[0] for r in data])
        radius = np.array([r[3] for r in data])
        angle = np.deg2rad([r[4] for r in data])
        expected = []
        for i, q in enumerate(data):
            same = (np.char.startswith(dep, q[0][:3]) if mode == 'site' else dep == q[0])
            delta = angle - angle[i]
            distance = np.hypot(radius * np.cos(delta) - radius[i], radius * np.sin(delta))
            expected.append(np.flatnonzero(same & (abs(days - days[i]) >= 3) & (distance < 700)))
        # Probe each selected mean with deterministic data independent of true depths.
        # This tests numerical agreement, not exact set equality in case of collisions.
        gen = np.random.default_rng(271828)
        mismatches = 0
        for _ in range(3):
            probe = gen.normal(size=len(data))
            actual = w.strangers(probe)
            ref = np.array([probe[q] - np.mean(probe[c]) if len(c) >= 3 else np.nan
                            for q, c in enumerate(expected)])
            mismatches += int(np.count_nonzero(~np.isclose(actual, ref, rtol=1e-11, atol=1e-11, equal_nan=True)))
        selected = [c if len(c) >= 3 else [] for c in expected]
        cross = sum(data[q][0] != data[k][0] for q, pool in enumerate(selected) for k in pool)
        print(f'{label} {mode}: whales={len(data)} candidate_links={sum(map(len, expected))} '
              f'usable_whales={sum(len(c) > 0 for c in selected)} '
              f'selected_links={sum(map(len, selected))} cross_deployment_links={cross} '
              f'fallback_links=0 (no fallback branch in pinned strangers) probe_mismatches={mismatches}')
        if mismatches or (mode == 'own' and cross):
            raise RuntimeError('Pool invariant failed')


def main():
    global REPO
    parser = argparse.ArgumentParser()
    parser.add_argument('--repo', required=True, type=Path, help='Path to local pinned Git repository')
    parser.add_argument('--field', action='store_true', help='Explicitly run on pinned field tables')
    args = parser.parse_args()
    REPO = args.repo
    classes = [implementation('depth-elsewhere/elsewhere.py'), implementation('depth-ahead/whales.py'),
               implementation('depth-by-distance/whales.py')]
    # Pairs at multiple dates and two deployments exercise near, time, and recorder boundaries.
    fixture = [(dep, f'202001{day:02d}T000000', 500., radius, angle)
               for dep in ('abc001', 'abc002') for day in (1, 2, 4, 7, 10)
               for radius, angle in ((100., 0.), (100., 30.), (900., 180.))]
    for k, cls in enumerate(classes):
        audit(f'synthetic-{k}', cls, fixture)
    if args.field:
        audit('elsewhere', classes[0], rows('depth-elsewhere/elsewhere.csv'))
        audit('escarpment', classes[0], rows('depth-elsewhere/escarpment.csv'))
        audit('ahead-test', classes[1], rows('depth-ahead/whales.csv', True))
        audit('distance-test', classes[2], rows('depth-by-distance/whales.csv', True))


if __name__ == '__main__':
    main()
