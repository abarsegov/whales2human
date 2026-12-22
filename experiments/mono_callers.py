"""MO-03. python -I mono_callers.py DATA_ROOT RESULTS_XLSX OVERLAPS_CSV"""
import csv
from collections import defaultdict
from pathlib import Path
import re
import sys

from openpyxl import load_workbook

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mono_order as mo


def plain(x):
    if isinstance(x, float) and x.is_integer():
        x = int(x)
    s = str(x).strip()
    return s if re.fullmatch("[0-9]{4}", s) and int(s) else None


def main(root, book, table):
    wav, clips, good, perfect, unique, _, _ = mo.details(root, book)
    edges, comp = mo.shared(wav, clips, table)
    with (root/"S01"/"DominicaCodas.csv").open(encoding="utf-8-sig", newline="") as f:
        source = {i: s for i, s in enumerate(csv.DictReader(f), start=2)}
    w = load_workbook(book, read_only=True, data_only=True)
    rows = w["allcodas"].values
    labels = next(rows)
    key, who = labels.index("codaNUM2018"), labels.index("IDN")
    other = defaultdict(set)
    for row in rows:
        if row[key] is not None:
            other[int(row[key])].add(plain(row[who]))
    w.close()
    days = defaultdict(set)
    for s in source.values():
        day, month, year = s["Date"].replace("-", "/").split("/")
        if 2005 <= int(year) <= 2010 and plain(s["IDN"]):
            days[s["Unit"], plain(s["IDN"])].add(f"{year}-{int(month):02d}-{int(day):02d}")
    ids = {c: plain(source[r["line"]]["IDN"]) for c, r in clips.items()}
    agreed = {c for c, v in ids.items() if v and other[clips[c]["key"]] == {v}}

    def count(label, pairs):
        components = {comp[a] for a, b, lag in pairs}
        dates = {clips[a]["date"] for a, b, lag in pairs}
        arrows = {(ids[a], ids[b]) for a, b, lag in pairs if ids[a] and ids[b]}
        later = {b for _, b in arrows}
        print(label, len(pairs), len(components), len(dates), len(arrows), len(later))
        return len(components) >= 20 and len(dates) >= 6 and len(later) >= 2

    def distinct(group):
        return [(a, b, s) for a, b, s in group if ids[a] and ids[b] and ids[a] != ids[b]]

    def agree(group):
        return [(a, b, s) for a, b, s in group if a in agreed and b in agreed]

    def has_history(group):
        return [(a, b, s) for a, b, s in group
                if days[clips[b]["unit"], ids[b]] - {clips[b]["date"]}]

    print("selection / pairs / components / dates / plain-code arrows / plain later codes in arrows")
    mapped = [(a, b, dt/mo.FS) if dt > 0 else (b, a, -dt/mo.FS)
              for a, b, dt in edges if abs(dt) > .015*mo.FS]
    count("mapped", mapped)
    count("mapped plain changes", distinct(mapped))
    count("mapped including unresolved as changes",
          [(a, b, dt) for a, b, dt in mapped if not ids[a] or not ids[b] or ids[a] != ids[b]])
    audible = [(a, b, dt) for a, b, dt in mapped if a in good and b in good
               and clips[a]["rec"] is not None and clips[a]["group"][:3] == clips[b]["group"][:3]]
    count("both supported and same source", audible)
    count("plain changes irrespective of completion", distinct(audible))
    during = [(a, b, dt) for a, b, dt in audible if dt < clips[a]["dur"]-.015]
    count("during", during)
    count("during changes", distinct(during))
    done = [(a, b, dt) for a, b, dt in audible if dt > clips[a]["dur"]+.015]
    count("completed", done)
    count("all completed changes", distinct(done))
    print("boundary within 15 ms of end", len(audible)-len(during)-len(done))
    chosen = {}
    for a, b, dt in done:
        if b not in chosen or (dt, a) < (chosen[b][2], chosen[b][0]):
            chosen[b] = a, b, dt
    pairs = list(chosen.values())
    count("last completed", pairs)
    count("last both plain", [(a, b, dt) for a, b, dt in pairs if ids[a] and ids[b]])
    count("last both plain agree with workbook", agree(pairs))
    count("last changes", distinct(pairs))
    count("last changes workbook agreement", agree(distinct(pairs)))
    count("last changes with other-date history", has_history(distinct(pairs)))
    final = has_history(agree(distinct(pairs)))
    passed = count("strict changes with history", final)
    for label, keep in [("perfect", perfect), ("unique", unique), ("perfect unique", perfect & unique),
                        ("no NOISE", {c for c in clips if "NOISE" not in clips[c]["kind"].upper()}),
                        ("five each", {c for c in clips if clips[c]["n"] == 5})]:
        part = [(a, b, s) for a, b, s in pairs if a in keep and b in keep]
        count(label, part)
        count(label+" strict changes with history", has_history(agree(distinct(part))))
    print("forecast support gate", passed)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
