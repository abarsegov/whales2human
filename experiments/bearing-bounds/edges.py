"""Rebuild #4668 eligibility and ordering, using published CSV line numbers as IDs."""
import csv
import hashlib
import io
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

DIGEST = "4aace657af55a490e94b0aa9767f7eb5203352ba5b83f72771f0da766f43cad3"


def graph():
    path = Path(__file__).resolve().parents[1] / "turn-to-hunter/minutes.csv"
    raw = path.read_bytes().replace(b"\r\n", b"\n")
    assert hashlib.sha256(raw).hexdigest() == DIGEST
    records = {}
    pools = defaultdict(list)
    n = 0
    for i, row in enumerate(csv.DictReader(io.StringIO(raw.decode())), start=2):
        n += 1
        typ = row["what"]
        if typ not in ("buzz", "silent") or not row["recorder"].startswith("BLE"):
            continue
        if typ == "buzz" and row["a_stops"] != "yes":
            continue
        for field in ("before", "a_minus_b_deg", "second"):
            assert Fraction(row[field]).denominator > 0
        assert row["a"] and row["b"] and row["recording"][:8].isdigit()
        assert int(row["kind"]) in range(4)
        if typ == "buzz":
            assert row["buzz"]
        pools[row["recorder"], row["recording"][:8], int(row["kind"])].append(i)
        records[i] = row
    assert n == 6457 and Counter(r["what"] for r in records.values()) == {"buzz": 331, "silent": 794}
    edges = defaultdict(list)
    owners = {}
    for (device, day, _), ids in pools.items():
        buzz = [i for i in ids if records[i]["what"] == "buzz"]
        silent = [i for i in ids if records[i]["what"] == "silent"]
        for i in buzz:
            a = records[i]
            for j in silent:
                b = records[j]
                same = a["recording"] == b["recording"]
                ds = abs(float(a["before"]) - float(b["before"]))
                da = abs(abs(float(a["a_minus_b_deg"])) - abs(float(b["a_minus_b_deg"])))
                if ds > .5 or da > 15:
                    continue
                if same and abs(float(a["second"]) - float(b["second"])) < 190:
                    continue
                assert not same
                u, v = a["buzz"], (device, b["recording"], Fraction(b["second"]))
                for k in (u, v):
                    assert owners.setdefault(k, day) == day
                edges[day].append(((ds, da, i, j), u, v))
    assert len(edges) == 15 and sum(map(len, edges.values())) == 263
    return records, {d: sorted(edges[d]) for d in sorted(edges)}


def greedy(edges):
    taken = set()
    picked = []
    for rank, u, v in edges:
        if u not in taken and v not in taken:
            picked.append((rank, u, v))
            taken.update((u, v))
    return picked


def components(edges):
    sets = {}
    for _, u, v in edges:
        group = sets.get(u, {u}) | sets.get(v, {v})
        for x in group:
            sets[x] = group
    groups = defaultdict(list)
    for edge in edges:
        groups[frozenset(sets[edge[1]])].append(edge)
    return list(groups.values())


if __name__ == "__main__":
    _, days = graph()
    print("UTC date, edges, greedy size, components (quick runs, silent stops, row edges)")
    for day, e in days.items():
        print(day, len(e), len(greedy(e)), [(len({u for _, u, _ in c}),
              len({v for _, _, v in c}), len(c)) for c in components(e)])
    assert sum(len(greedy(e)) for e in days.values()) == 57
