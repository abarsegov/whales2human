"""DI-01 to 03. Run weights, diagnosis and checks separately."""
import os
from pathlib import Path
import sys

for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[key] = "1"
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import numpy as np
import depth_now as D

ORDER = ("DD", "DF", "FD", "FF")


def panels():
    a, b = D.panels()
    assert [len(p["own"]) for p in (a, b)] == [652, 633]
    return a, b


def response(z, mode):
    if mode == "earlier":
        return z["earlier"] - z["own"]
    y = z["future"] - z["own"]
    if mode == "plant":
        y = y + .2*(z["current"] - z["own"])
    return y


def decompose(values, label):
    dd, df, fd, ff = [values[k] for k in ORDER]
    training = ((fd-dd)+(ff-df))/2
    scoring = ((df-dd)+(ff-fd))/2
    assert abs((training+scoring)-(ff-dd)) < 1e-9
    print(label, "train_at_D_F", f"{fd-dd:+.6f} {ff-df:+.6f}",
          "score_at_D_F", f"{df-dd:+.6f} {ff-fd:+.6f}")
    print(label, "total training scoring interaction",
          f"{ff-dd:+.6f} {training:+.6f} {scoring:+.6f} {ff-df-fd+dd:+.6f}")


def raw(a, b, mode, show=False):
    out = {}
    for fit_weight in "DF":
        _, _, solve = D.problem(a, b, mode=mode, files=fit_weight == "F")
        original, losses = solve(check=True)
        for score_weight in "DF":
            code = fit_weight + score_weight
            scores = losses @ D.block(b, score_weight == "F")[2]
            if fit_weight == score_weight:
                np.testing.assert_allclose(original, scores, atol=1e-8, rtol=0)
            out[code] = D.gain(scores)
            if show:
                print(mode, code, *(f"{v:.7f}" for v in scores), f"{out[code]:+.6f}")
    return out


def weights():
    a, b = panels()
    print("outcome fit/score H_MSE N_MSE saving_pct")
    for mode in ("real", "earlier"):
        d = raw(a, b, mode, True)
        if mode == "real":
            np.testing.assert_allclose([d["DD"], d["FF"]], [1.642742, 11.90311], atol=1e-5, rtol=0)
        else:
            assert abs(d["DD"]-7.61155) < 1e-5
        decompose(d, mode)
    print("DN-02 matched choices and DN-03 earlier example reproduced")


if __name__ == "__main__" and sys.argv[1] == "weights":
    weights()
