from pathlib import Path
import csv
import math
import statistics

ROOT = Path(__file__).resolve().parent
ARMS = ('H', 'D')
CELLS = ('grid_old', 'grid_new', 'free_old', 'free_new')
VIEWS = ('pos', 'neg', 'difference')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(name, fields):
    with (ROOT / name).open(newline='', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        require(reader.fieldnames is not None and set(fields) <= set(reader.fieldnames), f'{name}: missing columns')
        return list(reader)


def integer(value, label):
    try:
        result = int(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f'{label}: invalid integer {value!r}') from exc
    require(str(result) == value.strip(), f'{label}: invalid integer {value!r}')
    return result


def number(value, label):
    try:
        result = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f'{label}: invalid number {value!r}') from exc
    require(math.isfinite(result), f'{label}: nonfinite number')
    return result


def close(a, b, rel=0.0):
    return math.isclose(a, b, rel_tol=rel, abs_tol=1e-8)


def unique(rows, key_fn, expected, label):
    result = {}
    for row in rows:
        key = key_fn(row)
        require(key in expected, f'{label}: unexpected key {key}')
        require(key not in result, f'{label}: duplicate key {key}')
        result[key] = row
    require(result.keys() == expected, f'{label}: missing keys ({len(expected) - len(result)})')
    return result


def main():
    s17_rows = read('s17-table.csv', ('draw', 'arm', 'geometry', 'carrier', 'view', 'r', 'lag', 'gain', 'hit'))
    expected17 = {(a, d, c, v) for a in ARMS for d in range(24) for c in CELLS for v in VIEWS}
    require(len(s17_rows) == 672 and sum(x['view'] == 'noise' for x in s17_rows) == 96, 'S17 archive')
    s17 = unique([x for x in s17_rows if x['view'] != 'noise'], lambda x: (x['arm'], integer(x['draw'], 's17 draw'), x['geometry'] + '_' + x['carrier'], x['view']), expected17, 's17')
    expected = {(a, s, d, c, v) for a in ARMS for s in range(1, 25) for d in range(24) for c in CELLS for v in VIEWS}
    rows = read('s18-rotations.csv', ('arm', 'shift', 'draw', 'cell', 'view', 'r', 'control', 'gain', 'hit', 'scale'))
    rotations = unique(rows, lambda x: (x['arm'], integer(x['shift'], 'shift'), integer(x['draw'], 'draw'), x['cell'], x['view']), expected, 'rotations')
    parsed = {}
    for key, row in rotations.items():
        r, control, gain, scale = (number(row[k], f'{key} {k}') for k in ('r', 'control', 'gain', 'scale'))
        hit = integer(row['hit'], f'{key} hit')
        require(scale >= 0, f'{key}: negative scale')
        require(close(gain, r - control), f'{key}: gain mismatch')
        require(hit in (0, 1) and hit == int(r >= .50 and gain >= .20), f'{key}: hit mismatch')
        parsed[key] = (control, scale, hit)
        arm, shift, draw, cell, view = key
        prior = s17[(arm, draw, cell, view)]
        prior_r = number(prior['r'], f'{key} s17 r')
        require(close(r, prior_r), f'{key}: changed aligned prediction')
        if shift == 12:
            require(close(control, number(prior['lag'], 'S17 lag')), f'{key}: s17 lag')
            require(close(gain, number(prior['gain'], 'S17 gain')), f'{key}: s17 gain')
            require(hit == integer(prior['hit'], f'{key} s17 hit'), f'{key}: s17 hit mismatch')

    expected_summary = {(a, s) for a in ARMS for s in range(1, 25)}
    summary = unique(read('s18-summary.csv', ('arm', 'shift', *CELLS, 'stable', 'passed', 'median_control', 'median_scale')), lambda x: (x['arm'], integer(x['shift'], 'summary shift')), expected_summary, 'summary')
    for (arm, shift), row in summary.items():
        joint = {(d, c): all(parsed[(arm, shift, d, c, v)][2] for v in VIEWS) for d in range(24) for c in CELLS}
        counts = {c: sum(joint[(d, c)] for d in range(24)) for c in CELLS}
        stable = sum(all(joint[(d, c)] for c in CELLS) for d in range(24))
        for c in CELLS:
            require(integer(row[c], f'{arm} {shift} {c}') == counts[c], f'{arm} {shift}: {c} count mismatch')
        require(integer(row['stable'], 'stable') == stable, f'{arm} {shift}: stable mismatch')
        require(integer(row['passed'], 'passed') == int(all(n >= 20 for n in counts.values()) and stable >= 18), f'{arm} {shift}: passed mismatch')
        diff = [parsed[(arm, shift, d, c, 'difference')] for d in range(24) for c in CELLS]
        require(close(number(row['median_control'], 'median_control'), statistics.median(x[0] for x in diff)), f'{arm} {shift}: median control mismatch')
        require(close(number(row['median_scale'], 'median_scale'), statistics.median(x[1] for x in diff)), f'{arm} {shift}: median scale mismatch')

    expected_parts = {(a, s, d, c) for a in ARMS for s in (0, 12) for d in range(24) for c in CELLS}
    parts = unique(read('s18-parts.csv', ('arm', 'shift', 'draw', 'cell', 'switched', 'smooth', 'randomized', 'full', 'denom')), lambda x: (x['arm'], integer(x['shift'], 'parts shift'), integer(x['draw'], 'parts draw'), x['cell']), expected_parts, 'parts')
    denominators = {}
    for (arm, shift, draw, cell), row in parts.items():
        switched, smooth, randomized, full, denom = (number(row[k], f'parts {k}') for k in ('switched', 'smooth', 'randomized', 'full', 'denom'))
        require(close(switched + smooth + randomized, full, rel=1e-8), f'{arm} {shift} {draw} {cell}: parts sum mismatch')
        require(denom > 0, f'{arm} {shift} {draw} {cell}: nonpositive denominator')
        key = (draw, cell)
        if key in denominators:
            require(denom == denominators[key], f'{key}: denominator mismatch')
        denominators[key] = denom
    print('S18 CSV checks passed.')


if __name__ == '__main__':
    main()
