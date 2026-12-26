"""OO-10. Tighten the joint envelope on units with two role labels."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
import numpy as np

base = Path(__file__).resolve().parent
# Import only definitions. Validate the original joint totals in a separate replay.
sys.path.insert(0, str(base))
from overlap_joint import run, fixed, oo

print('OO-10 exact binary and relaxed multirole cells')
for label in ['dev','later','may']:
    data = oo['panel'][label]
    binary = {k:v for k,v in data.items() if len({x['voice'] for x in v}) == 2}
    multi = {k:v for k,v in data.items() if k not in binary}
    b, blo, bhi = run(binary)
    m, mlo, mhi = run(multi)
    strict = [fixed.audit_unit(k,binary,True) for k in binary]
    kept = [q for q in strict if q is not None]
    assert len(kept) == b['active']
    lo = sum(q[1] for q in kept)
    hi = sum(q[2] for q in kept)
    assert (blo <= lo).all() and (hi <= bhi).all()
    assert (lo <= hi).all()
    if label == 'may':
        assert not m['active'] and not mlo.any() and not mhi.any()
        assert b['n'] == 147
        captured = StringIO()
        with redirect_stdout(captured):
            fixed.envelope(kept)
        assert captured.getvalue().split()[-2:] == ['+0.395275','+1.008604']
    print(label,'binary n, multirole n, upper bound on mutable rows',
          b['n'],m['n'],sum(q[0][5] for q in kept)+m['either'])
    fixed.envelope([(None,lo+mlo,hi+mhi)])
