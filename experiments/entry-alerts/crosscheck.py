"""FL147 direct four-policy roster and independent marked-only H-G check.

Place alongside panel.py; run from its repository: python -I -B crosscheck.py ARCHIVE.
Uses panel.raw/roster/Grid (including profile/prior construction), but never
Grid.fit, panel.scores, labels.py or mechanism.py. No data are redistributed.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import panel
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache

def mean(xs):
    xs = list(xs)
    return sum(xs, F(0)) / len(xs)

def independent_gain(grid, omitted):
    # Explicit group exclusions and equal-group residual training; retain exact
    # rational arithmetic. Only marked minutes enter the loss numerator.
    @lru_cache(None)
    def base(state, excluded):
        profiles = [v for d,v in grid.profiles[state].items() if d not in excluded]
        if len(profiles) < 3 or sum(v[0] for v in profiles) < 10:
            return None
        return mean(v[1] for v in profiles)
    shifts = {}
    for held in grid.days:
        if held == omitted:
            continue
        residuals = defaultdict(list)
        for row in grid.mark:
            if row.group in (held, omitted):
                continue
            p = base(row.state, frozenset((held, omitted, row.group)))
            if p is not None:
                residuals[row.group].append(F(row.outcome)-p)
        if residuals:
            shifts[held] = mean(mean(v) for v in residuals.values())
    denominators = Counter()
    numerators = defaultdict(F)
    marks = changed = 0
    for row in grid.rows:
        if row.group not in shifts:
            continue
        excluded = frozenset((omitted, row.group))
        p = base(row.state, excluded)
        if p is None:
            continue
        denominators[row.group] += 1
        if not row.mark:
            continue
        marks += 1
        supported = any(base(s, excluded) is not None for s in grid.prior[row])
        q = max(F(0), min(F(1), p+shifts[row.group])) if supported else p
        changed += int(q != p)
        # (y-p)^2 - (y-q)^2 = (q-p)*(2*y-p-q).
        numerators[row.group] += (q-p)*(2*row.outcome-p-q)
    gain = mean(numerators[d]/n for d,n in denominators.items())
    return sum(denominators.values()), len(denominators), marks, changed, gain

def main(path):
    tab, original = panel.raw(path)
    one = (original['label']=='CODA') & ((original['label_orig']=='clang') | (original['label_orig']=='trumpet'))
    two = (original['label']=='CODA') & (original['label_orig']=='coda?')
    assert (int(one.sum()),int(two.sum())) == (3,3)
    print('group1_rows=3 group2_rows=3; class policy keep flags')
    print('keep1 keep2 population roster marks scored blocks scored_marks changed_marks H_minus_G')
    for keep1,keep2 in ((False,True),(True,True),(False,False),(True,False)):
        sounds = {k:v.copy() for k,v in original.items()}
        # panel.roster has a fixed exclusion by old label. Neutralize old labels
        # only for the six toggles; implement inclusion via CODA label itself.
        sounds['label_orig'] = sounds['label_orig'].astype(object)
        sounds['label'] = sounds['label'].astype(object)
        sounds['label_orig'][one | two] = 'policy'
        sounds['label'][one] = 'CODA' if keep1 else 'excluded'
        sounds['label'][two] = 'CODA' if keep2 else 'excluded'
        rows = panel.roster(path,(tab,sounds),reference=False)
        grid = panel.Grid(rows)
        for omitted in (None,'sw16_130'):
            n,b,m,c,g = independent_gain(grid,omitted)
            print(int(keep1),int(keep2),'full' if omitted is None else 'drop_sw16_130',len(rows),sum(r.mark for r in rows),n,b,m,c,f'{float(g):.12f}')
    print('Limitation: raw parsing, direct roster and Grid profile/prior construction shared with panel; fitting and marked-minute gain accumulation independent. Same reused data; no independent inference.')

if __name__ == '__main__':
    main(Path(sys.argv[1]))
