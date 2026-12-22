"""Exercise the planned comparators on synthetic paths, without recordings."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
import tempfile

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import array_witness as aw
import check_witness as cw

code = Path(sys.argv[1])
v = aw.source(code)
pin = [Path(l.split()[1]).stem for l in code.with_name("vertical.sha256").read_text().splitlines() if l]
with tempfile.TemporaryDirectory() as td:
    dst = Path(td)
    rows = []
    for m, name in enumerate(pin):
        # Two calls per second on different paths, 0.5 s apart. Delay to 1
        # alternates by exactly 48 samples. The caller paths differ by 1 ms
        # on channel 4 and 5 ms on channel 1.
        a = np.array([[j+1+i/2, 20, i*5+(j%2), .9, float(i), -.8, .125, .71]
                      for j in range(30) for i in range(2)], dtype=float)
        np.save(dst/(name+".npy"), a)
        a[:, 0] += 60*m
        rows.append(np.column_stack([np.full(len(a), m+1), a]))
    data = np.concatenate(rows)
    n, ix = aw.links(v, data)
    assert len(ix) == 20*58
    assert np.all(data[ix[:, 0], v.FILE] <= 20)
    assert np.allclose(data[ix[:, 0], v.T]-data[ix[:, 2], v.T], .5)
    err = abs(data[ix[:, 0], v.D1] - data[ix[:, 1], v.D1])
    assert np.all(err == 1)
    with redirect_stdout(StringIO()) as log:
        assert aw.score(v, data, ix, False, .7, True)
        assert aw.score(v, data, ix, True, .7)
        assert aw.score(v, data, ix, False, .85)
        cw.verify(code, dst)
    assert log.getvalue().count("scored 1160 hits [1160, 0]") == 3
    data[:, v.R1] = .69
    assert np.array_equal(ix, aw.links(v, data)[1])
    with redirect_stdout(StringIO()):
        assert not aw.score(v, data, ix, False, .7)
    print("synthetic checks passed: boundaries, previous and rival, 1160/0 hits, empty support")
