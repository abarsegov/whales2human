"""FL70. Rebuild recording streams, issue on observed prefixes and audit cutoffs."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from hashlib import sha256
from math import log, log1p
from pathlib import Path
import sys

from fl70_ticks import oracle

SRC = Path(__file__).resolve().parents[1] / "bout_opening_repeat.py"
assert sha256(SRC.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == (
    "609ed93ef87585e2f5b5b3731d66195aeda0ca96d050c4bd63f1131054d993c7")
sys.path.insert(0, str(SRC.parent))
import bout_opening_repeat as ref

M = 1_000_000


def read_tracks(paths):
    calls, dates = ref.calls(paths)
    assert len(calls) == 3933 and len(set(dates.values())) == 14
    # Form connected groups over ALL tags, before any time or role restriction.
    names = defaultdict(set)
    for r in ref.read(paths[0], ref.DIGESTS[0]):
        who = r["Name"].strip()
        if who and who != "UNID":
            names[who].add(dates[r["Tag"]])
    group = {d: d for d in dates.values()}
    for days in names.values():
        labels = {group[d] for d in days}
        group = {d: min(labels) if g in labels else g for d, g in group.items()}
    tracks = defaultdict(list)
    audit = Counter()
    for a in calls:
        ticks = [round(t*M) for t in a.clicks]
        audit["incomplete"] += int(len(ticks) < a.n)
        if a.tag == "sw106a":
            kept = [t for t in ticks if t < 30625*M]
            audit["removed_rows"] += int(not kept)
            audit["removed_marks"] += len(ticks)-len(kept)
            ticks = kept
        if ticks:
            audit["rounded_ties"] += sum(i == j for i,j in zip(ticks,ticks[1:]))
            assert all(i <= j for i,j in zip(ticks, ticks[1:]))
            tracks[a.tag, a.rec].append((a.row, a.role, ticks))
    return tracks, dates, group, audit


def collapse(records, merge):
    events = sorted((tick, row, j, role) for row, role, times in records
                    for j,tick in enumerate(times))
    keep = []
    for a in events:
        if not keep or a[0] > keep[-1][0] + merge:
            keep.append(a)
    return keep


def early(ticks, i, prev):
    # First retained tick of this group has index i and prev starts its predecessor.
    s = ticks[i]
    u = ticks[i+1]
    durations = [(s-ticks[i-1])/M, (ticks[i-1]-ticks[prev])/M, i-prev]
    counts = [i-bisect_left(ticks, s-k*M, 0, i) for k in (2,10,30)]
    first = (ticks[prev+1]-ticks[prev])/M if i > prev+1 else 0
    return [*map(log1p, durations+counts), first, int(i == prev+1), log((u-s)/M)]


def later(ticks, i, b):
    t = ticks[i] + M//2
    seen = bisect_right(b, t)
    count = bisect_right(ticks, t)-i
    counts = [seen-bisect_left(b, t-k*M) for k in (2,10,30)]
    last = min(60, (t-b[seen-1])/M) if seen else 60
    period = min(60, (b[seen-1]-b[seen-2])/M) if seen >= 2 else 60
    return [*map(log1p, [count,*counts,last,period,abs(last-period)]),
            int(seen == 0), int(seen < 2)]


def forecast(records, threshold=500000, merge=2000, shift=0, check=False):
    events = collapse(records, merge)
    ticks = [a[0] for a in events]
    b = sorted(times[0]+shift for _,role,times in records if role == 1)
    breaks = [0] + [j for j in range(1,len(ticks)) if ticks[j]-ticks[j-1] > threshold]
    before = []
    results = []
    for i in range(1,len(events)):
        if ticks[i]-ticks[i-1] > threshold:
            before.append(i)
            continue
        j = i-1
        if not before or j != before[-1]:
            continue
        prev = before[-2] if len(before) > 1 else 0
        (s,r,k,a), (u,r2,_,_) = events[j:i+1]
        t = s+M//2
        assert u <= t
        eligible = (a > 1 and k == 0 and r == r2)
        span_x = early(ticks, j, prev)
        other = later(ticks, j, b)
        if check:
            # Redact the future, including raw near-ties, at each issue time.
            # Retention is left-to-right and the accepted prefix is immutable.
            end1 = bisect_right(ticks, u)
            end2 = bisect_right(ticks, t)
            assert end1 == i+1
            assert span_x == early(ticks[:end1], j, prev)
            assert other == later(ticks[:end2], j, b[:bisect_right(b,t)])
            assert len(before) and j and ticks[j]-ticks[j-1] > threshold
            assert ticks[j+1]-ticks[j] <= threshold
        # Only after issuing both feature vectors, look up labels.
        end = breaks[len(before)+1] if len(before)+1 < len(breaks) else len(ticks)
        span = min(2*M, ticks[end-1]-u)
        next_b = bisect_right(b,t)
        wait = min(2*M, b[next_b]-t) if next_b < len(b) else 2*M
        results.append(dict(key=(s,u,span,eligible,wait), x1=span_x,
                            x2=span_x[:-1]+other+[span_x[-1]],
                            y1=span/M, y2=wait/M, eligible=eligible,
                            covered=ticks[-1] >= t+2*M,
                            two=(end == i+1), raw_pair=(r == r2 and k == 0)))
    if check:
        expected = oracle(records, threshold, merge)
        assert [r["key"] for r in results] == expected
    return results, (len(ticks),len(breaks),len(breaks)-1-len(results))


def collect(data, threshold=500000, merge=2000, shift=0, check=False, show=False):
    tracks, dates, groups, audit = data
    first_tag = {day:min(t for t,d in dates.items() if day == d) for day in set(dates.values())}
    out = []
    total = Counter()
    if show:
        print("dates groups tags REC", len(groups), len(set(groups.values())),len(dates),len(tracks))
        print("source", sorted(audit.items()))
        print("day block tag REC min_s max_s rows raw kept runs single-after-first issued paired B-eligible")
    for (tag, rec),records in sorted(tracks.items()):
        rows, (n, runs, single) = forecast(records, threshold, merge, shift, check)
        day = dates[tag]
        for r in rows:
            r.update(day=day, group=groups[day], tag=tag, rec=rec, first=tag == first_tag[day])
            if tag == "sw133b":
                r["eligible"] = False
        out.extend(rows)
        raw = sum(len(t) for _,_,t in records)
        stats = dict(rows=len(records),raw=raw,kept=n,runs=runs,single=single,issued=len(rows),
                     paired=sum(r["raw_pair"] for r in rows), B=sum(r["eligible"] for r in rows))
        total.update(stats)
        if show:
            print(day,groups[day],tag,rec,f"{min(a[2][0] for a in records)/M:.6f}",
                  f"{max(a[2][-1] for a in records)/M:.6f}",*stats.values())
    if show:
        print("totals",sorted(total.items()))
        print("two-mark groups scored",sum(r["two"] for r in out))
    return out


def self_check():
    # At exactly the landmark B is in the past and a later B cannot change the features.
    prefix = [(1,0,[0]),(2,2,[M,M+120000]),(3,1,[M+500000])]
    a = forecast(prefix,check=True)[0][0]
    b = forecast(prefix+[(4,1,[M+500001])],check=True)[0][0]
    assert a["key"][-1] == 2*M and b["key"][-1] == 1
    assert a["x1"] == b["x1"] and a["x2"] == b["x2"]
    assert a["x2"][-3:-1] == [0,1]
    # Future replacements through a long tail can alter the label only.
    c = forecast(prefix+[(5,2,[M+680000,2*M])],check=True)[0][0]
    assert a["x1"] == c["x1"] and a["x2"] == c["x2"] and c["y1"] > a["y1"]


if __name__ == "__main__":
    self_check()
    data = read_tracks(sys.argv[1:])
    for gap,merge in ((500000,2000),(400000,2000),(300000,2000),(500000,0),(500000,15000)):
        rows = collect(data,gap,merge,check=True,show=(gap,merge)==(500000,2000))
        print("oracle and redaction",gap,merge,len(rows),sum(r["eligible"] for r in rows))
