"""NL. Compare audit exports on four already used Norwegian tags."""
from collections import Counter, defaultdict
from datetime import datetime, timezone
import gzip
import hashlib
import contextlib
import io
from math import isfinite
from pathlib import Path
import runpy
import struct
import sys

import numpy as np

ARCHIVE = '22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9'
FRAME = 'ec8ca1a8694499f1774fea1157c35da7d5da3fee1d73f2852486fbf3e4b2ce6f'
SCORE = '24eefc2e1c067d40fa493fb3d243076550a31cfaa8f4a073bc0d8978a7b8db3d'
PC = ["5b9f7ba7660bc1b83f9bf1333ce048f5a56370eb3a91d8dbf413b1eb211cc22a","b9b8e0986f01e9bd66dd9eb6882f07ae662634ee587d6b103f4574be27ca63ca"]
TAGS = ('182a', '182b', '186a', '186b')
N = 53567
BASE = 527381899


def raw_block(path):
    with path.open('rb') as f:
        digest = hashlib.file_digest(f, 'sha256').hexdigest()
    with gzip.open(path) as f:
        if digest == ARCHIVE:
            f.seek(BASE)
        data = f.read(534988661-BASE+1024)
        assert hashlib.sha256(data).hexdigest() == FRAME
        return data


def texts(data, pos, n):
    out = []
    for _ in range(n):
        code, size = struct.unpack_from('>Ii', data, pos)
        assert code & 255 == 9 and -1 <= size < 65536
        pos += 8
        out.append(data[pos:pos+size].decode('ascii') if size >= 0 else '')
        pos += max(size, 0)
    return out


def read_frame(path):
    # T-2648 offsets and T-3375 header discovery, original XDR bytes only.
    data = raw_block(path)
    assert struct.unpack_from('>II', data) == (0x313, 17)
    fields = texts(data, 534988669-BASE, 17)
    assert fields[:5] == ['ind', 'sfromtot', 'GMTtime', 'duration', 'label']
    levels = data.index(struct.pack('>II', 16, 44), 16+4*N, 527596981-BASE)
    tags = texts(data, levels+8, 44)
    assert len(set(tags)) == 44 and all('sw17_'+t in tags for t in TAGS)
    def vector(addr, dtype):
        assert struct.unpack_from('>I', data, addr-BASE+4)[0] == N
        return np.frombuffer(data, dtype, N, addr-BASE+8)
    ids = vector(527381907, '>i4')
    starts, utc, durations = (vector(addr, '>f8') for addr in (527596981, 528025525, 528454145))
    labels = texts(data, 528882689-BASE+8, N)
    assert np.all((ids >= 1) & (ids <= 44))
    out = defaultdict(list)
    for k, j in enumerate(ids):
        name = tags[j-1]
        if name.startswith('sw17_') and name[5:] in TAGS:
            out[name[5:]].append((labels[k], float(starts[k]), float(durations[k]), float(utc[k])))
    return data, out


def original(script, source):
    assert hashlib.sha256(script.read_text('utf-8').strip().encode()).hexdigest() == SCORE
    p = runpy.run_path(str(script))
    return p, p['read'](source)


def ms(x):
    return round(x*1000)


def inventory(tags, p, frame):
    index = {}
    print('NL-01 tag raw other empty duplicate S299R S2648R common only_S299R only_S2648R offset_s spread_us')
    for tag in TAGS:
        a = p['ORIGIN'][tag]
        start = datetime(2017, 7, 1 if tag[:3] == '182' else 5, tzinfo=timezone.utc).timestamp()+a
        rows = frame[tag]
        rc = [(label, s, d, u) for label, s, d, u in rows if label in ('RC', 'BUZZ')]
        assert all(isfinite(s) and s >= 0 and isfinite(d) and d >= 0 and isfinite(u) for _, s, d, u in rc)
        offsets = [u-s-start for label, s, d, u in rc]
        kept = [(label, s, d) for label, s, d, u in rc if ms(d) > 0]
        keys = {}
        for label, s, d in kept:
            k = (label, ms(s), ms(d))
            if k in keys:
                assert abs(keys[k][0]-s) < 1e-6 and abs(keys[k][1]-d) < 1e-6
            keys[k] = s, d
        index[tag] = keys
        old = {key(m, a) for m in tags[tag]}
        assert len(old) == len(tags[tag])
        print(tag, len(rows), len(rows)-len(rc), len(rc)-len(kept), len(kept)-len(keys),
              len(old), len(keys), len(old & keys.keys()), len(old-keys.keys()), len(keys.keys()-old),
              '%.6f %.3f' % (np.median(offsets), np.ptp(offsets)*1.e6))
        print('other labels', sorted(Counter(z[0] for z in rows if z[0] not in ('BUZZ', 'RC')).items()))
    return index


def key(m, origin):
    return ('BUZZ' if m.buzz else 'RC', m.start-origin*1000, m.end-m.start)

def linked(index, tag, expected, tolerant):
    if not tolerant:
        return expected if expected in index[tag] else None
    nearby = [k for k in index[tag] if k[0] == expected[0] and abs(k[1]-expected[1]) <= 100]
    return nearby[0] if len(nearby) == 1 else None


def next_key(rows, trigger):
    _, start, duration = trigger
    later = [k for k in rows if k[1] > start]
    if sum(k[1] == start for k in rows) > 1:
        return 'trigger_tie'
    if any(k[1] < start < k[1]+k[2] for k in rows):
        return 'trigger_overlap'
    if not later:
        return 'end'
    first = min(k[1] for k in later)
    q = [k for k in later if k[1] == first]
    if len(q) != 1:
        return 'next_tie'
    if first < start+duration:
        return 'next_overlap'
    return q[0]


def issues(p, tags):
    cases = [c for day in p['WINDOW'] for c in p['select'](tags, day, 0)]
    assert len({c.x.b.key for c in cases}) == len(cases) == 400
    return cases


def audit(p, cases, frame, index, tolerant=False):
    out = defaultdict(Counter)
    others = defaultdict(Counter)
    touched = Counter()
    changes = Counter()
    for c in cases:
        tag = c.tag
        a = p['ORIGIN'][tag]
        expect = key(c.target, a)
        group = 'buzz' if c.target.buzz else 'graded' if c.y is not None else 'weak'
        ctr = out[group]
        ctr['n'] += 1
        orig = key(c.x.b, a)
        gap0 = expect[1]-orig[1]-orig[2]
        ctr['old_zero'] += int(gap0 == 0)
        trigger = linked(index, tag, orig, tolerant)
        if not trigger:
            ctr['not_unique'] += 1
            changes[tag, 'no_trigger'] += 1
            continue
        q = next_key(index[tag], trigger)
        if isinstance(q, str):
            ctr[q] += 1
            changes[tag, q] += 1
            continue
        ctr['identified'] += 1
        if q != expect:
            changes[tag, 'new_next'] += 1
            ctr['key_changed'] += 1
        ctr['label_changed'] += int(q[0] != expect[0])
        gap = q[1]-trigger[1]-trigger[2]
        ctr['gap_changed'] += int(gap != gap0)
        ctr['current_zero'] += int(gap == 0)
        ctr['same_zero_RC'] += int(gap0 == gap == 0 and q[0] == 'RC')
        u, d = index[tag][trigger]
        v = index[tag][q][0]
        ctr['raw_zero_RC_retained'] += int(gap0 == 0 and abs(v-u-d) <= 1.e-6 and q[0] == 'RC')
        ctr['raw_diff_gt_1us'] += int(abs(v-u-d-gap/1000) > 1.e-6)
        marks = Counter(lab for lab, start, _, _ in frame[tag] if lab not in ('RC', 'BUZZ')
                        and trigger[1]+trigger[2] <= ms(start) <= q[1])
        if marks:
            touched[group] += 1
            others[group].update(marks)
    assert [(out[k]['n'], out[k]['old_zero']) for k in ('graded', 'weak')] == [(227, 83), (169, 155)]
    assert out['buzz']['n'] == 4
    print('NL-03 nearby' if tolerant else 'NL-02 exact', 'changes', sorted(changes.items()))
    for k in ('graded', 'weak', 'buzz'):
        print(k, ' '.join('%s=%d' % z for z in sorted(out[k].items())))
        if not tolerant:
            print('other labels in', touched[k], 'issues', sorted(others[k].items()))

def verify(data, frame, cases, p, index):
    from norway_labels_check import decode
    second = decode(data)
    assert second == frame
    n = 0
    for c in cases:
        values = {(lab, s, d) for lab, s, d, _ in second[c.tag]
                  if lab in ('BUZZ', 'RC') and ms(d) > 0}
        a = p['ORIGIN'][c.tag]
        ks = sorted(values, key=lambda z: z[1])
        onset = (c.x.b.start-a*1000)/1000
        hits = [i for i, (lab, s, dur) in enumerate(ks) if lab == 'BUZZ' and abs(s-onset) <= 1.e-6]
        assert len(hits) == 1
        i = hits[0]
        assert i+1 < len(ks)
        lab, s, d = ks[i+1]
        assert (lab, ms(s), ms(d)) == key(c.target, a)
        assert abs(s-ks[i][1]-ks[i][2]-(c.target.start-c.x.b.end)/1000) < 1e-6
        n += 1
    print('independent decode', sum(map(len, second.values())), 'raw next matches', n)


def pursuit(pcdir, tags, p, index):
    for name, code in zip(['pursuit_clock.py', 'pursuit_clock_check.py'], PC):
        assert hashlib.sha256((pcdir/name).read_text('utf-8').strip().encode()).hexdigest() == code
    sys.path.insert(0, str(pcdir.resolve()))
    pc = runpy.run_path(str(pcdir/'pursuit_clock.py'))
    with contextlib.redirect_stdout(io.StringIO()):
        samples = pc['select'](tags, p['WINDOW'])
    lookup = {m.key: (tag, key(m, p['ORIGIN'][tag])) for tag, stream in tags.items() for m in stream}
    assert len(lookup) == sum(map(len, tags.values()))
    assert sum(map(len, samples.values())) == 385
    for alt in (False, True):
        for day, cases in samples.items():
            tally = Counter()
            for c in cases:
                tag, expected = lookup[c.key]
                hit = linked(index, tag, expected, alt)
                links = [linked(index, *lookup[j], alt) for j in c.ids]
                tally['triggers'] += int(hit is not None)
                tally['RC_found'] += sum(v is not None for v in links)
                tally['all_five'] += int(hit is not None and all(links))
                if hit is None:
                    continue
                delta = hit[2]-1000
                tally['survival_lost'] += int(delta <= 0)
                tally['duration_changed'] += int(hit[2] != expected[2])
                tally['target_changed'] += int(min(15000, delta) != min(15000, expected[2]-1000))
            print('pursuit', 'nearby' if alt else 'exact', day, len(cases), dict(tally))

    return samples

def extra_windows(p, tags, index, cases, pc):
    # Post-score coverage only. The extra labels have no S299R quality data.
    print('NL-04 additional intervals. Counts are unique extra keys, never new subjects.')
    marks = {m.key: m for stream in tags.values() for m in stream}
    for tag in TAGS:
        origin = p['ORIGIN'][tag]
        lo, hi, _ = (s*1000 for s in p['WINDOW'][tag[:3]])
        old = {key(m, origin) for m in tags[tag]}
        first, last = tags[tag][0].start, tags[tag][-1].end
        rr = [c.x.b.start for c in cases if c.tag[:3] == tag[:3] and c.tag != tag]
        ss = [marks[c.key].start for c in pc[tag[:3]]]
        extras = sorted(index[tag].keys()-old)
        counts = Counter()
        for lab, t, dur in extras:
            start, end = origin*1000+t, origin*1000+t+dur
            counts[lab] += 1
            counts['before' if end <= first else 'after' if start >= last else 'inside'] += 1
            if start >= lo and end < hi:
                counts['joint'] += 1
                counts['lead_400'] += int(any(60000 <= when-end <= 600000 for when in rr))
                counts['lead_385'] += int(any(60000 <= when-end <= 600000 for when in ss))
        print(tag, len(extras), sorted(counts.items()))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions')
    script, table, archive, pc = map(Path, sys.argv[1:])
    p, tags = original(script, table)
    data, frame = read_frame(archive)
    index = inventory(tags, p, frame)
    cases = issues(p, tags)
    audit(p, cases, frame, index)
    audit(p, cases, frame, index, True)
    verify(data, frame, cases, p, index)
    samples = pursuit(pc, tags, p, index)
    extra_windows(p, tags, index, cases, samples)
