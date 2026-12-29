"""Recompute #26 coverage and #465 priority rosters from public inputs only."""
import csv
import hashlib
import io
import runpy
import sys
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from datetime import datetime
from decimal import Decimal as D, ROUND_FLOOR, ROUND_CEILING
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory


def load(p, digest=None):
    raw = p.read_bytes()
    if digest:
        assert hashlib.sha256(raw).hexdigest() == digest, p.name
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))


def author_hash(p, sha):
    raw = p.read_bytes().replace(b"\r\n",b"\n")
    assert hashlib.sha256(raw).hexdigest() == sha


def lineages(data):
    # #4592 keeps the original positions and appends extra parts in line order.
    ids = [(i,1) for i in range(2,len(original)+2)]
    if len(data) > len(original):
        ids += [(i,k) for i,n in sorted(parts.items()) for k in range(2,n+1)]
    assert len(ids) == len(data)
    return dict(zip(ids,data))


def ticks(row):
    t = D(row["TsTo"])
    marks = [t]
    n = int(row["nClicks"])
    gaps = tuple(D(row[f"ICI{j}"] or "0") for j in range(1,min(41,n)))
    for gap in gaps:
        if gap <= 0:
            break
        marks.append(marks[-1]+gap)
    return n, gaps, marks


def overlaps(a,b):
    return a[0] <= b[1] and a[1] >= b[0]


def catalog(data):
    times, pulse, complete, side, tracks = {}, {}, {}, {}, defaultdict(list)
    buckets, votes, blocked = defaultdict(list), defaultdict(Counter), set()
    for k,r in data.items():
        tag = r["Tag"]
        tracks[tag].append(k)
        if r["codaNUM2018"] in dates:
            votes[tag][dates[r["codaNUM2018"]]] += 1
        n, gaps, clicks = ticks(r)
        complete[k] = n <= 40 and n == len(clicks)
        side[k] = r["Focal"].strip()
        times[k] = (clicks[0],clicks[-1])
        ipi = [float(r[f"IPI{i}"] or 0) for i in range(1,41)]
        vals = [v for v in ipi if v>0 and v!=65535]
        pulse[k] = median(vals) if vals else None
        buckets[n].append((tag,k,gaps))
    day = {t:c.most_common(1)[0][0] for t,c in votes.items()}
    for peers in buckets.values():
        for t,a,gaps in peers:
            if side[a]!="1.0" or t not in day:
                continue
            for u,b,other in peers:
                if t!=u and day[t]==day.get(u) and all(
                        abs(x-y)<=D(".002") for x,y in zip(gaps,other)):
                    blocked.update([a,b])
    roster = {}
    for t,seq in tracks.items():
        seq.sort(key=lambda k:times[k][0])
        heads = [k for k in seq if side[k]=="1.0"]
        sig = [pulse[k] for k in heads if pulse[k] is not None]
        other = [k for k in seq if side[k]=="0.0"]
        reference = median(sig) if len(sig)>=10 else None
        # Split into blocks of activity, joining gaps no larger than 30 s.
        block, edge = {}, None
        for k in seq:
            a,z = times[k]
            if edge is None or a>edge+30:
                left = a
            edge = max(edge,z) if edge is not None else z
            block[k] = left
        uncertain = [times[k][1] for k in other if not complete[k]]
        masked = [times[k] for k in seq if k in blocked]
        for previous, target in zip(heads,heads[1:]):
            stop,start = times[previous][1],times[target][0]
            if not complete[previous] or block[previous]!=block[target] or not stop<start<=stop+60:
                continue
            if any(overlaps(x,(stop-60,start)) for x in masked):
                continue
            if any(stop-7<u<start for u in uncertain):
                continue
            earlier = [k for k in other if complete[k] and start-2<times[k][1]<=start]
            cue = min(earlier,key=lambda k:start-times[k][1]) if earlier else None
            near = bool(cue and reference is not None and pulse[cue] is not None
                        and abs(pulse[cue]-reference)<=.10)
            roster[target] = (cue,near)
    return roster, times, day


def padded(start,end):
    return ((start-D(".5")).quantize(D(".001"),rounding=ROUND_FLOOR),
            (end+D(".5")).quantize(D(".001"),rounding=ROUND_CEILING))


def covers(data, day, a, span):
    tag = data[a]["Tag"]
    return any(sw(w)==tag and w["date"]==day[tag] and
               D(w["start_s"])<=span[0] and span[1]<=D(w["end_s"]) for w in windows)


def sw(w):
    return "sw"+w["tag_hint"].split("_")[1]


def review(name, rows):
    data = lineages(rows)
    roster,times,day = catalog(data)
    pairs = {(a,b) for b,(a,yes) in roster.items() if yes}
    outside = {p for p in pairs if not covers(data,day,p[0],padded(times[p[0]][0],times[p[1]][1]))}
    changed = []
    for a,b in original_pairs:
        k = (b[0],parts.get(b[0],1))
        span = padded(times[a][0],times[k if k in times else b][1])
        if name=="original":
            original_spans[a,b] = span
        assert covers(data,day,a,span)
        if span!=original_spans[a,b]:
            changed.append((a,b))
    n = sum(a is not None for a,_ in roster.values())
    print(name, len(roster), n, len(pairs), "lost",sorted(original_pairs-pairs),
          "added",sorted(pairs-original_pairs),"outside",sorted(outside),"fixed changes",changed)
    if name=="original":
        assert pairs==original_pairs
    if (3228,3) in times:
        for a,b in [((3228,1),(3229,1)),((3228,3),(3230,1))]:
            print("gap",a,b,f"{times[b][0]-times[a][1]:.7f}", "s")
    return len(roster),n,len(pairs)


if __name__ == "__main__":
    s01, dom, source, repair, posted = map(Path,sys.argv[1:])
    author_hash(repair, "ef3cc9354ed76bdcd763c9cb080787f31c097dda4bcdad508271ac068c2aac17")
    flags = repair.with_name("rows.csv")
    author_hash(flags, "cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494")
    dialogues = load(s01, "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")
    dates = {r["codaNUM2018"]: datetime.strptime(r["Date"].strip().replace("-","/"),"%d/%m/%Y").date().isoformat()
             for r in load(dom,"53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45")}
    original = load(source,"17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    raw = posted.read_bytes().replace(b"\r\n", b"\n").rstrip(b"\n")+b"\n"
    assert hashlib.sha256(raw).hexdigest()=="46887e1800fd6233a613af8b96b793c1d9c9d0a7efbb923aa18d308b79cce9c8"
    windows = load(posted)
    parts = {int(r["line"]):len(r["clicks"].split()) for r in load(flags)}
    flagged = set(parts) | {3608}
    w91 = [int(i) for w in windows for i in w["B91"].split("|") if i]
    original_pairs = {tuple((int(i),1) for i in pair.split("-"))
                      for w in windows for pair in w["pair465"].split("|") if pair}
    assert (len(windows),len(set(w91)),len(original_pairs))==(68,48,28)
    b_hits = []
    for line in w91:
        b=dialogues[line-2]
        i, = [j for j,r in enumerate(original,2) if r["Tag"]==b["REC"][:6]
              and abs(D(r["TsTo"])-D(b["TsTo"]))<=D(".002")]
        if i in flagged:
            b_hits.append((line,i))
    print("B91 hits",sorted(b_hits),"465 hits",sorted(i for pair in original_pairs for i,_ in pair if i in flagged))
    original_spans = {}
    summaries = [review("original", original)]
    mend = runpy.run_path(str(repair))["main"]
    with TemporaryDirectory() as folder:
        for name in ("clicks","both","both-s01"):
            out = Path(folder)/(name+".csv")
            with redirect_stdout(io.StringIO()):
                mend(source,out,what="clicks" if name=="clicks" else "both",
                     s01=s01 if name=="both-s01" else None)
            summaries.append(review(name,load(out)))
    assert summaries==[(959,135,28),(971,137,28),(981,143,30),(981,144,31)]
