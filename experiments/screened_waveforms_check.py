"""PU-04. After the zero passes, diagnose the frozen controls, no retuning."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import runpy
import numpy as np

here = Path(__file__).resolve().parent
code = runpy.run_path(str(here/"screened_waveforms.py"))
env = code["run"].__globals__
original = env["screen"]
original_controls = env["controls"]
results = []


def collect(m):
    r, ties, _, margin, _ = code["rank"](m)
    diag = m.diagonal()
    checks = (r == ties == 1, margin >= .02, np.median(abs(diag)) >= .70,
              (abs(diag) >= .60).sum() >= 4, (np.sign(diag) == np.sign(diag[0])).all())
    assert all(checks) == original(m)
    results.append((checks, margin))
    return original(m)


def check_copy(a):
    m = code["compare"](a, a)
    best = np.max(np.abs(m[np.triu_indices(5, k=1)]))
    # Swapping the two closest shapes leaves the other three exactly matched.
    bound = 2*(1-best)/5
    margin = code["rank"](m)[3]
    assert abs(margin-bound) < 1e-10
    print("exact copy closest off-diagonal, margin, passes",
          f"{best:.6f}", f"{margin:.6f}", original(m))
    return original_controls(a)


env["screen"] = collect
env["controls"] = check_copy
out = StringIO()
with redirect_stdout(out):
    code["run"]()
lines = out.getvalue().splitlines()
extra, = [s for s in lines if s.startswith("exact copy closest")]
replay = "\n".join(s for s in lines if s != extra)
assert replay == (here/"screened-waveforms.txt").read_text().strip()
assert len(results) >= 102
trials = results[:100]  # the 100 calls inside the unchanged controls function
print("PU-04 replay verified on", len(replay.splitlines()), "lines")
print(extra)
print("noisy failures: rank margin median four-of-five polarity",
      *(100-n for n in np.sum([row[0] for row in trials], axis=0)))
print("noisy margin range", *(f"{f([x[1] for x in trials]):.6f}" for f in (min, max)))
