"""MO-02. python -I mono_groups.py DOMINICA_CSV RESULTS_XLSX [BLOCKS_PY]"""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import runpy
import sys

import numpy as np
import pandas as pd

DC = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
BOOK = "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29"
BLOCKS = "2f7bd505e7176fad02107e2fb73c3f10a8ce99c8333a1d9edbcd85da44cfb73f"
KEY = "codaNUM2018"


def stats(label, data, field="CodaType", missing=False, noise=True):
    by = defaultdict(list)
    names = ["Date", "Unit", "REC", "nClicks", field, "Duration", KEY]
    for *group, value, key in data[names].itertuples(index=False, name=None):
        if not noise and "NOISE" in str(group[-1]).upper():
            continue
        if not missing and any(pd.isna(x) for x in group):
            continue
        by[tuple("?" if pd.isna(x) else x for x in group)].append((key, 1000*value))
    rows = []
    for v in by.values():
        if len(v) < 4:
            continue
        duration = np.array([item[1] for item in sorted(v)])
        n = len(duration)
        # Under all permutations every adjacent pair is uniform on ordered distinct indices.
        # The sum of absolute gaps over unordered pairs gives weight 2*i+1-n to sorted i.
        mean = np.dot(np.sort(duration), 2*np.arange(n)+1-n) / (n*(n-1)/2)
        rows.append((n-1, np.abs(np.diff(duration)).mean(), mean))
    w, a, b = np.array(rows).T
    print(f"{label:32s}", len(w), int(w.sum()),
          "%.3f %.3f %.3f %.3f" % (a.mean(), b.mean(), np.average(a, weights=w), np.average(b, weights=w)))
    return len(w), a.mean()


def run(csv_file, book, blocks=None):
    assert sha256(csv_file.read_bytes()).hexdigest() == DC
    assert sha256(book.read_bytes()).hexdigest() == BOOK
    if blocks:
        assert sha256(blocks.read_bytes()).hexdigest() == BLOCKS
        print("unchanged author program")
        sys.argv = list(map(str, (blocks, csv_file, book)))
        runpy.run_path(str(blocks), run_name="__main__")
    a = pd.read_csv(csv_file)
    a = a[a.Date.str[-4:].astype(int).between(2005, 2010)].copy()
    fields = [KEY, "REC", "Date", "Unit", "nClicks", "ELKI2", "ELKI2name", "Duration"]
    b = pd.read_excel(book, sheet_name="allcodas", usecols=fields)
    b = b[b[KEY].isin(a[KEY])].copy()
    dup = b.duplicated(KEY, keep=False)
    first = b.drop_duplicates(KEY)
    d = a.merge(first, on=KEY, how="inner", suffixes=("", "_book"))
    d["parsed"] = pd.to_datetime(d.Date, dayfirst=True, format="mixed")
    d["Date_book"] = pd.to_datetime(d.Date_book, errors="coerce")
    print("early catalogue/linked workbook rows", len(a), len(b),
          "repeated keys", a[KEY].duplicated().sum(), b[KEY].duplicated().sum(), "joined", len(d))
    print("different date/unit/count/duration (>1 us)", (d.parsed != d.Date_book).sum(),
          (d.Unit != d.Unit_book).sum(), (d.nClicks != d.nClicks_book).sum(),
          (abs(d.Duration-d.Duration_book) > .000001).sum())
    d["token"] = d.ELKI2name.str.split().str[-1]
    print("type vs workbook final token disagreements", (d.CodaType != d.token).sum())
    print("missing rows by group field", d[["Date","Unit","REC","nClicks","CodaType"]].isna().sum().to_dict())
    print("design / groups / edges / equal-group observed and exact null / edge-weighted observed and null (ms)")
    n, obs = stats("author fields, first key", d)
    assert n == 297 and round(obs, 1) == 48.1
    stats("unambiguous key", d[~d[KEY].isin(b.loc[dup, KEY])])
    stats("nonblank recording", d[d.REC.fillna("").str.strip() != ""])
    stats("parse calendar date", d.assign(Date=d.parsed))
    stats("minus Jan 23 and Feb 3 2005", d[~d.parsed.isin(pd.to_datetime(["2005-01-23","2005-02-03"]))])
    for src, table, names in [("S01", d, ["CodaType", "ELKI2name", "ELKI2", "token"]),
                              ("S82R", first, ["ELKI2name", "ELKI2"])]:
        for field in names:
            for missing in (False, True):
                for noise in (True, False):
                    # Numeric ELKI2 has no literal NOISE. Exclude by its paired label instead.
                    label = f"{src} {field} " + ("keepNA " if missing else "dropNA ") + ("all" if noise else "clean")
                    q = table
                    if not noise and field == "ELKI2":
                        q = q[~q.ELKI2name.str.contains("NOISE", case=False, na=False)]
                    stats(label, q, field, missing, noise)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
