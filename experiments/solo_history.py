"""How much earlier solo information can refresh a clock template?"""
from collections import defaultdict
from dataclasses import replace
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import runpy
import sys


if not __debug__:
    raise RuntimeError("Run with assertions enabled")
ROOT = Path(__file__).resolve().parent
SCRIPTS = ROOT / "clock-order"
for name, digest in [
    ("joint.py", "82743b98bd981eaa9bbc3656c43a6c35b57be0b1712a5389923f66b7da0d55d6"),
    ("clock.py", "dae72d90d8fd9bb58c7680da75d56d739d546a2c6100c1756d359c184ab863a3"),
]:
    assert sha256((SCRIPTS/name).read_bytes().replace(b"\r\n", b"\n")).hexdigest() == digest
sys.path.insert(0, str(SCRIPTS))
import clock
import joint

verify = runpy.run_path(str(ROOT / "so_verify.py"))["history"]
FIELDS = ["guy_coda_type", "decision_tree_coda_type"]


def role(row):
    return row.focal, row.form[0]


def histories(rows, margin=0):
    by_block = defaultdict(list)
    for row in rows.values():
        assert row.times[-1] - row.times[0] > margin
        by_block[row.bout].append(row)
    result, finished = {}, {}
    for group in by_block.values():
        solo = {r.line for r in group}
        for a, b in combinations(group, 2):
            if min(a.times[-1], b.times[-1]) - max(a.times[0], b.times[0]) > margin:
                solo.difference_update((a.line, b.line))
        for r in group:
            prior = [a for a in group if a.times[-1] < r.times[0]]
            finished[r.line] = len(prior)
            singles = [a for a in prior if a.line in solo]
            same = [a for a in singles if role(a) == role(r)]
            result[r.line] = (r.line in solo, sum(a.form == r.form for a in same),
                              len(same), len(singles))
    assert result == verify(rows, margin)
    return result, finished


def fits(rows, pairs, shared=True):
    if not pairs:
        return True
    return joint.certify(*joint.inequalities(rows, pairs, 2, shared, 2))


def days(blocks):
    return {clock.DAYS[tag] for tag, rec, bout in blocks}


def panel(path, field):
    rows = clock.read(path, field)
    blocks = {bout: pairs for bout, pairs, _ in joint.blocks(rows)}
    assert len(blocks) == 74 and sum(map(len, blocks.values())) == 454
    failed = {b for b, pairs in blocks.items() if not fits(rows, pairs)}
    assert (len(failed), len(days(failed))) == ((9, 5) if field == FIELDS[0] else (7, 3))
    return rows, blocks, failed


def describe(pairs, histories):
    # A true solo cannot finish between the two onsets of an overlap.
    assert all(histories[i][3] == histories[j][3] for i, j in pairs)
    print("  overlaps", len(pairs), "unique rows", len({i for p in pairs for i in p}))
    for col, key in [(2, "same role"), (1, "same form and role")]:
        for amount in (1, 2):
            limits = [min(histories[i][col], histories[j][col]) for i, j in pairs]
            print(" ", key, "both >=", amount, sum(v >= amount for v in limits))


def support(path):
    for field in FIELDS:
        rows, blocks, failed = panel(path, field)
        assert all(fits(rows, pairs, False) for pairs in blocks.values())
        history, _ = histories(rows)
        print(field, "74 blocks, separate failures 0, shared failures", len(failed),
              "in", len(days(failed)), "date groups. Earlier histories verified.")
        print("All")
        describe([p for group in blocks.values() for p in group], history)
        print("Rigid shared failures")
        describe([p for b in failed for p in blocks[b]], history)


def failures(rows, blocks, candidates, epochs):
    # For a template in one block the history only grows. Its count therefore
    # identifies every change in its allowed information, regardless of order.
    expanded = {i: replace(c, form=(*c.form, epochs[i])) for i, c in rows.items()}
    return {b for b in sorted(candidates) if not fits(expanded, blocks[b])}


def show(name, cohort):
    print(name, "blocks", len(cohort), "groups", len(days(cohort)))


def agreement(a, b):
    print("Both labels, identical blocks", len(a & b),
          "date groups of identical blocks", len(days(a & b)),
          "date groups common to panels", len(days(a) & days(b)))


def update(path):
    sets = defaultdict(list)
    for field in FIELDS:
        rows, blocks, failed = panel(path, field)
        history, _ = histories(rows)
        print(field)
        show("Rigid", failed)
        last = failed
        for j, label in enumerate(("same form", "same role", "any solo"), 1):
            refreshed = failures(rows, blocks, failed, {i: h[j] for i, h in history.items()})
            assert refreshed <= last
            show(label, refreshed)
            sets[label].append(refreshed)
            last = refreshed
        assert not failures(rows, blocks, failed, {i: i for i in rows})
        print("Unrestricted call identity control: feasible")
    for label, (a, b) in sets.items():
        print(label)
        agreement(a, b)



def stress(path):
    checks = defaultdict(list)
    for field in FIELDS:
        rows, blocks, failed = panel(path, field)
        base, _ = histories(rows)
        possible, finished = histories(rows, 4)
        assert all(not r[0] or possible[line][0] for line, r in base.items())
        print(field, "eligible histories verified at 0 and 4 ms")
        timestamps = {i: h[3] for i, h in possible.items()}
        broad = failures(rows, blocks, failed, timestamps)
        show("Any potential solo", broad)
        isolated, _ = clock.design(rows, isolated=True)
        restricted = {b: [p for p in pairs if p in isolated] for b, pairs in blocks.items()}
        print("Isolated overlaps", sum(map(len, restricted.values())),
              "empty blocks", sum(not pairs for pairs in restricted.values()))
        alone = failures(rows, restricted, failed, timestamps)
        all_rows = failures(rows, blocks, failed, finished)
        assert alone <= broad and all_rows <= broad
        show("Isolated only", alone)
        show("Any prior completion", all_rows)
        checks["any potential solo"].append(broad)
        checks["isolated only"].append(alone)
        checks["any prior completion"].append(all_rows)
    for label, (a, b) in checks.items():
        print(label)
        agreement(a, b)



if __name__ == "__main__":
    _, file, mode = sys.argv
    if mode == "support":
        support(Path(file))
    elif mode == "updates":
        update(Path(file))
    elif mode == "stress":
        stress(Path(file))
    else:
        raise SystemExit("Choose support, updates or stress")
