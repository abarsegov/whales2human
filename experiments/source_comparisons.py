"""Compare the original source-count indicator within comparable lists."""
from collections import Counter, defaultdict
import csv
from datetime import datetime, timezone
from fractions import Fraction
from pathlib import Path
import re
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
REF = "adf26f2ba9cb5a8a55078c225e8041cf80e12fa4"
TOOLS = HERE.parent / "tools"
verify = runpy.run_path(str(HERE / "scw_verify.py"))["verify"]


def git(*args):
    return subprocess.check_output(
        ["git", *args], encoding="utf-8", errors="strict")


def population():
    with (TOOLS / "source-wear.csv").open(encoding="utf-8", newline="") as f:
        table = list(csv.DictReader(f))
    assert git("rev-parse", REF).strip() == REF
    parser = runpy.run_path(str(TOOLS / "source_wear.py"))["use_log"]
    by_pr = parser(git("show", REF + ":SOURCES.md"))
    log = git("log", "--first-parent", "--reverse", "--format=%ct%x09%s", REF)
    out, counts = [], Counter()
    for line in log.splitlines():
        t, subject = line.split("\t", 1)
        m = re.match(r"Merge pull request #([0-9]+) from ([^/]+)/", subject)
        if not m:
            continue
        pr, owner = int(m[1]), m[2]
        ids = by_pr.pop(pr, set())
        if not ids:
            continue
        time = datetime.fromtimestamp(int(t), timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        observed = (pr, time, min(counts[s] for s in ids),
                    int(bool(ids & {"S01", "S19A", "S06", "S04"})),
                    int("SADEON" in ids), int(owner == "abarsegov"))
        row = table[len(out)]
        target = (int(row["pr"]), row["merged"], int(row["earlier_uses_of_least_used"]),
                  int(row["dominica_table"]), int(row["adeon"]), int(row["abarsegov"]))
        if target != observed:
            raise ValueError((observed, target))
        low = sum(counts[s] < 25 for s in ids)
        y = int(row["new_row"])
        assert y in (0, 1)
        out.append((owner, time[:10], len(ids), low, y))
        counts.update(ids)
    assert len(out) == len(table) == 3353
    for fresh, n, hits in [(True, 1440, 31), (False, 1913, 8)]:
        use = [row[-1] for row in out if bool(row[3]) == fresh]
        assert (len(use), sum(use)) == (n, hits)
        print("any_low" if fresh else "all_high", sum(use), "of", len(use))
    print("Order, membership, UTC, earlier minima and three source/owner flags agree.")
    print("Parent new_row retained. Distinct fork owners", len({r[0] for r in out}))
    return out


def comparisons(rows, key):
    return [(tuple(row[i] for i in key), bool(row[3]), row[4]) for row in rows]


def totals(items):
    groups = defaultdict(Counter)
    for group, fresh, y in items:
        groups[group][fresh, y] += 1
    sums = Counter()
    owners = defaultdict(Counter)
    for group, c in groups.items():
        a, b = c[True, 1], c[False, 1]
        f, w = a + c[True, 0], b + c[False, 0]
        if not f or not w:
            continue
        delta = Counter(n=f+w, added=a+b, groups=1, pairs=f*w,
                        left=a*(w-b), right=b*(f-a), f=f, w=w, a=a, b=b,
                        num=Fraction(a*w-b*f, f+w), den=Fraction(f*w, f+w))
        owners[group[0]].update(delta)
        sums.update(delta)
    return sums, owners


def diff(t):
    return t["num"] / t["den"] if t["den"] else None


def checked(label, rows, key=(0, 1, 2)):
    items = comparisons(rows, key)
    t, owners = totals(items)
    pair = verify(items)
    assert tuple(t[k] for k in ("n", "added", "groups", "pairs", "left", "right")) == pair[:6]
    d = diff(t)
    if d is None:
        assert pair[-1] is None
    else:
        assert abs(pair[-1] - float(d)) < 1e-11
    print(label, "eligible", t["n"], "of", len(rows), "additions", t["added"], "of",
          sum(r[4] for r in rows), "groups", t["groups"], "owners", len(owners),
          "owners_with_additions", sum(bool(o["added"]) for o in owners.values()))
    print(" low", t["a"], "/", t["f"], "high", t["b"], "/", t["w"],
          "pairs", t["pairs"], "low_only", t["left"], "high_only", t["right"],
          "adjusted_low_minus_high_pp", "NA" if d is None else f"{100*float(d):+.6f}")
    return t, owners


def stress(rows):
    t, owners = checked("reference", rows)
    checked("without_shared_account", [r for r in rows if r[0] != "abarsegov"])
    checked("only_low_vs_high", [r for r in rows if r[3] in (0, r[2])])
    checked("mixed_vs_high", [r for r in rows if r[3] < r[2]])
    leave = {}
    for name, subtotal in owners.items():
        # Counter subtraction would silently discard negative numerators.
        leave[name] = diff({k: v - subtotal[k] for k, v in t.items()})
    usable = {k: v for k, v in leave.items() if v is not None}
    print("owner omissions", len(leave), "undefined", len(leave)-len(usable),
          "positive", sum(d > 0 for d in usable.values()),
          "zero", sum(d == 0 for d in usable.values()),
          "negative", sum(d < 0 for d in usable.values()))
    if usable:
        for label, op in (("smallest", min), ("largest", max)):
            owner = op(usable, key=usable.get)
            subset = [r for r in rows if r[0] != owner]
            recalculated = checked(label + "_omission", subset)[0]
            assert diff(recalculated) == leave[owner]


if __name__ == "__main__":
    mode, = sys.argv[1:]
    assert mode in ("support", "primary", "stress")
    rows = population()
    if mode == "primary":
        t, _ = checked("exact", rows)
        print("at_least_20", t["added"] >= 20, "positive", diff(t) is not None and diff(t) > 0)
        checked("owner", rows, (0,))
        checked("owner_day", rows, (0, 1))
        checked("owner_count", rows, (0, 2))
    if mode == "stress":
        stress(rows)
    if mode != "support":
        print("Explicit pair checks passed")
