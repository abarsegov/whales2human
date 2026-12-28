"""OLM-01. Replace two neighbour fields in the same fixed prediction equation."""
from collections import defaultdict
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from bpf_audio import save
from bpf_forecast import models, predict
from bpf_score import columns
from pbr_links import read_seal
from olm_verify import check_memory


def make(cases):
    # Donors include every sealed decision. Label availability plays no role.
    days = defaultdict(list)
    files = defaultdict(lambda: defaultdict(list))
    for q, r in cases.items():
        f = q[0]
        d = f.split(".")[1][:8]
        old = r["prior"]
        pair = (Q(old["neighbours_depth_m"]), Q(old["neighbours_rate"]))
        days[d].append(pair)
        files[d][f].append(pair)
    by_date = {d: columns(x) for d, x in days.items()}
    by_file = {d: {f: columns(v) for f, v in items.items()} for d, items in files.items()}
    forecasts = []
    for q, r in sorted(cases.items()):
        f = q[0]
        d = f.split(".")[1][:8]
        now, old = r["current"], r["prior"]
        assert models(now, old) == r["predictions"]
        fresh, _, history, memory = map(Q, r["predictions"])

        def replace(z):
            donor = dict(old, neighbours_depth_m=z[0], neighbours_rate=z[1])
            return predict(now, donor, 120)["M"]

        own = replace((old["depth_m"], old["last_rate"]))
        assert (memory, own) == check_memory(now, old)
        dx = Q(old["neighbours_depth_m"])-Q(old["depth_m"])
        dv = Q(old["neighbours_rate"])-Q(old["last_rate"])
        assert memory-own == Q("0.000256")*dx + Q("0.010")*dv
        previous = [by_date[t] for t in by_date if t < d]
        other = [z for file, z in by_file[d].items() if file != f]
        p = dict(F=fresh, H=history, M=memory, S=own)
        if previous:
            p["C"] = replace(columns(previous))
        if other:
            p["D"] = replace(columns(other))
        forecasts.append([q, {k: str(v) for k, v in p.items()}])
    return forecasts


def main(seal, path):
    cases = read_seal(seal)
    forecasts = make(cases)
    assert len({q for q, p in forecasts}) == len(cases)
    print("Field, forecasts, files, dates")
    for k in "FHMSCD":
        sub = [q for q, p in forecasts if k in p]
        print(k, len(sub), len({q[0] for q in sub}), len({q[0].split(".")[1][:8] for q in sub}))
    save(path, forecasts)
    print("Prediction SHA256", sha256(path.read_bytes()).hexdigest())


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    main(*(Path(p) for p in sys.argv[1:]))
