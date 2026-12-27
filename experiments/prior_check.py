import csv
from decimal import Decimal, InvalidOperation


D = Decimal
BOUNDS = {
    "sw119a": [(D("697"), D("33363"))],
    "sw078a": [(D("0"), D("35538"))],
    "sw090a": [(D("0"), D("36851"))],
    "sw091a": [(D("0"), D("6432")), (D("6432"), D("31504"))],
}


def number(value):
    try:
        x = D(value.strip())
    except (InvalidOperation, AttributeError, ValueError):
        return None
    return x if x.is_finite() else None


def positive(value):
    x = number(value)
    return x if x is not None and x > 0 and x != D("65535") else None


def predict(csv_path, tag):
    """Return predictions keyed by original CSV line number, for issued queries."""
    bounds = BOUNDS.get(tag, [(D("0"), None)])
    rows = []
    with open(csv_path, newline="", encoding="utf-8-sig") as handle:
        for line, row in enumerate(csv.DictReader(handle), 2):
            if row.get("Tag") != tag:
                continue
            start = number(row.get("TsTo"))
            if start is None:
                continue
            segment = next((i for i, (lo, hi) in enumerate(bounds)
                            if start >= lo and (hi is None or start < hi)), None)
            if segment is None:
                continue
            try:
                count = int(D(row.get("nClicks", "")))
            except (InvalidOperation, ValueError, TypeError, OverflowError):
                count = 0
            clicks = [start]
            for i in range(1, min(max(count - 1, 0), 40) + 1):
                gap = number(row.get(f"ICI{i}"))
                if gap is None or gap <= 0:
                    break
                clicks.append(clicks[-1] + gap)
            rows.append((start, line, segment, row, count, clicks))
    rows.sort(key=lambda item: (item[0], item[1]))

    examples = []
    predictions = {}
    for start, line, segment, row, count, clicks in rows:
        if count < 3 or len(clicks) < 3:
            continue
        if clicks[1] - start < D("0.015") or clicks[2] - clicks[1] < D("0.015"):
            continue
        if any(positive(row.get(f"IPI{i}")) is None for i in range(1, 4)):
            continue
        issue = clicks[2] + D("0.020")
        upper = bounds[segment][1]
        if upper is not None and issue >= upper:
            continue
        if any(other_line != line and other_segment == segment and
               (start <= other_start < issue or
                (other_start < start and any(start <= click < issue for click in other_clicks)))
               for other_start, other_line, other_segment, _, _, other_clicks in rows):
            continue
        prior = [(old_start, old_line, label)
                 for old_start, old_issue, old_line, old_segment, rec, label in examples
                 if old_segment == segment and rec == row.get("REC")
                 and start - D("60") <= old_start and old_issue < start]
        zeros = sum(label == 0 for _, _, label in prior)
        ones = len(prior) - zeros
        if zeros >= 2 and ones >= 2:
            latest = max(prior, key=lambda item: (item[0], item[1]))[2]
            predictions[line] = (latest, int(ones >= zeros))
        focal = row.get("Focal")
        if focal in ("0.0", "1.0"):
            examples.append((start, issue, line, segment, row.get("REC"), int(focal[0])))
    return predictions
