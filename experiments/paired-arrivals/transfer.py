"""FL275 roster. Select by counts without reading replay or waveform outcomes."""
from collections import Counter, defaultdict
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import archive as a


def names(meta):
    return ["AMAR"+k+"."+meta["file"+k] for k in ("384", "705")]


def roster():
    counts = a.table(a.COUNTS, "pair", "target")
    old = {meta["pair"] for meta, _ in a.roster().values()}
    forbidden = {n for meta in counts.values() if meta["pair"] in old for n in names(meta)}
    buckets = defaultdict(list)
    for k, meta in counts.items():
        if k[0] not in old and not int(meta["old"]) and int(meta["gaps"]):
            buckets[meta["file384"][:8], k[1]].append(k)
    keys = set()
    for bucket in buckets.values():
        keys.update(sorted(bucket, key=lambda k:(-int(counts[k]["gaps"]), int(k[0])))[:2])
    assert not any(n in forbidden for k in keys for n in names(counts[k]))
    groups = defaultdict(list)
    for k, gap in a.table(a.GAPS, "pair", "target", "wM").items():
        if k[:2] in keys:
            groups[k[:2]].append(gap)
    out = {}
    for k in sorted(keys):
        meta = counts[k]
        assert len(groups[k]) == int(meta["gaps"])
        name = names(meta)[int(k[1] == "705")]
        assert name not in out
        out[name] = meta, groups[k]
    return out


def acquire(directory):
    assert __debug__ and not directory.resolve().is_relative_to(a.p.HERE.parents[1])
    records = roster()
    print("files", len(records), "dates", len({r["file384"][:8] for r, _ in records.values()}),
          "gaps", sum(len(g) for _, g in records.values()), flush=True)
    print("targets", sorted(Counter(n[4:7] for n in records).items()), flush=True)
    directory.mkdir(exist_ok=True, parents=True)
    size = 0
    for i, name in enumerate(sorted(records), 1):
        path = directory/(name+".clip")
        if not path.exists():
            h = a.get(name, 0, 16384)
            head, start, stop, _, _ = a.span(name, h)
            blob = h[:head]+a.get(name, start, stop)
            a.decode(name, blob)
            with path.open("xb") as dest:
                dest.write(blob)
        else:
            a.decode(name, path.read_bytes())
        size += path.stat().st_size
        if not i % 8 or i == len(records):
            print("verified", i, "bytes", size, flush=True)


if __name__ == "__main__":
    acquire(Path(sys.argv[1]))
