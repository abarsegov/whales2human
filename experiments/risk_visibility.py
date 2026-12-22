"""Coverage before any waveform injection. See risk-visibility-plan.md."""
from bisect import bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from other_audio import check, SCRIPT, DAY

SOUND = "b20b7e581e2a5ee17604eeeaf7904f6d7cc7b33d9bc95c14d0fd04694f002e8e"
TAG = "sw061b"
FS = 120000


def load(f, sha):
    check(f, sha)
    spec = spec_from_file_location(f.stem, f)
    mod = module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def collect(script, modules, data, reader, directory):
    os, vis = load(script, SCRIPT), load(reader, SOUND)
    jc = os.parent(modules)
    rows = jc.load(data, jc.manifest())
    dates = jc.tag_dates(rows)
    flags = jc.flag_duplicates(rows, dates)
    far = os.cohorts(jc, rows, flags)["far"]
    prep = os.prepare(jc, far, dates, flags)
    assert len(prep["D"]) == 957 and os.observed(prep["D"]) == 93
    audio, rec, _ = vis.load_audio(data/jc.S19A, directory)
    assert len(audio) == 218 and set(audio) == set(range(2, 220))
    tag = [r for r in rows if r["tag"] == TAG]
    assert len(tag) == 1270 and dates[TAG] == DAY
    own = defaultdict(list)
    for r in tag:
        i = r["line"]
        if i in audio:
            assert rec[i] == r["voice"][1]
            if r["focal"] == 1:
                own[rec[i]].append((i, r["start"], len(audio[i])))
    on, end = jc.wearer_index(tag, flags)

    def presence(group, t):
        for i, start, length in own[group]:
            k = 60000 + round(Fraction((t-start)*FS, jc.U))
            if k >= 9001 and k+3000 < length:
                return i, k
        return None

    def cue(times, t, span):
        k = bisect_right(times, t)
        return int(k > 0 and times[k-1] > t-span)

    ivs = prep["ivs"]
    tally, available, sites, parents = Counter(), Counter(), defaultdict(set), {}
    choices = {}
    relaxed = []
    for (i, risk, e), (date, counts, observed) in zip(prep["risk"], prep["D"], strict=True):
        if date != DAY:
            continue
        w = ivs[i]
        assert w["tag"] == TAG and w["event"]
        group = w["voice"][1]
        event = w["target"]
        parents[event] = group
        both = defaultdict(list)
        cells = Counter()
        for j in risk:
            v = ivs[j]
            assert v["voice"] == w["voice"]
            t = v["E"]+e
            assert e <= v["L"]
            z = cue(on, t, jc.U)
            c = cue(end, t, jc.U*2)
            cells[z, c] += 1
            if j == i:
                assert (z, c) == observed[:2]
            elif v["event"] and v["L"] == e:
                tally["tie"] += 1
                continue
            category = "observed" if i == j else "alternative"
            tally[category, c] += 1
            point = presence(group, t)
            if point is None:
                continue
            available[category, c] += 1
            sites[category, c].add(point)
            if j != i:
                both[z, c].append((*point, t))
        ref = Counter()
        for row, n in counts.items():
            ref[row[:2]] += n
        assert cells == ref
        if all(any(both[z, c] for z in (0, 1)) for c in (0, 1)):
            relaxed.append(group)
        for z in (0, 1):
            if both[z, 0] and both[z, 1]:
                choices[event, z] = both[z, 0], both[z, 1]
    assert len(parents) == 523 and tally["observed", 1] == 65
    for g in ("observed", "alternative"):
        for c in (0, 1):
            print(g, "cue", c, "covered/total", available[g, c], tally[g, c],
                  "distinct", len(sites[g, c]))
    print("excluded tied alternatives", tally["tie"])
    print("without onset matching", len(relaxed), sorted(Counter(relaxed).values()))
    passed = support(choices, parents)
    return passed, choices, parents, (jc, vis, tag, flags, audio, rec)


def support(choices, parents):
    events = {e for e, z in choices}
    groups = Counter(parents[e] for e in events)
    sites = [len({(i, k) for pair in choices.values() for i, k, t in pair[c]}) for c in (0, 1)]
    print("matched", len(events), "events", len(groups), "RECs", "sites 0/1", sites,
          "by onset", dict(Counter(z for e, z in choices)))
    for g in sorted(groups):
        print("REC", g, groups[g], "by onset",
              dict(Counter(z for e, z in choices if parents[e] == g)))
    passed = len(events) >= 20 and len(groups) >= 2 and min(sites) >= 10
    print("gate", passed)
    return passed


if __name__ == "__main__":
    collect(*map(Path, sys.argv[1:]))
