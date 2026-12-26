"""RB-05–06. Rolling replacement protocol on the active-screened input schedule."""
from fractions import Fraction as F
from pathlib import Path
import sys

from release_limit import counts, edge, intervals
from release_rows import block, candidates, inputs, online


def schedule(events, choices, lag, replace=True):
    # choices have already passed inactive-at-issue and donor checks.
    # Send only the issue and row index to the scheduling rule.
    ticks = [(x.t, 2, x.cue.line) for x in choices]
    for b in events:
        if b.focal:
            ticks.extend([(b.start, 0, b.start), (b.end, 1, b.start)])
    hits = {}
    issued = superseded = expired = 0
    pending = hold = None
    for t, kind, key in sorted(ticks):
        if pending and (pending[0] < t or (kind == 2 and pending[0] == t)):
            pending = None
            expired += 1
        if kind == 0:
            if pending:
                assert key not in hits
                hits[key] = pending[1]
                pending = None
        elif kind == 1:
            if key in hits:
                hold = t + lag
        elif hold is None or t >= hold:
            if pending and not replace:
                continue
            if pending:
                superseded += 1
            issued += 1
            pending = (t + 10, key)
    trailing = int(pending is not None)
    assert issued == len(hits) + superseded + expired + trailing
    truth = {x.cue.line: x.target for x in choices}
    assert all(truth[cue] == target for target, cue in hits.items())
    return hits, issued, superseded, expired, trailing


def compare(records, groups, table, lag):
    totals = [0] * 9
    upper = counts(table, lag)
    for k, g in groups.items():
        on, n, *_ = schedule(records[k], g, lag, False)
        assert (n, len(on)) == online(g, lag)
        new, issues, cancelled, expired, trailing = schedule(records[k], g, lag)
        common = set(on).intersection(new)
        changed = sum(on[t] != new[t] for t in common)
        row = [len(on), len(new), issues, cancelled, expired, trailing, len(common), changed, len(set(on)-set(new))]
        totals = [a+b for a, b in zip(totals, row)]
    print(f'{float(lag):.7f}', sum(upper.values()), *totals)


def raw_check(records, groups, lag):
    from release_events import simulate
    hits = first = issued = lost = outside = strict_first = 0
    for k, g in groups.items():
        for replace in (True, False):
            target, n, z, _, _ = schedule(records[k], g, lag, replace)
            match = simulate(records[k], lag, replace, False)
            assert (match['hits'], match['issued'], match['replaced']) == (target, n, z), (k, lag, replace)
            strict = simulate(records[k], lag, replace, True)
            if replace:
                hits += len(strict['hits'])
                issued += strict['issued']
                lost += strict['lost']
                first += len(target)
                if block(k) != '2015-03-02':
                    outside += len(strict['hits'])
            else:
                strict_first += len(strict['hits'])
    print(f'{float(lag):.7f}', first, strict_first, hits, issued, lost, outside)


if __name__ == '__main__':
    records = inputs(*map(Path, sys.argv[1:-1]))
    groups = {k: list(candidates(v)) for k, v in records.items()}
    table = intervals(groups)
    last, *_ = edge(table)
    lags = (F(0), F(1, 2), last, F(1))
    if sys.argv[-1] == 'replace':
        print('hold bound first rolling issues superseded expired unresolved common changed lost-first-targets')
        for lag in lags:
            compare(records, groups, table, lag)
    elif sys.argv[-1] == 'verify':
        print('hold matched-rolling strict-first strict-rolling strict-issues lost-extra-hold strict-outside-March2')
        for lag in lags:
            raw_check(records, groups, lag)
    else:
        raise ValueError(sys.argv[-1])
