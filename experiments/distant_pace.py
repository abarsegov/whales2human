"""Check support only. Never construct a target mean or a prediction."""
import csv
import gzip
import hashlib
import sys
from bisect import bisect_left as left, bisect_right as right
from collections import Counter, defaultdict
from datetime import datetime, timezone
from itertools import chain
from pathlib import Path

ROOT = Path(sys.argv[1])
PAIRS = {'canyon2018': 'dep01_s6', 'rest2018': 'dep01_s6',
         'canyon2019': 'dep04_s6', 'slope2019': 'dep04_s7'}
ARRAY = ['gulf-pace/'+kind+'-'+s+suffix for s in PAIRS
         for kind, suffix in [('whales', '.csv'), ('pairs', '.csv'), ('minutes', '.csv.gz')]]
ROCK = ['deep-gulf/trains.csv.gz', 'deep-gulf/development-trains.csv.gz']
DUP = 'ten-km/couples.csv'
DIGEST = 'c8613d94715e0f206cbfe2d0bdf8d677718b07a5081e09926a8c8d98ec969c28'
DAY = 86400


def read(name):
    with (gzip.open if name.endswith('.gz') else open)(ROOT/name, 'rt', newline='') as f:
        yield from csv.DictReader(f)


def stamp(name):
    return int(datetime.strptime(name[:15], '%Y%m%d_%H%M%S').replace(tzinfo=timezone.utc).timestamp())


def cases(site):
    tracks = {}
    times = defaultdict(list)
    friends = defaultdict(set)
    for a in read('gulf-pace/whales-'+site+'.csv'):
        tracks[a['whale']] = int(a['first']), int(a['last'])
    for a in read('gulf-pace/minutes-'+site+'.csv.gz'):
        if float(a['interval']) > .2:
            times[a['whale']].append(int(a['time']))
    for tt in times.values():
        tt.sort()
    for p in read('gulf-pace/pairs-'+site+'.csv'):
        i, j = p['whale'], p['other']
        if (float(p['seconds']) >= 300 and float(p['apart']) >= .04 and
                float(p['repeats']) <= .20 and not (float(p['twin']) > .25) and
                min(len(times[i]), len(times[j])) >= 8):
            friends[i].add(j)
            friends[j].add(i)
    def window(i, a, b):
        v = times[i]
        return v[left(v, a):left(v, b)]
    for i in friends:
        first, last = tracks[i]
        for t in range(first+240, last-900+1, 120):
            own = window(i, t-240, t)
            if len(own) < 5:
                continue
            past = [q for j in friends[i] if len(q := window(j, t-240, t)) >= 5]
            if past and len(window(i, t+780, t+1020)) >= 4:
                # Parent centers are half-open in time. Each window spans 60 s.
                yield (site, i, first//DAY, t, max(own+list(chain.from_iterable(past)))+30-t)


def rock():
    flagged = {r['file'] for r in read(DUP) if r['one'] == '1' and r['table'] in ('canyon2018', 'rest2018')}
    raw, selected = defaultdict(list), defaultdict(dict)
    for f in ROCK:
        for r in read(f):
            rec, tag = r['recorder'], r['file']
            if rec not in PAIRS.values():
                continue
            a = stamp(tag)
            item = a+float(r['start']), a+float(r['end']), (rec, tag)
            assert item[1] >= item[0]
            raw[rec].append(item)
            clicks = int(r['clicks'])
            if clicks >= 25 and float(r['jitter']) <= .045 and .35 < float(r['pace']) < 1.4:
                if tag not in selected[rec] or selected[rec][tag][0] < clicks:
                    selected[rec][tag] = clicks, item
    all_trains = {k: sorted(v) for k, v in raw.items()}
    best = {k: sorted(item for n, item in v.values()) for k, v in selected.items()}
    return flagged, all_trains, best


T0 = stamp('20180522_144000')
START, END = stamp('20180626_000000'), stamp('20180925_000000')


def shift(u):
    return u+45-.64*(u-T0)/DAY


def full(t, a, b, guard):
    return t-240 <= a-guard and b+guard <= t


def possible(t, a, b):
    return a-130 <= t and b+130 >= t-240


def coverage(cuts, trains, mode, flags):
    have = {}
    starts = {k: sorted(a for a, _, _ in rows) for k, rows in trains.items()}
    ends = {k: sorted(b for _, b, _ in rows) for k, rows in trains.items()}
    for cut in cuts:
        site, _, _, t, _ = cut
        rec = PAIRS[site]
        matches = []
        for a, b, key in trains[rec]:
            if mode.startswith('corrected'):
                assert rec == 'dep01_s6'
                if mode == 'corrected_exclude' and key[1] in flags:
                    continue
                ok = START <= a and b < END and full(t, shift(a), shift(b), 8)
            elif mode == 'nominal':
                ok = full(t, a, b, 0)
            elif mode == 'partial':
                ok = possible(t, a, b)
            elif mode == 'hour':
                ok = abs(t-a) <= 3600
            else:
                raise ValueError(mode)
            if ok:
                matches.append(key)
        if mode == 'partial':
            # Independently count starts no later than T+130 minus ends strictly before T-370.
            assert len(matches) == right(starts[rec], t+130)-left(ends[rec], t-370)
        if matches:
            have[cut] = set(matches)
    return have


def summary(title, records):
    times = Counter(c[3]//DAY for c in records)
    dates = sorted(times)
    nruns = int(bool(dates))+sum(b-a > 2 for a, b in zip(dates, dates[1:]))
    by_file = Counter(chain.from_iterable(records.values()))
    nf = max(by_file.values(), default=0)
    nd = max(times.values(), default=0)
    n = len(records)
    gate = n > 0 and len(dates) >= 15 and nruns >= 6 and 2*max(nd, nf) < n
    print(title, n, len({c[:2] for c in records}), len({c[2] for c in records}),
          len({c[3] for c in records}), len(dates), nruns, len(by_file), nd, nf, 'pass' if gate else 'stop')


def main():
    pins = sorted(ARRAY+ROCK+[DUP])
    assert hashlib.sha256(b''.join(hashlib.sha256((ROOT/f).read_bytes()).digest()
                                   for f in pins)).hexdigest() == DIGEST
    all_rows = [c for site in PAIRS for c in cases(site)]
    assert len(set(c[:4] for c in all_rows)) == len(all_rows)
    panel = [c for c in all_rows if c[0] != 'canyon2018']
    control = len(panel), len({c[:2] for c in panel}), len({c[2] for c in panel})
    print('DP-01 test moments tracks start_dates', *control)
    assert control == (527, 149, 19)
    for site in PAIRS:
        sub = [c for c in all_rows if c[0] == site]
        print(site, len(sub), 'past centers with end after T (cases)', sum(c[-1] > 0 for c in sub))
    assert possible(1000, 1130, 1150) and possible(1000, 600, 630)
    assert not possible(1000, 1130.01, 1170) and not possible(1000, 620, 629.99)
    assert full(1000, 768, 992, 8) and not full(1000, 767.99, 992, 8)
    assert not full(1000, 768, 992.01, 8)
    assert abs(shift(T0)-T0-45) < 1e-6 and abs(shift(T0+DAY)-T0-DAY-44.36) < 1e-6
    flagged, raw, best = rock()
    print('DP-02/03/04 cases tracks start_dates unique_UTC_seconds cutoff_dates runs files max_date_cases max_file_cases gate')
    for mode in ('corrected', 'corrected_exclude', 'nominal', 'partial', 'hour'):
        src = raw if mode in ('partial', 'hour') else best
        available = [c for c in all_rows if not mode.startswith('corrected') or c[0].endswith('2018')]
        result = coverage(available, src, mode, flagged)
        summary(mode+'_all', result)
        if not mode.startswith('corrected'):
            summary(mode+'_parent_test', {c: v for c, v in result.items() if c[0] != 'canyon2018'})
        for site in PAIRS:
            if not mode.startswith('corrected') or site.endswith('2018'):
                summary(mode+'_'+site, {c: v for c, v in result.items() if c[0] == site})
    print('Half-open center windows, strict guard and inclusive overlap boundaries checked. Endpoint recount agrees.')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep assertions active')
    main()
