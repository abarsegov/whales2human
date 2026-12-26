"""Input validation and independent reproduction of the original cross-path agreement."""
import csv
from decimal import Decimal
from collections import Counter
from hashlib import sha256
from pathlib import Path
from sys import argv
from urllib.request import urlopen

URL = "https://raw.githubusercontent.com/rskvazh/whales2human/0a47be2bfefbf25bd303df5130188fa084e73670/experiments/dual-viewpoint-ipi/full-tracks.tsv"
DIGEST = "c9de617e962a17c4b174c9cfe163bdad75b2c933015898aa141038c65cc31c46"
OCEANS = ("Atlantic", "Pacific")


def read(path, fetch=False):
    if fetch and not path.exists():
        with urlopen(URL, timeout=45) as req:
            data = req.read()
        if sha256(data).hexdigest() != DIGEST:
            raise ValueError("Unexpected response")
        with path.open("xb") as out:
            out.write(data)
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Wrong input digest")
    with path.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream, delimiter="\t"))
    assert len(rows) == 561
    assert len({(r["file_sha256"], r["block_idx"], r["track_idx"]) for r in rows}) == len(rows)
    files = {r["file_sha256"] for r in rows}
    links = {(r["file_sha256"], r["file_name"], r["deployment"], r["ocean"]) for r in rows}
    assert len(links) == len(files) == len({(r["deployment"], r["file_name"]) for r in rows})
    assert {r["ocean"] for r in rows} == set(OCEANS)
    return rows


def half(row, channel):
    value = Decimal(row[channel+"_ipi_ms"] or "NaN")
    q = Decimal(row[channel+"_q"] or "NaN")
    if value.is_finite() and q.is_finite() and q >= 2:
        return value * 1000, q
    return None


def reproduce(rows):
    for ocean, expected in zip(OCEANS, ((154, 129), (50, 43))):
        selected = [r for r in rows if r["ocean"] == ocean]
        c = Counter()
        for row in selected:
            options = []
            for a, b in (("d1", "e2"), ("e1", "d2")):
                x, y = half(row, a), half(row, b)
                if x and y:
                    options.append((min(x[1], y[1]), a, abs(x[0]-y[0]),
                                    abs(float(x[0]/1000)-float(y[0]/1000))))
            if options:
                _, label, delta, binary = max(options, key=lambda v: v[0])
                c["clear"] += 1
                c[label] += 1
                c["decimal"] += delta <= 150
                c["boundary"] += delta == 150
                c["float"] += binary <= .15
        print(ocean, "rows files", len(selected), len({r["file_sha256"] for r in selected}), dict(c))
        assert (c["clear"], c["float"]) == expected
        assert c["decimal"] == c["float"]


if __name__ == "__main__":
    reproduce(read(Path(argv[1]), "--fetch" in argv))
