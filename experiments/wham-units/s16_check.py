from pathlib import Path
import csv, json, math, sys

P = Path(__file__).resolve().parent
ARMS = {'S13': ('H', 'D'), 'S14': ('U', 'V', 'H', 'HL', 'D', 'DL', 'P'), 'S15': ('U', 'V', 'H', 'HL', 'D', 'DL', 'P')}
SUFFIX = ('', '_B', '_early')

def check(ok, message):
    if not ok:
        raise ValueError(message)

def read_table(n):
    with (P / f's{n}-table.csv').open(newline='', encoding='utf-8-sig') as f:
        rows = list(csv.DictReader(f))
    result = {}
    for row in rows:
        key = (int(row['draw']), row['arm'], row['case'])
        check(key not in result, 'duplicate input row')
        result[key] = row
    return result

def val(row, field):
    try:
        x = float(row[field])
    except (ValueError, TypeError):
        return None
    return x if math.isfinite(x) else None

def flag(row, field):
    check(row[field] in ('0', '1'), 'invalid binary input')
    return row[field] == '1'

def main():
    tables = {n: read_table(n) for n in (13, 14, 15)}
    ledgers = {n: json.loads((P / f's{n}-ledger.json').read_text(encoding='utf-8-sig')) for n in (13, 14, 15)}
    expected = {}
    cases8 = ('binary', 'phase', 'saturated', 'shuffle', 'binary_B', 'phase_B', 'binary_early', 'phase_early')
    for study, arms in ARMS.items():
        n = int(study[1:]); t = tables[n]
        for arm in arms:
            for draw in (range(24) if n == 13 else range(19, 43)):
                sig, strong = [], []
                def row(a, c):
                    return t[(draw, a, c)]
                def tracking(c):
                    r, base = val(row(arm, c), 'r'), val(row({'H':'HL', 'D':'DL'}[arm], c), 'r')
                    return r is not None and base is not None and r >= .50 and r - base >= .20
                for suffix in SUFFIX:
                    if n == 13:
                        c = 'binary' + suffix
                        sig.append(tracking(c))
                        strong.append(flag(row(arm, c), 'recovery'))
                    elif n == 14:
                        sharp, broad = row(arm, 'sharp' + suffix), row(arm, 'broad' + suffix)
                        auc, f1 = val(sharp, 'auc'), val(sharp, 'f1')
                        sig.append(auc is not None and auc >= .80)
                        strong.append(f1 is not None and f1 >= .80 and not broad['picks'].strip())
                    else:
                        forward, reverse = row(arm, 'forward' + suffix), row(arm, 'reverse' + suffix)
                        fs, rs = val(forward, 'score'), val(reverse, 'score')
                        sig.append(fs is not None and rs is not None and fs > rs)
                        strong.append(flag(forward, 'localized') and not flag(reverse, 'called'))
                expected[(study, draw, arm)] = (''.join(str(int(x)) for x in sig), ''.join(str(int(x)) for x in strong), str(int(all(tracking(c) for c in cases8))) if n == 13 else '')
    with (P / 's16-draws.csv').open(newline='', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        check(reader.fieldnames == ['study', 'draw', 'arm', 'signal', 'strong', 'eight'], 'CSV columns differ')
        seen = {}
        for r in reader:
            key = (r['study'], int(r['draw']), r['arm'])
            check(key not in seen, 'duplicate output row')
            seen[key] = (r['signal'], r['strong'], r['eight'])
    check(seen == expected, 'draw-level mismatch')
    summary = json.loads((P / 's16-summary.json').read_text(encoding='utf-8-sig'))
    for study, arms in ARMS.items():
        n = int(study[1:]); draws = range(24) if n == 13 else range(19, 43)
        for arm in arms:
            for idx, name in enumerate(('signal', 'strong')):
                masks = [expected[(study, d, arm)][idx] for d in draws]
                counts = [sum(m[i] == '1' for m in masks) for i in range(3)] + [sum(m == '111' for m in masks), sum('1' in m for m in masks)]
                check(summary['counts'][study][arm][name] == counts, 'summary count mismatch')
                for i, suffix in enumerate(SUFFIX):
                    if n == 13:
                        ledger_count = ledgers[n]['tracking'][arm]['stats']['binary' + suffix][-1] if idx == 0 else ledgers[n]['levels'][arm]['views']['binary' + suffix][0]
                    elif n == 14:
                        ledger_count = ledgers[n]['summary'][arm]['views']['sharp' + suffix]['high' if idx == 0 else 'joint']
                    else:
                        ledger_count = ledgers[n]['summary'][arm]['ranked' if idx == 0 else 'joint']['forward' + suffix]
                    check(counts[i] == ledger_count, 'ledger count mismatch')
            if n == 13:
                check(summary['counts'][study][arm]['eight'] == sum(expected[(study, d, arm)][2] == '1' for d in draws), 'eight count mismatch')
        for other in (('D',) if n == 13 else ('D', 'HL', 'U')):
            for idx, name in enumerate(('signal', 'strong')):
                pairs = [(expected[(study, d, 'H')][idx] == '111', expected[(study, d, other)][idx] == '111') for d in draws]
                counts = [sum(a and b for a, b in pairs), sum(a and not b for a, b in pairs), sum(not a and b for a, b in pairs), sum(not a and not b for a, b in pairs)]
                check(summary['paired'][study][other][name] == counts, 'paired count mismatch')
    print('PASS: S16 audit reconciled.')

if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
        print(f'FAIL: {exc}', file=sys.stderr)
        sys.exit(1)
