"""Compare marked follower predictions at onset, after selection and after waiting."""
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from statistics import mean
import sys

S = 1_000_000
PARENT = "8aa1e89218bf2d6b0b8d742efbadfa8a80c49624a1262b311b447425007290b5"


@dataclass(frozen=True)
class Pick:
    f: int
    recent: int
    older: int
    order: int
    wait: int
    ids: frozenset


def pick(now, role, marks):
    if len({t for t, _, _, _ in marks}) != len(marks):
        return None
    prior = [m for m in marks if m[0] < now]
    candidates = {}
    last = None
    for i, (_, who, line, _) in enumerate(prior):
        if who == role:
            last = i
        else:
            candidates[who] = line
    if len(candidates) < 2 or last is None or last+1 >= len(prior):
        return None
    recent, older = sorted(candidates, key=lambda w: max(
        t for t, r, _, _ in prior if r == w), reverse=True)[:2]
    x, _, xline, duration = prior[last]
    tf, f, fline, _ = prior[last+1]
    if duration is None or f not in (recent, older) or not 100000 <= tf-(x+duration) <= 4*S:
        return None
    return Pick(f, recent, older, recent if last+2 == len(prior) else older,
                duration, frozenset([fline, xline, candidates[recent], candidates[older]]))


def prefix(a, marks):
    # Current role and occurrence are supplied by the annotation. No current gap.
    return [(m.t, m.role, m.line, m.g+m.h if m.third <= a.t and m.valid and m.t < a.t else None)
            for m in marks if a.t-30*S <= m.t <= a.t]


def check(a, history, future, p):
    assert pick(a.t, a.role, prefix(a, history)) == p
    # Regenerate a past-only event stream using starts and arrived valid gaps.
    obs = []
    for m in history:
        if a.t-30*S <= m.t <= a.t:
            g = m.g if m.t+m.g <= a.t and m.t < a.t else 900001
            h = m.h if m.t+g+m.h <= a.t and m.t < a.t else 900002
            seen = g+h if min(g, h) >= 15000 and max(g, h) <= 600000 else None
            obs.append((m.t, m.role, m.line, seen))
    assert pick(a.t, a.role, obs) == p
    assert all(t.t > a.t for t in future)


def target(p, sender, start, future, minimum):
    if not future or future[0].t > start+4*S:
        return "no timely onset"
    y = future[0]
    if len(future) > 1 and y.t == future[1].t:
        return "tied outcome"
    if y.t < start+minimum:
        return "too early"
    if y.role == sender:
        return "same sender"
    if y.role not in (p.recent, p.older):
        return "outside pair"
    return y.role


def enroll(par, groups, tags):
    scored, decisions = par.select(groups, tags)
    original = {q.a.line: (q, y) for q, y in decisions}
    dev = tags == par.DEV
    assert (len(decisions), len(scored)) == ((208, 144) if dev else (13, 3))
    assert par.hits(scored) == ([103, 111, 83] if dev else [1, 2, 2])
    issued, matched = [], set()
    for key in sorted(groups, key=lambda k: (tags.index(k[0]) if k[0] in tags else 99, k[1:])):
        if key[0] not in tags:
            continue
        v = groups[key]
        for j, a in enumerate(v):
            p = pick(a.t, a.role, prefix(a, v))
            check(a, [m for m in v if m.t <= a.t], [m for m in v if m.t > a.t], p)
            if p is None:
                continue
            future = v[j+1:j+3]
            y = future[0] if future else None
            keep = a.valid and (not y or y.t > a.third)
            timer = not y or y.t > a.t+p.wait
            reason = "retain" if keep else "invalid" if not a.valid else "intervening"
            if keep:
                q, ref = original[a.line]
                assert (q.f.role, q.recent.role, q.older.role) == (p.f, p.recent, p.older)
                answer = target(p, a.role, a.third, future, 100000)
                assert answer == (ref if isinstance(ref, str) else ref.role)
                matched.add(a.line)
            ids = p.ids | {a.line} | ({y.line} if y else set())
            issued.append((key[0], p, a, future, keep, timer, reason, ids))
    assert matched == original.keys()
    return issued


def audit(par, groups, path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        dates = {v["Tag"]: v["Date"] for v in csv.DictReader(f)}
    assert len(set(dates[t] for t in par.DEV+par.REPLAY)) == 14
    with Path("follower-views.private.csv").open("w", newline="", encoding="utf8") as f:
        out = csv.writer(f)
        out.writerow("source sha date split tag rec bout start_us last_mark_us count use".split())
        for (tag, rec, bout), rows in groups.items():
            out.writerow(["S19A-2025", par.SHA, dates[tag], "dev" if tag in par.DEV else "replay",
                          tag, rec, bout, rows[0].t, rows[-1].t, len(rows), "one tag per date, reused"])
    print("view groups", len(groups), "tags", len(set(k[0] for k in groups)))

def compare(stage):
    n = len(stage)
    outcomes = Counter(y if isinstance(y, str) else "choice" for _, p, y in stage)
    tally = [sum(getattr(p, name) == y for _, p, y in stage) for name in ("f", "recent", "order")]
    return [n, outcomes["choice"], *tally], outcomes


def delta(stage, which=3):
    row, _ = compare(stage)
    return (row[2]-row[which])*100/row[0] if row[0] else float("nan")


def detail(stages):
    base, retained = stages["start"], stages["retain"]
    tags = sorted({tag for tag, _, _ in base})
    common = {d for d, _, _ in retained}
    except_day = lambda s, d: [r for r in s if r[0] != d]
    same_day = lambda s, d: [r for r in s if r[0] == d]
    changes = []
    for tag in tags:
        current = same_day(base, tag)
        sub = same_day(retained, tag)
        print("day", tag, compare(current)[0], compare(sub)[0])
        if tag in common:
            changes.append(delta(sub)-delta(current))
    omissions = [delta(except_day(retained, d))-delta(except_day(base, d)) for d in tags]
    print("selection on common dates, smallest omission", round(mean(changes), 6),
          round(min(omissions), 6))
    extra = [(d, y) for d, _, y in stages["dropped"] if isinstance(y, int)]
    print("dropped choices by day", dict(Counter(d for d, _ in extra)))
    for rule, index in [("recent", 3), ("order", 4)]:
        disagreements = Counter(d for d, p, y in base if p.f != getattr(p, rule) and isinstance(y, int))
        print("start minus", rule, "pooled equal min-omit", *(round(x, 6) for x in
              (delta(base, index), mean(delta(same_day(base, t), index) for t in tags),
               min(delta(except_day(base, t), index) for t in tags))), "scored disagreements", dict(disagreements))
    orig = compare(base)[0]
    kept = compare(retained)[0]
    later = compare(stages["third"])[0]
    net = lambda v: v[2]-v[3]
    change = [net(kept)-net(orig), net(later)-net(kept)]
    print("net change selection then timing", change, "points per issued",
          [round(100*x/orig[0], 6) for x in change])


def score(rows, par, name):
    stages = defaultdict(list)
    used = set()
    minimum = 300000 if name == "300ms" else 100000
    for tag, p, a, future, keep, timer, reason, ids in rows:
        if name == "disjoint":
            if used & ids:
                continue
            used.update(ids)
        if name == "no-March-2" and tag == "sw061b":
            continue
        if name == "flags":
            # Require the entire observation window to finish before the guarded tail.
            if tag not in par.FLAGS or a.t+max(a.third-a.t, p.wait, 0)+4*S >= (par.FLAGS[tag]-30)*S:
                continue
        def record(stage, time):
            y = target(p, a.role, time, future, minimum)
            stages[stage].append((tag, p, y))
        record("start", a.t)
        record(reason, a.t)
        if keep:
            record("third", a.third)
        else:
            record("dropped", a.t)
        if timer:
            record("timer-kept", a.t)
            record("timer", a.t+p.wait)
    print("analysis", name, "selection", round(delta(stages["retain"])-delta(stages["start"]), 6))
    for key in ("start", "retain", "third", "dropped", "invalid", "intervening", "timer-kept", "timer"):
        row, outcomes = compare(stages[key])
        if name == "main" or key in ("start", "retain", "third"):
            print(key, row, dict(outcomes) if name == "main" else "")
    if name == "main":
        detail(stages)


if __name__ == "__main__":
    source, table = map(Path, sys.argv[1:])
    assert sha256(source.read_bytes()).hexdigest() == PARENT
    sys.path.insert(0, str(source.resolve().parent))
    import returning_partner as parent
    assert Path(parent.__file__).resolve() == source.resolve()
    groups = parent.read(table)
    audit(parent, groups, table)
    for tags in [parent.DEV, parent.REPLAY]:
        print("cohort", tags)
        rows = enroll(parent, groups, tags)
        for mode in ["main", "disjoint", "300ms"]:
            score(rows, parent, mode)
        if tags == parent.DEV:
            for mode in ["flags", "no-March-2"]:
                score(rows, parent, mode)
