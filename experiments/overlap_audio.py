"""Cross the #1132 overlap flag with the #1059 audio exclusion on unchanged S04 data."""
import argparse
from contextlib import redirect_stdout
import io
from fractions import Fraction
from hashlib import sha256
from math import exp
from pathlib import Path
import runpy
import sys


def require(path, expected):
    if sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Check {path.name}")


def alternating(a, b):
    """Earliest feasible extension at each step, try either starting stream."""
    for seq in ((a, b, a, b), (b, a, b, a)):
        t = None
        for marks in seq:
            t = next((x for x in marks if t is None or x-t > Fraction(1, 50)), None)
            if t is None:
                break
        else:
            return True
    return False


def setup(args):
    require(args.recount/"own_cycle_recount.py", "cdf1f5a3ae39b0bb270967d3f4b23c89c6f4902b4dc32ec459ac7ebe854009e9")
    require(args.recount/"s04_biff.py", "0ed9c3354d0ddb6d7359bc5d4e776a798de44ea8281caf084a098401e3d459b0")
    require(args.review/"caller_switches.py",
            "51ce1b4b5ace98ea16c3c01161bef5f5ab1ecd2157a9b5dac9f3acfdc654db13")
    audit = runpy.run_path(str(args.review/"caller_switches.py"))
    alt = runpy.run_path(str(args.recount/"own_cycle_recount.py"))
    sheets = alt["load"](args.data/"S04")
    co = alt["build"](sheets)
    with redirect_stdout(io.StringIO()):
        pins = audit["prepare"](args.audio, args.reader, args.model, args.remote, args.data)
    c = audit["Cohort"](pins)
    assert len(co["cases"]) == len(c.iv) == 244
    assert sum(x["event"] for x in co["cases"]) == sum(x["event"] for x in c.iv) == 234
    rows = {(name, r["line"]+1): r for name, st in co["streams"].items() for r in st["other"]}
    assert len(rows) == sum(len(st["other"]) for st in co["streams"].values()) == 241
    keymap = {}
    for i in sorted(c.other):
        tag, clip, row = c.refs[i]
        name = f"{tag}_Coda_{clip}"
        r = rows[name, row]
        assert c.rows[i]["tag"] == tag
        for stored, original in zip(c.rows[i]["clicks"], r["times"], strict=True):
            delta = Fraction(stored, c.oc.U)-clip*c.aa.m.SHIFT-original
            assert abs(delta) <= Fraction(1, 10**11)
        keymap[i] = r
    assert len({id(r) for r in keymap.values()}) == 241
    overlap = {i for i, r in keymap.items() if r["cert_overlap"]}
    strict = set()
    for i in overlap:
        r = keymap[i]
        for w in sheets[r["sheet"]]:
            if w["wearer"] and not (w["unknown"] or w["flag"] or r["flag"]):
                if alternating(w["times"], r["times"]):
                    strict.add(i)
                    break
    assert len(overlap) == 93 and len(c.a) == 125 and len(c.other-c.unreliable) == 170
    print("matched", len(keymap), "overlap", len(overlap), "interleaved", len(strict))
    for name, group in (("near", c.a), ("far", c.other-c.a-c.unreliable),
                        ("unavailable", c.unreliable), ("sheet-near", c.w)):
        print("agreement", name, len(group), len(group & overlap), len(group & strict))
    for tag in sorted(c.ctx):
        mask = {i for i in c.other if c.clip[i][0] == tag}
        print("tag", tag, len(mask), len(mask & c.a), len(mask & overlap),
              len(mask & c.a & overlap), len(mask & c.a & strict))
    return c, alt, co, keymap, overlap, strict


def recount(alt, co, keymap, keep, label, split):
    ids = {id(keymap[i]) for i in keep}
    if split:
        ends = alt["stream_ends"](co, split=lambda r: "yes" if id(r) in ids else "no")
        for streams in ends.values():
            for key in ("yes", "no"):
                streams.setdefault(key, [])
        design = alt["risk_design"](co, ends, cue_sets=["yes", "no"])
        cols = [0, 1, 2, 3]
    else:
        ends = alt["stream_ends"](co, drop={id(r) for r in keymap.values()}-ids)
        design = alt["risk_design"](co, ends)
        cols = [0, 1, 2]
    assert len(design) == 234
    for date in ["all"]+sorted({t[1]["date"] for t in design}):
        sub = [t for t in design if date == "all" or t[1]["date"] == date]
        b = alt["fit"](sub, cols)
        o, e = alt["counts"](sub)
        print("recount", label, date, len(keep), len(sub), o, round(e, 7), round(exp(b[0]), 8),
              "support", e >= 8)
        if date == "all":
            result = o, e, exp(b[0])
            if split:
                print("profile", label, *alt["profile"](sub, cols, b))
    return result


def assess(c, mask, label, uncertain):
    def score(v):
        n, o, e, b = c.estimate(mask, v, direct=True)
        return n, o, e, exp(b)

    answer = score(c.iv)
    print("original", label, "all", *answer)
    for day in sorted({v["date"] for v in c.iv}):
        print("original", label, day, *score([v for v in c.iv if v["date"] == day]))
    keep = [v for v in c.iv if "%s_Coda_%s" % c.clip[v["line"]] not in uncertain]
    print("original", label, "omit-two", *score(keep))
    if label == "restore":
        values = [score([v for v in c.iv if c.clip[v["line"]] != pair])[-1]
                  for pair in c.aa.m.CLIPS]
        print("leave-one", len(values), min(values), max(values), sum(h < .90 for h in values))
    return answer[1:]


def main(args):
    c, alt, co, keymap, overlap, strict = setup(args)
    if not args.no_control:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from overlap_control import control
        print("control", control(c, c.a & overlap))
    if args.control_only:
        return
    o, e, h = recount(alt, co, keymap, overlap, "overlap", True)
    assert (o, round(e, 2), round(h, 3)) == (5, 7.59, .632)
    for label, back in (("excluded", set()), ("restore", overlap), ("alternate", strict)):
        mask = c.a-back
        baseline = assess(c, mask, label, alt["UNCERTAIN"])
        check = recount(alt, co, keymap, c.other-mask, label, False)
        delta = [v-u for v, u in zip(check, baseline, strict=True)]
        assert max(map(abs, delta)) < 1e-9
        print("replay-delta", label, *delta)
    positive = (c.other-c.unreliable-c.a) | overlap
    recount(alt, co, keymap, positive, "overlap-or-far", True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("recount", "review", "audio", "reader", "model", "remote", "data"):
        parser.add_argument(arg, type=Path)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--no-control", action="store_true")
    group.add_argument("--control-only", action="store_true")
    main(parser.parse_args())
