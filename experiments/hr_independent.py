import csv
import sys
from decimal import Decimal, getcontext
from pathlib import Path

getcontext().prec = 28
D = Decimal


def read_csv(path):
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    if len(sys.argv) != 3:
        raise SystemExit("usage: hr_independent.py experiments known-voices.csv")
    experiments = Path(sys.argv[1])
    voices_path = Path(sys.argv[2])
    codas = read_csv(experiments / "hawaii-codas.csv")
    minutes = read_csv(experiments / "hawaii-codas-minutes.csv")
    voices = read_csv(voices_path)
    voice_keys = {(r["encounter"], D(r["start"])) for r in voices
                  if r.get("odd") and r.get("even")}

    def dec(row, field):
        return D(row[field])

    # These are the frozen-plan cuts, kept as exact decimals.
    sharp_cut = D("10.280000000000001")
    sd_cut = D(".039")

    def clear(r):
        flags = r.get("flags", "").lower().split()
        return (dec(r, "sharp_db") >= sharp_cut and
                dec(r, "delay_sd_ms") <= sd_cut and
                "double" not in flags)

    def usable(r):
        flags = r.get("flags", "").lower().split()
        return clear(r) and "endfire" not in flags and "turning" not in flags

    # Minute files are interval coverage records.  Merge them per encounter.
    coverage = {}
    for r in minutes:
        a = dec(r, "start")
        b = a + dec(r, "seconds")
        coverage.setdefault(r["encounter"], []).append((a, b))
    for encounter, spans in coverage.items():
        spans.sort()
        merged = []
        for a, b in spans:
            if merged and a <= merged[-1][1]:
                if b > merged[-1][1]:
                    merged[-1] = (merged[-1][0], b)
            else:
                merged.append((a, b))
        coverage[encounter] = merged

    def covered(encounter, a, b):
        spans = coverage.get(encounter, [])
        return any(x <= a and y >= b for x, y in spans)

    by_encounter = {}
    for r in codas:
        if clear(r):
            by_encounter.setdefault(r["encounter"], []).append(r)
    for rows in by_encounter.values():
        rows.sort(key=lambda r: dec(r, "start"))

    eligible = []
    for encounter, rows in by_encounter.items():
        for i in range(len(rows) - 1):
            a, b = rows[i], rows[i + 1]
            if not (usable(a) and usable(b)):
                continue
            if (encounter, dec(a, "start")) not in voice_keys:
                continue
            if (encounter, dec(b, "start")) not in voice_keys:
                continue
            silence = dec(b, "start") - dec(a, "end")
            delay_gap = abs(dec(a, "delay_ms") - dec(b, "delay_ms"))
            if not (D("0.6") <= silence < D("2.5")):
                continue
            if not (D(".05") < delay_gap <= D(".30")):
                continue
            eligible.append((encounter, rows, i, a, b))

    counts = {"eligible": len(eligible), "A": 0, "B": 0, "tie": 0,
              "overlapping": 0, "unusable": 0, "no_timely": 0,
              "coverage_gap": 0}
    dates = {}
    for encounter, rows, i, a, b in eligible:
        end_window = dec(b, "end") + D("10")
        cov = covered(encounter, dec(a, "start"), end_window)
        if not cov:
            counts["coverage_gap"] += 1
        rec = dates.setdefault(encounter, {k: 0 for k in counts})
        rec["eligible"] += 1
        if i + 2 >= len(rows):
            counts["no_timely"] += 1; rec["no_timely"] += 1
            continue
        c = rows[i + 2]
        delta = dec(c, "start") - dec(b, "end")
        if delta < 0:
            counts["overlapping"] += 1; rec["overlapping"] += 1
            continue
        if delta >= D("10"):
            counts["no_timely"] += 1; rec["no_timely"] += 1
            continue
        if not usable(c):
            counts["unusable"] += 1; rec["unusable"] += 1
            continue
        da = abs(dec(c, "delay_ms") - dec(a, "delay_ms"))
        db = abs(dec(c, "delay_ms") - dec(b, "delay_ms"))
        if da < db:
            label = "A"
        elif db < da:
            label = "B"
        else:
            label = "tie"
        counts[label] += 1; rec[label] += 1

    out = []
    out.append("HR-02 independent direction/coverage tally")
    out.append("cuts: sharp_db >= 10.280000000000001; delay_sd_ms <= .039; no double/endfire/turning; voices on A and B")
    out.append("eligible short pairs: " + str(counts["eligible"]))
    out.append("outcomes: closer A={A}, closer B={B}, ties={tie}".format(**counts))
    out.append("losses: overlapping={overlapping}, unusable={unusable}, no timely next={no_timely}, coverage gaps={coverage_gap}".format(**counts))
    out.append("series with eligible prefixes: " + ", ".join(sorted(dates)) if dates else "series with eligible prefixes: none")
    out.append("series tallies:")
    for date in sorted(dates):
        d = dates[date]
        out.append(f"  {date}: eligible={d['eligible']} A={d['A']} B={d['B']} tie={d['tie']} overlap={d['overlapping']} unusable={d['unusable']} no_timely={d['no_timely']}")

    print("\n".join(out))


if __name__ == "__main__":
    main()
