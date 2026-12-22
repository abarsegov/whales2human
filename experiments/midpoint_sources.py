"""Independent source-row checks for midpoint transfer scores."""

import csv
from decimal import Decimal
from pathlib import Path

import xlrd


def _micro(value):
    return round(Decimal(str(value)) * 1_000_000)


def _fail(locator, message):
    raise ValueError(f"{locator}: {message}")


def _source_times(values, count, locator):
    if count < 0:
        _fail(locator, "negative click count")
    if count == 0:
        return ()
    if len(values) < count:
        _fail(locator, "missing click timestamps")
    times = []
    for value in values[:count]:
        if value == "":
            _fail(locator, "empty timestamp in claimed prefix")
        timestamp = _micro(value)
        if times and timestamp <= times[-1]:
            _fail(locator, "non-increasing timestamp in claimed prefix")
        times.append(timestamp)
    return tuple(times)


def _check_call(call, locator, role, times):
    if call.role != role:
        _fail(locator, f"role mismatch ({call.role!r} != {role!r})")
    actual = tuple(call.clicks)
    if len(actual) != len(times):
        _fail(locator, f"prefix length mismatch ({len(actual)} != {len(times)})")
    for number, (got, expected) in enumerate(zip(actual, times), 1):
        if abs(got - expected) > 1:
            _fail(locator, f"timestamp {number} differs by more than 1 us")
    gaps = tuple(y - x for x, y in zip(times, times[1:]))
    if len(call.gaps) != len(gaps):
        _fail(locator, "gap count mismatch")
    for number, (got, expected) in enumerate(zip(call.gaps, gaps), 1):
        if abs(got - expected) > 1:
            _fail(locator, f"gap {number} differs by more than 1 us")


def _s19a(scores, roles):
    wanted = {}
    for score in scores:
        for call in (score.b, score.a):
            if call is None or call.row in wanted:
                continue
            row_text = str(call.row)
            if not row_text.startswith("S19A-"):
                continue
            suffix = row_text.removeprefix("S19A-")
            try:
                line = int(suffix)
            except (TypeError, ValueError):
                _fail(row_text, "malformed S19A row suffix")
            if line < 2:
                _fail(row_text, "invalid CSV row number")
            wanted[row_text] = (call, line)

    if not wanted:
        return 0
    with roles.open(encoding="utf-8-sig", newline="") as stream:
        rows = {number: row for number, row in enumerate(csv.DictReader(stream), 2)}
    for locator, (call, line) in wanted.items():
        if line not in rows:
            _fail(locator, "CSV row not found")
        row = rows[line]
        tag = row.get("Tag", "")
        rec = row.get("REC", "")
        if not tag or not rec or not rec.startswith(tag):
            _fail(locator, "Tag/REC mismatch")
        if call.rec != rec:
            _fail(locator, "REC mismatch")
        try:
            whale = int(float(row.get("Whale", ""))) if row.get("Whale", "").strip() else 0
            focal_text = row.get("Focal", "").strip()
            focal = float(focal_text) if focal_text else None
            count = int(row["nClicks"])
        except (KeyError, TypeError, ValueError) as error:
            _fail(locator, f"malformed role or count: {error}")
        # Preserve the local Whale category only when Focal agrees with it.
        role = whale
        if role <= 0 or focal is None or focal != int(role == 1):
            role = 0
        onset = row.get("TsTo", "").strip()
        if count and not onset:
            _fail(locator, "missing onset")
        times = _source_times(
            [onset] if count and onset else [], 1 if count else 0, locator
        )
        for index in range(1, min(count, 41)):
            value = row.get(f"ICI{index}", "") or "0"
            gap = _micro(value)
            if gap <= 0 or not times:
                break
            times = times + (times[-1] + gap,)
        if len(times) < count and len(times) != len(call.clicks):
            _fail(locator, "different positive prefix length")
        _check_call(call, locator, role, times)
    return len(wanted)


def _s04(scores, root):
    wanted = {}
    for score in scores:
        for call in (score.b, score.a):
            if call is None or call.row in wanted:
                continue
            locator = str(call.row)
            if locator.startswith("S19A-"):
                continue
            if "-" not in locator:
                _fail(locator, "malformed S04 locator")
            rec, suffix = locator.rsplit("-", 1)
            try:
                line = int(suffix)
            except ValueError:
                _fail(locator, "malformed S04 row suffix")
            if not rec or line < 2:
                _fail(locator, "invalid S04 locator")
            wanted[locator] = (call, rec, line)
    for locator, (call, rec, line) in wanted.items():
        path = Path(root) / "S04" / f"{rec}.xls"
        if not path.is_file():
            _fail(locator, f"worksheet not found: {path}")
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        index = line - 1
        if index >= sheet.nrows:
            _fail(locator, "worksheet row not found")
        values = sheet.row_values(index)
        try:
            count = int(values[0])
            flag = values[1]
        except (IndexError, TypeError, ValueError) as error:
            _fail(locator, f"malformed count or role: {error}")
        role = {1: 1, 0: 2}.get(flag, 0)
        if call.rec != rec:
            _fail(locator, "worksheet identity mismatch")
        prefix = []
        for value in values[4:4+count]:
            if value == "" or (prefix and _micro(value) <= _micro(prefix[-1])):
                break
            prefix.append(value)
        times = _source_times(prefix, len(prefix), locator)
        _check_call(call, locator, role, times)
    return len(wanted)


def verify_sources(scores, roles, root):
    """Verify every distinct scored source row and return S19A/S04 counts."""
    scores = list(scores)
    assert all(g.b.role == 1 and g.a.role > 1 for g in scores)
    return _s19a(scores, Path(roles)), _s04(scores, Path(root))
