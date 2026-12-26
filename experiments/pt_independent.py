from pathlib import Path
from collections import defaultdict
from math import log2
import sys
import pt_read
from pulse_model import Model


def run(root):
    records = defaultdict(list)
    for stream in pt_read.inventory(root):
        if stream.panel != 'core':
            continue
        points = defaultdict(list)
        for stamp, bit in stream.points:
            points[stamp // 32].append((stamp, bit))
        ticks = set(points)
        complete = stream.frames // (60 * 32)
        active = {k + d for k in ticks for d in range(33) if k + d < complete}
        focal = {stamp // 32 for stamp, bit in stream.points if bit == 1}
        other = {stamp // 32 for stamp, bit in stream.points if bit == 0}
        eligible = ({k + d for k in focal for d in range(1, 13)} &
                    {k + d for k in other for d in range(1, 5)} & active)
        models = [Model('B'), Model('C1')]
        for tick in sorted(active):
            probabilities = [m.probabilities(tick) for m in models]
            if tick in eligible:
                y = int(tick in focal)
                b, c = (p[1] / 4096 for p in probabilities)
                gain = log2((c if y else 1-c) / (b if y else 1-b))
                brier = (b-y)**2 - (c-y)**2
                records[stream.day].append((stream.name, y, gain, brier))
            for m in models:
                m.observe(tick, points.get(tick, []))
    summaries = []
    for day in (20, 23):
        rows = records[day]
        n = len(rows)
        gain = sum(r[2] for r in rows) / n
        brier = sum(r[3] for r in rows) / n
        summaries.append((gain, brier))
        print(f'May {day}: bins={n} positives={sum(r[1] for r in rows)} positive_files={len({r[0] for r in rows if r[1]})} log2_gain_per_bin={gain:.9f} brier_improvement_per_bin={brier:.9f}')
    print(f'Equal-day: log2_gain_per_bin={sum(x[0] for x in summaries)/2:.9f} brier_improvement_per_bin={sum(x[1] for x in summaries)/2:.9f}')


if __name__ == '__main__':
    run(Path(sys.argv[1]))
