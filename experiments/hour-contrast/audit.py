"""Check the intact run and the two predetermined high-influence removals."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hashlib
import numpy as np
import cases
import literal
from omit import audit


def hashes():
    return [hashlib.sha256((cases.F.HERE / (name + ".csv.gz")).read_bytes()).hexdigest()
            for split in ("development", "test") for name in cases.F.FILES[split][0]]


if __name__ == "__main__":
    before = hashes()
    days, fitted, out, _ = audit()
    chosen = [""]
    for flag in (True, False):
        keys = [d for d in days if bool(fitted[d]) == flag]
        chosen.append(max(keys, key=lambda k: abs(out[k]["B"][0][3] - out[""]["B"][0][3])))
    for d in chosen:
        check = literal.check(d)
        for k in "AB":
            pred, _, n = out[d][k]
            assert n == check[k]["n"]
            obs = np.r_[check[k]["gains"], check[k]["beta"]]
            np.testing.assert_allclose(pred, obs, rtol=0, atol=1e-7)
            print(d or "intact", k, n, "all four gains and the day coefficient match within 1e-7")
    assert before == hashes()
    print("All three original inputs are unchanged.")
