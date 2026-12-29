"""Pinned #4563 streams and a matched #4926 replay. Requires NumPy."""
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from pathlib import Path
import runpy
import subprocess
from tempfile import TemporaryDirectory

import numpy as np

PIN = "7975f76d18dd620d8624bb677755d446af6904b6"
CODE = {
    "paired-online.py": "ba7378ca4764db1dea9c3e9c6a32e3c21244e95bafad02dc216a055e5239a676",
    "paired-effort.py": "18acb633a670b18a8745b88fb90b8d2daaa80a2697abd79480486137f9edb106",
}
EXPECTED = np.array([[.10502183,.10748021,.11035869],
                     [.10414716,.10674087,.11053437],
                     [.10429391,.10708872,.11061363]])


def streams():
    # Exact bytes, immune to checkout line endings. The reader verifies S2648R.
    with TemporaryDirectory(dir=Path.cwd()) as temp:
        for leaf, digest in CODE.items():
            data = subprocess.check_output(["git","show",f"{PIN}:experiments/{leaf}"])
            if sha256(data).hexdigest() != digest:
                raise ValueError(leaf)
            (Path(temp)/leaf).write_bytes(data)
        with redirect_stdout(StringIO()):
            src = runpy.run_path(str(Path(temp)/"paired-online.py"))
    result = {}
    ids = set()
    for key, stream in src["streams"].items():
        t, row, y, m, earlier, history, _, _, q, p = np.asarray(sorted(stream)).T
        assert np.all(np.diff(t) >= 60000)
        assert not ids.intersection(row) and len(set(row)) == len(row)
        ids.update(row)
        result[key] = (np.column_stack([np.ones(len(y)),q,p]), y-history, m, earlier)
    assert len(ids) == 1847 and len(result) == 13
    assert sum(sum(v[2]) for v in result.values()) == 740
    return result, src["losses"]


def replay(show=False):
    raw, scores = streams()
    loss = {date:np.zeros((3,3)) for date in scores}
    for (date, tag), (x,y,m,early) in raw.items():
        for k, z in enumerate((x,np.c_[x,m],np.c_[x,early])):
            # Full rank checked, QR for U and stacked prior for R.
            assert np.linalg.matrix_rank(z) == z.shape[1]
            w = np.vstack([z,np.sqrt(10)*np.eye(z.shape[1])])
            target = np.r_[y,np.zeros(z.shape[1])]
            for j, (design, b) in enumerate(((z,y),(w,target))):
                q = np.linalg.qr(design,mode="reduced")[0]
                residual = b-q@(q.T@b)
                loss[date][k,j] += residual@residual
            gram = 10*np.eye(z.shape[1])
            rhs = np.zeros(z.shape[1])
            for r, response in zip(z,y):
                err = response-r@np.linalg.solve(gram,rhs)
                loss[date][k,2] += err**2
                gram += np.outer(r,r)
                rhs += r*response
    if show:
        print("Parent code",*CODE.values())
        print("date n recent adapted_S recent_S older_S")
    for date, arr in loss.items():
        ns = len(scores[date])
        arr /= ns
        np.testing.assert_allclose(arr[:,2],np.mean(scores[date],axis=0)[1:4],atol=1e-11,rtol=0)
        if show:
            print(date,ns,int(sum(v[2].sum() for k,v in raw.items() if k[0]==date)),
                  *(f"{a:.9f}" for a in arr[:,2]))
    mean = np.mean(list(loss.values()),axis=0)
    np.testing.assert_allclose(mean,EXPECTED,rtol=0,atol=5.1e-9)
    if show:
        print("All 13 streams, 1847 unique responses, 740 recent")
        print("design U R S")
        for label, r in zip(("adapted","recent","older"),mean):
            print(label,*(f"{a:.9f}" for a in r))
    return raw, loss


if __name__ == "__main__":
    replay(True)
