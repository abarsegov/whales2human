"""RFA-01 offline control-flow audit; detector, reads, pool and links are substitutes.

Synthetic screens include impossible empty-train states. This does not test acoustic
performance, real links, worker processes, geometry, or production data completeness.
"""
import contextlib
import io
import json
import shutil
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent / 'pacific-boxes'))
import seek
import hear
import refill


def run():
    # Exercise look itself: raw count is measured before the high-band filter.
    def fake_clicks(e, high):
        n = 101
        return np.arange(n, dtype=float), np.full(n, 10.), np.r_[np.full(3, 10.), np.full(98, 30.)], 1.
    with patch.object(seek, 'envelope', return_value=np.ones(1)), patch.object(seek, 'clicks', side_effect=fake_clicks), patch.object(seek, 'trains', return_value=[]):
        s = seek.look(np.zeros(128), 64)
    assert s[2:4] == [101, 3], s

    # Deterministic, geometry-independent stand-in; the real detector is RFA-02.
    class Detector:
        @staticmethod
        def detect(x, **how):
            assert x.shape == (4, 8) and how['thr'] == hear.THR
            return np.arange(20, dtype=float).reshape(2, 10), np.array([1., 10.])
        @staticmethod
        def usable(d):
            return d[:1]
    class Pool:
        def __init__(self, jobs): pass
        def __enter__(self): return self
        def __exit__(self, *args): pass
        def map(self, fn, tasks):
            tasks = list(tasks)
            trace.extend(Path(t[1]).stem for t in tasks)
            return map(fn, tasks)
    def copy_link(source, target):
        shutil.copyfile(source, target)
    def snapshot(path):
        return path.read_bytes()
    def read_npz(path):
        with np.load(path) as z:
            return {k: z[k].copy() for k in z.files}
    def same(a, b):
        assert a.keys() == b.keys()
        for k in a: np.testing.assert_array_equal(a[k], b[k])

    trace = []
    with tempfile.TemporaryDirectory(prefix='rfa01-', dir=Path.cwd()) as temp:
        base = Path(temp)
        work, dest = base / 'work', base / 'dest'
        (work / 'clicks').mkdir(parents=True)
        sets = {}
        for accepted in (False, True):
            for count in (0, 99, 100, 101, 299, 300):
                name = ('a' if accepted else 'r') + str(count)
                sets[name] = [name + str(i) for i in range(4)]
                np.savez(work / 'clicks' / (name + '.npz'), d=np.zeros((0, 10)), noise=np.zeros(0), screen=np.array([count, min(count, 3), 0, 0, 0, 0]), heard=accepted)
        sets['missing'] = ['missing'] * 4
        (work / 'sets.json').write_text(json.dumps({'place': 'test', 'sets': sets}))
        np.savez(work / 'clicks' / 'ignored.tmp.npz', heard=False, screen=np.array([300]))
        original = {p.name: snapshot(p) for p in (work / 'clicks').glob('*.npz')}
        fail = {'r101': True}
        def load(names, second=None):
            if names[0].startswith('r101') and fail['r101']:
                fail['r101'] = False
                raise RuntimeError('simulated read failure')
            return np.zeros((4, 8))
        def call_main():
            with contextlib.redirect_stdout(io.StringIO()) as out:
                refill.main(work, dest, 1)
            return out.getvalue().strip()
        with patch.object(refill, 'ProcessPoolExecutor', Pool), patch.object(refill.os, 'symlink', side_effect=copy_link), patch.object(refill.box, 'use', return_value={}), patch.dict(refill.A.PLACES, {'test': object()}), patch.object(hear, 'L', Detector), patch.object(hear, 'load', side_effect=load):
            result = call_main()
            assert trace == ['r100', 'r101', 'r299', 'r300'], trace
            assert '4 sets' in result and '3 read, 1 not' in result, result
            assert not (dest / 'clicks' / 'r101.npz').exists()
            assert 'RuntimeError' in (dest / 'errors.txt').read_text()
            assert not (dest / 'clicks' / 'ignored.tmp.npz').exists()
            assert not (dest / 'clicks' / 'missing.npz').exists()
            for name in ['r0', 'r99'] + ['a' + str(n) for n in (0, 99, 100, 101, 299, 300)]:
                assert snapshot(dest / 'clicks' / (name + '.npz')) == original[name + '.npz']
            trace.clear()
            result = call_main()
            # Already present targets are still scheduled; read() returns zero for them.
            assert trace == ['r100', 'r101', 'r299', 'r300'] and '4 read, 0 not' in result
            assert (dest / 'clicks' / 'r101.npz').exists()
            before = {p.name: snapshot(p) for p in (dest / 'clicks').glob('*.npz')}
            trace.clear()
            call_main()
            assert before == {p.name: snapshot(p) for p in (dest / 'clicks').glob('*.npz')}
            # Direct hear.detect for identical input/settings and forced passing screen.
            screen = np.array([100, 3, 0, 10, 0, 0])
            direct = base / 'direct' / 'clicks' / 'x.npz'
            direct.parent.mkdir(parents=True)
            with patch.object(hear, 'read', return_value=np.zeros(8)), patch.object(seek, 'look', return_value=[64000, 1, *screen, 0, '']):
                assert hear.detect((sets['r100'], direct, {'thr': hear.THR})) == 2
            rejected = base / 'direct' / 'clicks' / 'rejected.npz'
            with patch.object(hear, 'read', return_value=np.zeros(8)), patch.object(seek, 'look', return_value=s):
                assert hear.detect((sets['r101'], rejected, {'thr': hear.THR})) == 1
            check = read_npz(rejected)
            assert not check['heard'] and check['screen'][:2].tolist() == [101, 3] and refill.lost(rejected)
            repaired = base / 'direct' / 'clicks' / 'repair.npz'
            assert refill.read((sets['r100'], repaired, screen, {'thr': hear.THR})) == 1
            same(read_npz(direct), read_npz(repaired))
            z = read_npz(dest / 'clicks' / 'r100.npz')
            assert z['screen'].tolist() == [100, 3, 0, 0, 0, 0] and bool(z['heard'])
            # Stale pre-existing eligible target is counted as read without replacement.
            stale = base / 'stale'
            (stale / 'clicks').mkdir(parents=True)
            (stale / 'clicks' / 'r100.npz').write_bytes(b'stale')
            dest = stale
            trace.clear()
            result = call_main()
            assert snapshot(stale / 'clicks' / 'r100.npz') == b'stale' and '4 read, 0 not' in result
        assert all(snapshot(work / 'clicks' / n) == data for n, data in original.items())
    print('RFA-01: boundary selection, seek counts, detect/refill handoff, retry, rerun and stale target checks passed')
    print('screen[0] is unfiltered count; heard in refill means processed, not old-gate acceptance')
    print('Scheduled rejected counts: 100 101 299 300. First pass 3 read and 1 error. Retry 4 read. Stale file untouched but counted.')
    print('Limit: synthetic I/O and detector, inline pool, copy instead of symlink; no worker geometry or acoustic validation')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
