from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import assignment_coverage as a
from latency_by_tag import optimize, HALF
checks = 0
for panel, rows in a.collect(Path(sys.argv[1])).items():
    for tag in [None] + sorted({p.tag for p in rows}):
        group = [p for p in rows if tag is None or tag == p.tag]
        for reach in ('stereo', 'deployment'):
            for protected in (False, True):
                subset = [p for p in group if getattr(p, reach) == protected]
                if not subset:
                    continue
                prior = optimize([(p.d, p.lag) for p in subset], 1, 50, HALF)[0]
                assert a.moves(subset, lambda p: True) == prior
                checks += 1
print('Independent prior optimizer comparisons passed', checks)
