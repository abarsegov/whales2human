"""Compare delayed end labels with exact prefix timers. No parent outcome test."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys

import numpy as np

SHA = "7fb81b9d80a870080df4656d6bd6c8c002bbed09e988e7b29fba19e11b5d764f"


class Source:
    """Pass the parent's original data directory, or supply existing file locations."""
    def __init__(self, s19, s01, s04, t929, t738, t465, t548):
        self.paths = {"S19A/dswp-2014-2016-retagged-maor-2025.csv": s19,
                      "S01/DominicaCodas.csv": s01, "S04": s04,
                      "t929/catch_up.py": t929/"catch_up.py",
                      "t738": t738, "t465": t465, "t548/join_cycle.py": t548/"join_cycle.py"}

    def __truediv__(self, name):
        return self.paths[name]


def ledger(data, d, parents):
    m = sys.modules["own_cycle_2018"]
    manifest = m.digests()
    with Path("end-views.private.csv").open("w", encoding="utf8", newline="") as f:
        out = csv.writer(f)
        out.writerow("source name sha256 date tag cohort from to cut prior".split())
        def add(source, name, digest, date, tag, cohort, times, cut):
            out.writerow([source, name, digest, date, tag, cohort,
                          min(times) if times else "", max(times) if times else "",
                          cut, "spent, #1085"])
        for tag in sorted(m.DATES):
            for clip in sorted(m.SAMPLE.get(tag, ()) + m.FLAGS_ONLY.get(tag, ())):
                name = f"{tag}_Coda_{clip}.xls"
                role = "sample" if clip in m.SAMPLE.get(tag, ()) else "flag only"
                path = data/"S04"/name
                assert sha256(path.read_bytes()).hexdigest() == manifest[name]
                import xlrd
                ws = xlrd.open_workbook(str(path)).sheet_by_index(0)
                times = [ws.cell_value(r, c) for r in range(1, ws.nrows)
                         for c in range(4, ws.ncols) if ws.cell_value(r, c) != ""]
                add("S04", name, manifest[name], m.DATES[tag], tag, "S04 wearer", times, role)
        oc = parents["S19A wearer"][0]
        known = oc.manifest()
        add("S01", oc.S01, known[oc.S01], "linked", "", "date aid", [], "no targets")
        rows = oc.load(data, known)
        dates = oc.tag_dates(rows)
        spans = defaultdict(list)
        for r in rows:
            spans[r["tag"]].extend([r["start"]/oc.U, r["last"]/oc.U])
        for tag, times in spans.items():
            cohorts = [v["cohort"] for v in d.views if v["tag"] == tag]
            add("S19A", oc.S19A, known[oc.S19A], dates[tag], tag, " / ".join(cohorts),
                times, "parent cuts" if cohorts else "no risk rows")


def prepare(script, data):
    assert sha256(script.read_bytes()).hexdigest() == SHA
    spec = spec_from_file_location("coda_end", script)
    m = module_from_spec(spec)
    spec.loader.exec_module(m)
    original = m.view
    def extend(cohort, family, tag, ivs, cues, own, third, U):
        v = original(cohort, family, tag, ivs, cues, own, third, U)
        assert all(z["tag"] == tag for z in cues)
        v["marks"] = [tuple(x/U for x in z["clicks"]) for z in cues]
        return v
    m.view = extend
    views, parents, _, _ = m.load(data)
    d = m.Data(views)
    ledger(data, d, parents)
    r = m.risk_rows(d)
    labels = []
    marks = []
    for v in d.views:
        for j in sorted(range(len(v["marks"])), key=lambda k: v["cues"][k][0]):
            z = v["marks"][j]
            i = len(marks)
            assert len(z) == d.clicks[i] and z[0] == d.start[i]
            assert z[-1]-z[0] == d.dur[i] and np.all(np.diff(z) > 0)
            marks.append(z)
            labels.append(v["cohort"])
    assert len(marks) == 3682 and len(set(d.block)) == 370
    assert m.within(r["lag"], .2, 1.6).sum() == 27393
    assert m.within(r["lag"], 1.6, 4).sum() == 65649
    print("date groups, views, complete cues, blocks", len({v["date"] for v in d.views}),
          len(d.views), len(marks), len(set(d.block)))
    for name, (ns, _, nr, _) in m.ANCHORS.items():
        mine = np.array([d.of(i, "cohort") == name for i in range(len(d.E))])
        count = int(mine[r["silence"]].sum())
        assert mine.sum() == ns and count == nr
        print("audit", name, ns, count, labels.count(name))
    print("short/long", 27393, 65649)
    return m, d, r, np.asarray(labels), marks

def compare(m, d, r, labels, marks):
    lag, cue = r["lag"], r["cue"]
    active = (cue >= 0) & (lag <= 6)
    early = active & m.within(lag, .2, 1.6)
    late = active & m.within(lag, 1.6, 6)
    bands = [("main", early), ("release", late)]
    groups = defaultdict(list)
    for j in np.flatnonzero(early | late):
        groups[cue[j]].append(j)
    recent = np.full(len(cue), -np.inf)
    next_mark = np.full(len(cue), np.inf)
    for i, js in groups.items():
        times = np.asarray(marks[i])-d.start[i]
        for j in js:
            seen = times[times <= lag[j]]
            k = int(times.searchsorted(lag[j], side="right"))
            assert len(seen) == k and k > 0
            recent[j] = seen.max()
            if k < len(times):
                next_mark[j] = times[k]
            # Perturb every strictly later click, keeping cue labels fixed.
            changed = np.where(times > lag[j], times+1., times)
            assert changed[changed <= lag[j]].max() == recent[j]
    print("latest cue mark tied with comparison time",
          int(sum(early & (lag == recent))), int(sum(late & (lag == recent))))
    for delay in (.3, .15, 0.):
        full, release = [v.astype(bool) for v in m.end_terms(r, d.dur, delay)]
        if not delay:
            assert (full & early).sum() == 17934
        delta = (lag-recent)-delay
        timer = delta <= 0
        timer_release = (delta > 0) & (delta <= 2)
        # Independent interval union. A false end is strictly between marks.
        gaps = np.zeros(len(cue), dtype=bool)
        safe = np.zeros(len(cue), dtype=bool)
        exposure = np.array([max(0., np.diff(row).sum()) for row in marks])
        extra = np.zeros(len(marks))
        for i, row in enumerate(marks):
            times = np.asarray(row)-d.start[i]
            extra[i] = np.maximum(np.diff(times)-delay, 0.).sum()
            if i not in groups:
                continue
            js = groups[i]
            b = lag[js]
            interior = np.ones(len(b), dtype=bool)
            quiet = np.zeros(len(b), dtype=bool)
            for left, right in zip(times, times[1:]):
                quiet |= ((b-left)-delay > 0) & (b < right)
            for at in times:
                s = b-at
                interior &= (abs(s) > .001) & (abs(s-delay) > .001) & (abs(s-delay-2) > .001)
            gaps[js], safe[js] = quiet, interior
        assert np.allclose(exposure, d.dur, rtol=0, atol=1e-11)
        assert np.array_equal(gaps, (early | late) & (full != timer))
        assert not np.any((early | late) & timer & ~full)
        off = np.flatnonzero(gaps)
        assert np.all((next_mark[off]-recent[off]) > delay-1e-11)
        # A timer can label a gap as release when A is still running.
        assert np.array_equal(late & (timer_release != release),
                              late & gaps & (delta <= 2))
        print("delay", delay, "affected cues, quiet s, duration s, pooled fraction",
              int(sum(extra > 1e-10)), round(extra.sum(), 6), round(exposure.sum(), 6),
              round(extra.sum()/exposure.sum(), 7))
        for name, at in bands:
            actual = full if name == "main" else release
            predicted = timer if name == "main" else timer_release
            for cohort in ["all", *sorted(set(labels))]:
                keep = at if cohort == "all" else at & (labels[cue] == cohort)
                wrong = keep & (actual != predicted)
                print(name, cohort, "n label timer diff cues safeN safeDiff",
                      keep.sum(), (keep & actual).sum(), (keep & predicted).sum(),
                      wrong.sum(), len(set(cue[wrong])), (keep & safe).sum(), (wrong & safe).sum())
        print("end changes late", (late & gaps).sum(), "ties to timer",
              int(sum(early & (delta == 0))), int(sum(late & (delta == 0))))


if __name__ == "__main__":
    audit = sys.argv[1] == "--audit"
    parent, *paths = map(Path, sys.argv[2 if audit else 1:])
    inputs = prepare(parent, paths[0] if len(paths) == 1 else Source(*paths))
    if not audit:
        compare(*inputs)
