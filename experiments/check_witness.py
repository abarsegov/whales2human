"""Independent recount for 9752a6cb, comparing integer samples at 48 kHz."""
import argparse
import importlib.util
from pathlib import Path

import numpy as np


def verify(reader, cache):
    spec = importlib.util.spec_from_file_location("vertical", reader)
    v = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(v)
    names = [Path(x.split()[1]).stem for x in reader.with_name("vertical.sha256").read_text().splitlines() if x]
    assert names == sorted(names) and len(names) == 30
    all_rows = []
    for i, name in enumerate(names, 1):
        raw = np.load(cache/(name+".npy"), allow_pickle=False).copy()
        assert raw.shape[1] == 8
        raw[:, 0] += 60*(i-1)
        all_rows.append(np.column_stack((np.full(len(raw), i), raw)))
    chains = [s for s in v.sources(np.concatenate(all_rows)) if np.median(s[:, v.D5]) > -10]
    assert v.LOW == 48000
    files, paths = {}, []
    for ci, chain in enumerate(chains):
        path = []
        for r in chain:
            t = round(r[v.T]*48000)
            d1, d4, d5 = (round(r[k]*48) for k in (v.D1, v.D4, v.D5))
            assert abs(r[v.T]*48000-t) < 1e-6
            assert all(abs(r[k]*48-d) < 1e-6 for k, d in zip((v.D1, v.D4, v.D5), (d1, d4, d5)))
            hit = (t, ci, int(r[v.FILE]), d1, d4, d5, abs(r[v.R1]))
            path.append(hit)
            files.setdefault(hit[2], []).append(hit)
        paths.append(path)
    for mode in ("recent", "age"):
        triples = []
        pairs = 0
        for chain in paths:
            for own, target in zip(chain[:-1], chain[1:]):
                gap = target[0]-own[0]
                if not (target[2] <= 20 and 19200 <= gap <= 240000 and own[2] == target[2]):
                    continue
                pairs += 1
                candidates = []
                for rival in files[target[2]]:
                    age = target[0]-rival[0]
                    if (rival[1] != own[1] and 19200 <= age <= 240000 and
                            max(abs(rival[4]-own[4]), abs(rival[5]-own[5])) >= 48):
                        key = (-rival[0], rival[1]) if mode == "recent" else (abs(age-gap), -rival[0], rival[1])
                        candidates.append((key, rival))
                if candidates:
                    triples.append((own, target, min(candidates, key=lambda x: x[0])[1]))
        print(mode, "pairs", pairs, "constructed", len(triples))
        for threshold in (.7, .85):
            if mode == "age" and threshold == .85:
                continue
            scored = [(o, t, r) for o, t, r in triples if min(o[6], t[6], r[6]) >= threshold]
            if not scored:
                print(threshold, "scored 0")
                continue
            errors = np.array([[abs(o[3]-t[3]), abs(r[3]-t[3])] for o, t, r in scored])
            hits = errors <= 48
            mins = np.array([t[2] for o, t, r in scored])
            qualified = [m for m in range(1, 21) if (mins == m).sum() >= 10]
            rates = [hits[mins == m].mean(axis=0) for m in qualified]
            print(threshold, "scored", len(scored), "hits", hits.sum(axis=0).tolist(),
                  "pooled rates", np.round(hits.mean(axis=0), 6),
                  "median errors", np.round(np.median(errors, axis=0)/48, 5),
                  "qualified", len(qualified), "equal-minute rates",
                  np.round(np.mean(rates, axis=0), 6) if rates else None)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("reader", type=Path)
    p.add_argument("cache", type=Path)
    args = p.parse_args()
    verify(args.reader, args.cache)

