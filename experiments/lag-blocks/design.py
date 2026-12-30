"""First design check only. Read no match flags for schedule inference."""
import csv
import gzip
import io
import numpy as np

from inputs import IDS, blob, protocol

TOTAL, G, SEED = 198, 12, 20261229
KMAX = TOTAL - (G-1)


def jobs():
    protocol()
    IDS["plants-near.txt"] = "8c2ca7bb6772f27b176d7028484b3f6218e545a6"
    assert blob("plants-near.txt").decode().splitlines()[0] == (
        "298 clean listed codas, 198 pairs of two whales in 12 encounters")
    z = gzip.decompress(blob("plants-near.csv.gz")).decode("utf-8-sig")
    data = [(int(r["encounter"]), r["lag"], r["spacing_apart"])
            for r in csv.DictReader(io.StringIO(z))]
    assert len(data) == 5000 and len({e for e,*_ in data}) == G
    out = []
    for i in range(0,len(data),5):
        part = data[i:i+5]
        assert len({(e,spacing) for e,_,spacing in part}) == 1
        out.append((part[0][0], tuple(t for _,t,_ in part), part[0][2]))
    return out


def delays(rng):
    return tuple(f"{v:.4f}" for v in rng.uniform(0,3,5))


def first_pass():
    rows = jobs()
    groups = sorted({e for e,*_ in rows})
    rng = np.random.default_rng(SEED)
    for i,(e,marks,_) in enumerate(rows):
        assert groups[rng.integers(G)] == e
        state = rng.bit_generator.state
        rng.integers(2)
        target = rng.bit_generator.state
        for k in range(3,KMAX+1):
            rng.bit_generator.state = state
            rng.integers(k)
            assert rng.bit_generator.state == target
        assert delays(rng) == marks
        normal = rng.bit_generator.state
        rng.bit_generator.state = state
        rng.integers(1)
        if delays(rng) == marks:
            print("STOP singleton also fits at job",i+1,
                  "same final state",rng.bit_generator.state == normal)
            return
        rng.bit_generator.state = normal
    print("singletons ruled out by immediate lags")


if __name__ == "__main__":
    first_pass()
