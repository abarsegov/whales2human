"""9752a6cb sensitivity. Run array_witness.py --build first."""
from contextlib import redirect_stdout
from hashlib import sha256
import importlib.util
from io import StringIO
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import array_witness as aw

UPDATE = "36e6864f9f31df417307fd34c9bee12d65f0cf4ffb971485c1f904f520ae1414"


def main(original, update, data):
    assert sha256(update.read_bytes()).hexdigest() == UPDATE
    spec = importlib.util.spec_from_file_location("revised_vertical", update)
    new = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(new)
    old, rows = aw.extract(original, data, False)
    assert len(rows) == 28790 and new.LATE == 1080
    part = rows[rows[:, new.T] < new.LATE]
    print("detections early, omitted", len(part), len(rows)-len(part))
    buf = StringIO()
    with redirect_stdout(buf):
        new.crowd(part)
    print(buf.getvalue().strip())
    assert "median 5, mostly 3 to 6, at most 7" in buf.getvalue()
    n, L = aw.links(new, part)
    n2, L2 = aw.links(old, part)
    assert n == n2 and np.array_equal(L, L2)
    other = part.copy()
    other[:, [new.D1, new.R1]] = part[np.random.default_rng(1).permutation(len(part))][:, [new.D1, new.R1]]
    nx, LX = aw.links(new, other)
    assert n == nx and np.array_equal(L, LX)
    print("same on old and updated source, scramble invariant", dict(n))
    primary = aw.score(new, part, L, False, .7, True)
    alternate = aw.score(new, part, L, True, .7)
    strict = aw.score(new, part, L, False, .85)
    print("sensitivity pass", primary and alternate and strict)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
