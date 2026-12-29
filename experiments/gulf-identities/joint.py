"""GI29. Supply the unmodified audit.py from the specified revision as argv[1]."""
from collections import defaultdict
from contextlib import redirect_stdout
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from io import StringIO
import json
from math import fsum
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent
PARENT = '306356211a3188409c22d12076e46fc8f8426869c5b67c27d9544fcdc91b667d'


def parent(path):
    if sha256(Path(path).read_bytes().replace(b'\r\n', b'\n')).hexdigest() != PARENT:
        raise ValueError("use audit.py pinned in plan.md")
    spec = spec_from_file_location("parent", path)
    p = module_from_spec(spec)
    spec.loader.exec_module(p)
    p.ROOT = HERE.parent
    p.DATA = p.ROOT / "gulf-pace"
    return p


def inputs(p):
    tracks, files, runs, graph, loose = p.load()
    log = StringIO()
    with redirect_stdout(log):
        p.regress(p.moments(tracks, files, runs, replay=True), tracks)
        rows = [r for r in p.moments(tracks, files, runs)
                if p.colors(r.earlier, graph) >= 2]
        fit = p.regress(rows)
        p.panel(rows, graph, fit, tracks)
    report = log.getvalue()
    for prefix in ("replay 540 137 22 24.2921%", "moments, B, runs 257 64 5",
                   "nearest +30.41%", "worst +7.11%", "cycled +10.50%"):
        assert prefix in report, prefix
    print("parent matched: 540/137/22 then 257/64/5, nearest 30.41%, worst 7.11%, cycled 10.50%")
    return tracks, graph, rows, fit


def data_by_file(rows, tracks, long):
    files = defaultdict(lambda: defaultdict(list))
    for i, r in enumerate(rows):
        if long and not r.long_gap:
            continue
        files[r.b[0], tracks[r.b].file][r.b].append(i)
    assert sum(map(len, files.values())) == (4 if long else 64)
    assert sum(len(ii) for file in files.values() for ii in file.values()) == (9 if long else 257)
    return files


def losses(p, groups, rows, fit, graph):
    base, residual, slope = fit
    options = {}
    for b, ii in sorted(groups.items()):
        ids = sorted(set().union(*(rows[i].earlier for i in ii)))
        options[b] = {}
        for drop in p.histories(ids, graph):
            loss = fsum((float(residual[i]) - float(slope[i]) * rows[i].cue(drop))**2
                        for i in ii) / len(ii)
            options[b][frozenset(drop)] = loss
    return options


def panel(p, info, long, search):
    tracks, graph, rows, fit = info
    out = []
    for (site, name), groups in sorted(data_by_file(rows, tracks, long).items()):
        days = {p.date(rows[i].group) for ii in groups.values() for i in ii}
        assert len(days) == 1
        options = losses(p, groups, rows, fit, graph)
        nodes = set(groups)
        for choices in options.values():
            nodes.update(*choices)
        assert all(k[0] == site and tracks[k].file == name for k in nodes)
        edges = {(a, b) for a in nodes for b in graph[a] if a < b and b in nodes}
        best, classes, upper, visited = search(tuple(sorted(nodes)), edges, options)
        independent = fsum(max(choices.values()) for choices in options.values())
        assert best <= upper <= independent + 1e-12
        base = fsum(fsum(float(fit[0][i])**2 for i in ii) / len(ii)
                    for ii in groups.values())
        witness = sorted(sorted(a[1] for a in group) for group in classes if len(group) > 1)
        out.append(dict(run=days.pop(), site=site, file=name, targets=len(groups),
                        nodes=len(nodes), edges=len(edges), states=visited,
                        base=base, separate=independent, joint=best, upper=upper,
                        classes=witness))
        print(name, len(groups), visited, f"gap {upper - best:.3g}", flush=True)
    return out


def report(data):
    for name, files in data.items():
        def totals(group):
            return [fsum(f[k] for f in group) for k in ('base','separate','joint','upper')]
        def pct(u, b):
            return f"{1-u/b:+.6%}"
        def describe(label, group):
            a, b, c, d = totals(group)
            print(label, sum(f['targets'] for f in group),
                  *(f"{x:.10f}" for x in (a,b,c,d)), pct(b,a), pct(d,a), pct(c,a))
        print(name, "run n base separate joint upper  separate_gain joint_gain_min joint_gain_max")
        days = sorted({f['run'] for f in files})
        for day in days:
            describe(day, [f for f in files if f['run'] == day])
        describe('pooled', files)
        for day in days:
            describe('without-'+day, [f for f in files if f['run'] != day])
        print("files tightened", sum(f['separate']-f['upper'] > 1e-10 for f in files),
              "of", len(files), "states", sum(f['states'] for f in files))
        a,b,c,d = totals(files)
        assert pct(b,a)[:5] == ('-33.8' if name == 'long' else '+7.11')
        assert round(1-b/a,4) == (-.3382 if name == 'long' else .0711)


if __name__ == "__main__":
    p = parent(sys.argv[1])
    info = inputs(p)
    search = runpy.run_path(str(HERE / "partition.py"))["search"]
    data = {key: panel(p, info, key == "long", search) for key in ("all", "long")}
    Path(sys.argv[2]).write_text(json.dumps(data, indent=2, sort_keys=True) + "\n",
                                 encoding="utf-8", newline="\n")
    report(data)
