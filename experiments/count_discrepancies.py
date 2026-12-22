"""Independent return selection on paired views. Plan 65a3e95b."""
from argparse import ArgumentParser
from collections import Counter
from contextlib import redirect_stdout
from fractions import Fraction as F
from hashlib import sha256
import io
from itertools import accumulate
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import count_corroboration as cc

MS = 1_000_000


def triple(e):
    return tuple(c.row for c in cc.trip(e))


def balance(seq):
    p, a, b = seq
    return p.role == b.role and a.role != b.role


def points(c):
    assert c.end is not None
    return tuple(accumulate(c.gaps, initial=c.start))


def error(x, y, offset):
    assert len(x) == len(y)
    return max(abs(a+offset-b) for a, b in zip(x, y))


def nearby(seq, focus, t):
    others = [c for c in seq if c.rec == focus.rec and c.row != focus.row]
    marks = [q for c in others if c.end is not None for q in points(c)]
    return [sum(c.end is None for c in others),
            *(sum(abs(q-t) <= tol*MS for q in marks) for tol in (2, 10))]


def detail(rc, tags, calls, pair, original):
    (p, a, b), (x, y, z) = [tuple(calls[k] for k in ids) for ids in pair]
    print("case", *pair, "role patterns", balance((p, a, b)), balance((x, y, z)))
    long, short = points(p), points(x)
    assert (len(long), len(short)) == (6, 5)
    choices = [long[:j]+long[j+1:] for j in range(6)]
    errors = [error(v, short, short[0]-v[0]) for v in choices]
    print("relative ms", *(f"{v/MS:.6f}" for v in errors))
    offset = F(y.start-a.start + z.start-b.start, 2)
    print("A B fixed-offset ms", *(float(error(points(home), points(away), offset)/MS)
                                  for home, away in ((a, y), (b, z))))
    viable = [j for j, err in enumerate(errors) if err <= 2*MS]
    print("qualified positions", *(j+1 for j in viable))
    print("minimum separation of alternatives ms",
          min((abs(long[j]-long[k])/MS for j in viable for k in viable if k < j), default=None))
    for j in viable:
        keep = choices[j]
        fixed = error(keep, short, offset)
        print("delete", j+1, "fixed ms", float(fixed/MS), "end shift ms", (keep[-1]-p.end)/MS)
        for focus, t in ((p, long[j]), (x, long[j]+offset)):
            print("other rows incomplete, marks within 2 and 10 ms", focus.tag,
                  *nearby(tags[focus.tag], focus, t))
    if len(viable) != 1:
        print("no unique qualifying deletion", len(viable))
        return
    gaps = tuple(v-u for u, v in zip(keep, keep[1:]))
    shape = min(gaps[:2]) > max(gaps[2:]) and 5*sum(gaps[:2]) >= 7*sum(gaps[2:])
    replacement = p._replace(start=keep[0], end=keep[-1], gaps=gaps, ident=shape)
    updated = {p.tag: [replacement if c == p else c for c in tags[p.tag]]}
    after = {triple(e): e for e in rc.events(updated, [p.tag])[0]}
    before = {triple(e) for e in original if e.b.tag == p.tag}
    assert pair[0] in before
    print("edited original N removed added B remains with P and A",
          len(before), len(before-set(after)), len(set(after)-before), pair[0] in after)
    if pair[0] in after:
        e = after[pair[0]]
        print("counterfactual repeat", len(points(e.p)) == len(points(e.b)))


def run(args):
    assert sha256(args.align.read_bytes()).hexdigest() == cc.ALIGN
    sys.path.insert(0, str(args.align.parent.resolve()))
    import tempo_view_agreement as api
    with redirect_stdout(io.StringIO()):
        rc, rows, n, _, _ = cc.rd.inputs(args)
        _, times = cc.index(args)
        marks = {c for e in rows for c in cc.trip(e)}
        mapping, _ = cc.links(api, cc.windows(times), {cc.key(c)[0] for c in marks})

        class Source:
            def __truediv__(self, path):
                return args.s01 if path == "S01/DominicaCodas.csv" else args.retagged

        tags, _ = rc.load(Source())
    calls = {c.row: c for seq in tags.values() for c in seq}
    alternate = {e.b.row: e for tag in tags for e in rc.events(tags, [tag])[0]}
    wanted = []
    for name, panel in zip(cc.rd.NAMES, rc.PANELS):
        if name == "May":
            continue
        report = Counter()
        for e in rows:
            if e.b.tag not in panel:
                continue
            ids = [mapping.get(cc.key(c)) for c in cc.trip(e)]
            if not all(ids) or len({i[:2] for i in ids}) != 1:
                continue
            dest = tuple(k[2] for k in ids)
            match = alternate.get(dest[-1])
            report["total"] += 1
            report["pattern"] += balance([calls[k] for k in dest])
            report["eligible"] += match is not None
            report["same"] += bool(match and triple(match) == dest)
            if n[e.b] == n[e.a] != n[e.p]:
                wanted.append((triple(e), dest))
                print("independent selection", dest, "eligible", match is not None,
                      "same triple", bool(match and triple(match) == dest),
                      "repeat on same triple",
                      bool(match and triple(match) == dest and len(points(match.b)) == len(points(match.p))))
        print(name, "full rolePattern eligible sameTriple",
              *(report[k] for k in ("total", "pattern", "eligible", "same")))
    assert sorted(wanted) == [((2197, 2198, 2199), (2484, 2485, 2486)),
                              ((2708, 2709, 2710), (2617, 2618, 2619))]
    for pair in sorted(wanted):
        detail(rc, tags, calls, pair, rows)


if __name__ == "__main__":
    p = ArgumentParser()
    for name in ["code", "retagged", "s01", "s04", "align", "manifest"]:
        p.add_argument("--"+name, type=Path, required=True)
    run(p.parse_args())
