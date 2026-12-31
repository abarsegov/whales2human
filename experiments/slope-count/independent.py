"""Independent reconstruction of screened slope prediction records."""
import csv
import io
import math


def _slope(values):
    n = len(values)
    if n < 3:
        return None
    y = [math.log(v) for v in values]
    mean = sum(y) / n
    return sum((i / (n - 1) - 0.5) * (v - mean) for i, v in enumerate(y)) / sum((i / (n - 1) - 0.5) ** 2 for i in range(n))


def _fit(rows, extra):
    n = len(rows)
    if not n:
        raise ValueError("empty training set")
    xs = [r[0] for r in rows]
    ys = [r[2] for r in rows]
    mx, my = sum(xs) / n, sum(ys) / n
    xx = sum((x - mx) ** 2 for x in xs)
    xy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    if not extra:
        if xx == 0:
            raise ValueError("singular training design")
        b = xy / xx
        return (my - b * mx, b)
    zs = [r[1] for r in rows]
    mz = sum(zs) / n
    zz = sum((z - mz) ** 2 for z in zs)
    xz = sum((x - mx) * (z - mz) for x, z in zip(xs, zs))
    zy = sum((z - mz) * (y - my) for z, y in zip(zs, ys))
    det = xx * zz - xz * xz
    if det == 0:
        raise ValueError("singular training design")
    b = (xy * zz - zy * xz) / det
    c = (zy * xx - xy * xz) / det
    return (my - b * mx - c * mz, b, c)


def rebuild(csv_path, links_bytes, strict=False):
    linked = set()
    for row in csv.DictReader(io.StringIO(links_bytes.decode("utf-8-sig"), newline="")):
        if row.get("table") == "dialogues":
            for name in ("line", "other_line"):
                value = (row.get(name) or "").strip()
                if value:
                    linked.add(int(value))
    bad = linked | {52, 129, 3514}
    groups = {}
    with open(csv_path, encoding="utf-8-sig", newline="") as source:
        for line, row in enumerate(csv.DictReader(source), 2):
            start = float(row["TsTo"])
            gaps = []
            for i in range(1, 29):
                try:
                    gap = float(row["ICI%d" % i])
                except (ValueError, TypeError):
                    continue
                if math.isfinite(gap) and gap > 0:
                    gaps.append(gap)
            item = {"line": line, "rec": row["REC"], "whale": row["Whale"],
                    "start": start, "end": start + sum(gaps),
                    "slope": _slope(gaps), "count": 1 + len(gaps)}
            groups.setdefault(item["rec"], []).append(item)
    triples = []
    for rec, rows in groups.items():
        rows.sort(key=lambda r: (r["start"], r["line"]))
        previous = {}
        for t in rows:
            p = previous.get(t["whale"])
            previous[t["whale"]] = t
            if t["slope"] is None or p is None or p["slope"] is None or not 0 < t["start"] - p["end"] <= 30:
                continue
            options = [o for o in rows if o["whale"] != t["whale"] and o["start"] > p["start"] and o["end"] < t["start"] and t["start"] - o["end"] <= 10]
            if not options:
                continue
            o = max(options, key=lambda r: (r["end"], r["line"]))
            if o["slope"] is not None:
                triples.append((p, o, t))
    date_counts = {}
    for p, o, t in triples:
        date = t["rec"][:5]
        date_counts[date] = date_counts.get(date, 0) + 1
    screened = []
    for p, o, t in triples:
        if date_counts[t["rec"][:5]] < 5 or t["rec"][:6] in {"sw106a", "sw133a", "sw133b"} or any(r["line"] in bad for r in (p, o, t)):
            continue
        if strict and ((p["whale"] == "1") == (o["whale"] == "1") or t["start"] - o["end"] < 0.5):
            continue
        screened.append((p, o, t))
    ids = {(p["line"], o["line"], t["line"]) for p, o, t in screened}
    matched = []
    for p, o, t in screened:
        candidates = [h for h in groups[t["rec"]] if h["whale"] == o["whale"] and h["count"] == o["count"] and 0 < p["start"] - h["end"] <= 30]
        if not candidates:
            continue
        h = max(candidates, key=lambda r: (r["end"], r["line"]))
        if h["line"] not in bad and h["slope"] is not None:
            matched.append((h, p, o, t))
    predictions = {}
    dates = {t["rec"][:5] for _, _, _, t in matched}
    for date in dates:
        training = [(p["slope"], o["slope"], t["slope"] - p["slope"]) for p, o, t in screened if t["rec"][:5] != date]
        a, b = _fit(training, False)
        c, d, e = _fit(training, True)
        for h, p, o, t in matched:
            if t["rec"][:5] == date:
                predictions[(h["line"], p["line"], o["line"], t["line"])] = (a + b * p["slope"], c + d * p["slope"] + e * o["slope"], c + d * p["slope"] + e * h["slope"])
    return ids, predictions
