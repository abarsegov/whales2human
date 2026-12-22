"""c136ddb4. python -I array_recheck.py vertical_line.py vertical_line_updated.py vertical_line_fixed.py data"""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import array_witness as aw
import array_rival as ar
import array_revision as revision


def main(orig, updated, fixed, data):
    old, rows = ar.inputs(orig, updated, data)
    v = revision.corrected(fixed, old)
    paths, _ = ar.replay(v, rows)
    assert paths == revision.latest(v, rows)
    print("all revised chains independently matched")
    n, links = aw.links(v, rows)
    scrambled = rows.copy()
    ix = np.random.default_rng(1).permutation(len(rows))
    scrambled[:, [v.D1, v.R1]] = rows[ix][:, [v.D1, v.R1]]
    counts, control = aw.links(v, scrambled)
    assert counts == n and np.array_equal(links, control)
    print("separated links, scramble verified", dict(n))
    primary = aw.score(v, rows, links, False, .7, True)
    alternate = aw.score(v, rows, links, True, .7)
    strict = aw.score(v, rows, links, False, .85)
    print("separated pass", primary and alternate and strict)
    with redirect_stdout(StringIO()) as buf:
        earlier = ar.select(old, rows)
        ar.evaluate(old, rows, earlier)
    assert buf.getvalue().splitlines() == (HERE / "array-rival-output.txt").read_text().splitlines()
    current = ar.select(v, rows)

    def complete(idx):
        return {tuple(r[:3]) for r in idx if np.all(abs(rows[r[:3], v.R1]) >= .7)}

    a, b = complete(earlier), complete(current)
    overlap = {x[0] for x in a} & {x[0] for x in b}
    print("scored old revised shared target and shared ordered triples", len(a), len(b), len(overlap), len(a & b))
    ar.evaluate(v, rows, current)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
