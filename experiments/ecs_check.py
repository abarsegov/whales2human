"""Independent ECS-01 aggregate catalogue counts; no forecasting code."""
import csv
from bisect import bisect_right
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from pathlib import Path

import xlrd

TAGS = "106a 061b 115b 078a 085a 090a 119a 091a 097a 114a 100a 133a 134a".split()


def _count(rows, cutoff, horizon):
    # A row is (onset, role, recording, second-click elapsed or None).
    starts = sorted(r[0] for r in rows)
    frequencies = Counter(starts)
    wearer = defaultdict(list)
    for t, role, rec, _ in rows:
        if role == 1:
            wearer[rec].append(t)
    for values in wearer.values():
        values.sort()
    result = [0] * 5
    for t, role, rec, second in rows:
        if role != 0 or frequencies[t] != 1:
            continue
        result[0] += 1
        i = bisect_right(starts, t)
        if i < len(starts) and starts[i] <= t + cutoff:
            continue
        result[1] += 1
        early = second is not None and 0 < second <= cutoff
        result[2] += early
        ws = wearer[rec]
        j = bisect_right(ws, t + cutoff)
        target = j < len(ws) and ws[j] <= t + horizon
        result[3] += target
        result[4] += target and early
    return result


def reference(csv_path, may_root):
    rows = defaultdict(list)
    with open(csv_path, encoding="utf-8-sig", newline="") as source:
        for r in csv.DictReader(source):
            tag = r["Tag"][2:]
            if tag not in TAGS:
                continue
            onset = Decimal(r["TsTo"])
            role = {"0.0": 0, "1.0": 1}.get(r["Focal"])
            try:
                second = Decimal(r["ICI1"])
                if not second.is_finite():
                    second = None
            except InvalidOperation:
                second = None
            rows[tag].append((onset, role, r["REC"], second))
    result = {tag: tuple(_count(rows[tag], Decimal("0.2"), Decimal("0.5")))
              for tag in TAGS}
    root = Path(may_root)
    may = defaultdict(list)
    sheets = total = wearing = 0
    manifest = Path(__file__).with_name("inputs.sha256")
    entries = [line.split(maxsplit=1) for line in manifest.read_text().splitlines()
               if "  S04/" in line]
    assert len(entries) == 27
    for digest, name in entries:
        path = root / name
        assert sha256(path.read_bytes()).hexdigest() == digest
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        if set(sheet.col_values(1)[1:]) - {0, 1} or path.stem in ("sw140b_Coda_27", "sw143a_Coda_8"):
            continue
        sheets += 1
        tag = path.stem[2:6]
        for i in range(1, sheet.nrows):
            row = sheet.row_values(i)
            marks = [round(v * 60000) for v in row[4:] if v != ""]
            assert marks
            role = int(row[1])
            total += 1
            wearing += role
            second = marks[1] - marks[0] if len(marks) > 1 else None
            may[tag].append((marks[0], role, path.stem, second))
    assert (sheets, total, wearing) == (17, 399, 228)
    # Ties and vetoes are clip-local: onset coordinates restart in each workbook.
    for tag, values in may.items():
        counts = [0] * 5
        clips = defaultdict(list)
        for row in values:
            clips[row[2]].append(row)
        for clip_rows in clips.values():
            counts = [a + b for a, b in zip(counts, _count(clip_rows, 12000, 30000))]
        result[tag] = tuple(counts)
    return result
