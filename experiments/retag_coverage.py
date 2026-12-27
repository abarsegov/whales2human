"""Support for the two-mark participation question with alternative annotations."""
from collections import Counter, defaultdict
from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
import csv
import runpy
import sys

ROOT = Path(__file__).resolve().parent
previous = runpy.run_path(str(ROOT / 'roster_coverage.py'))
P = previous['P']
SHA = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
TOL = 2_000_000


def ticks(v):
    return int(Decimal(v)*10**9)


def integer(v):
    e = Decimal(v)
    assert int(e) == e
    return int(e)


def read(path):
    recs, info, sizes = defaultdict(list), {}, Counter()
    for line, r in P['rows'](path, SHA):
        tag, name = r['Tag'], r['REC']
        assert name[:6] == tag
        d = date(int(r['Date'][-4:]), 1, 1) + timedelta(days=int(tag[2:5])-1)
        n = integer(r['nClicks'])
        gaps = tuple(ticks(r[f'ICI{i}']) for i in range(1, min(41, n)))
        assert n >= 2 and all(v >= 0 for v in gaps)
        clicks = tuple(accumulate(gaps, initial=ticks(r['TsTo'])))
        recs[name].append(P['Mark'](line, integer(r['Whale']), clicks, gaps))
        info[line] = (name, tag, d, integer(r['Bout']), n > 41, 0 in gaps)
        sizes[d, tag] += 1
    assert len(info) == 3933 and sum(x[4] for x in info.values()) == 1
    assert sum(x[5] for x in info.values()) == 14
    selected = {}
    for (d, tag), n in sorted(sizes.items(), key=lambda v: (-v[1], v[0][1])):
        if tag not in ('sw106a', 'sw133b'):
            selected.setdefault(d, tag)
    assert len(set(selected.values())) == len(selected)
    return recs, info, set(selected.values())


def block(d):
    return date(2015, 3, 31) if d == date(2015, 4, 1) else d


def enumerate_rec(recs, info=None, tags=None, unique=False):
    # Keep the complete REC in the parent's collision, order and overlap tests.
    strict = tags is not None
    out, kept = {}, set()
    for name, marks in recs.items():
        if strict and (name[:6] not in tags or any(info[m.line][4] for m in marks)):
            continue
        if unique:
            marks = [replace(m, role=m.line) for m in marks]
        P['DATES'].setdefault(name[:6], 'unused')
        rec = P['Recording'](name, marks, [])
        kept.update(m.line for m in marks)
        rec.scopes = [0]*len(marks)
        if strict:
            last, scope = None, 0
            for i, m in enumerate(rec.marks):
                _, _, _, bout, incomplete, zero = info[m.line]
                current = None if incomplete or zero else bout
                if current != last:
                    scope += 1
                rec.scopes[i] = scope if current is not None else None
                last = current
        for win in rec.windows():
            if win['issue'] != 'issued':
                continue
            key = (win['a'], win['b'])
            assert key not in out
            follow = win['follow']
            outsiders = set(win['roster']) - set(win['anchor_roles'])
            outside = not unique and len(follow) == 2 and bool(outsiders.intersection(follow))
            out[key] = (len(follow), outside, name, tuple(win['follow_lines']))
    return out, kept


def count(out):
    return (len(out), sum(v[0] >= 1 for v in out.values()),
            sum(v[0] == 2 for v in out.values()), sum(v[1] for v in out.values()))


def duplicate_edges(info, selected):
    path = ROOT.parent / 'tools' / 'coda-pairs.csv'
    if not path.exists():
        path = ROOT / 'coda-pairs.csv'   # isolated git archive with first component stripped
    raw = path.read_bytes().replace(b'\r\n', b'\n')
    assert sha256(raw).hexdigest() == '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b'
    pairs = []
    for r in csv.DictReader(raw.decode('utf-8-sig').splitlines()):
        if r['table'] != 'S19A':
            continue
        a, b = int(r['line']), int(r['other_line'])
        assert info[a][1] == r['tag'] and info[b][1] == r['other_tag']
        pairs.append((a, b))
    assert len(pairs) == 461
    return [(a, b) for a, b in pairs if a in selected and b in selected]


def primary(s01, s19):
    previous['original'](s01, s19)
    recs, info, tags = read(s19)
    rows, kept = enumerate_rec(recs, info, tags)
    whole = {i for i, v in info.items() if v[1] in tags}
    pairs = duplicate_edges(info, whole)
    both = {k: v for k, v in rows.items() if v[0] == 2}
    by_block = Counter(block(info[k[0]][2]) for k in both)
    other_dates = {block(info[a][2]) for (a, b), v in both.items() if v[1]} - {date(2015,3,2)}
    linked = {i for edge in pairs for i in edge}
    used = sum(bool(linked.intersection(k)) for k in rows)
    print('selected tags', len(tags), 'blocks', len({block(info[i][2]) for i in whole}),
          'raw rows', len(whole), 'overlong REC rows excluded', len(whole-kept),
          'zero barriers kept', sum(info[i][5] for i in kept))
    print('linked cross-tag pairs among selected rows', len(pairs), 'issued anchors touched', used)
    print('issued first both outsider', *count(rows))
    print('blocks with both', len(by_block), 'counts descending', sorted(by_block.values(), reverse=True),
          'outsider blocks outside 2 March', len(other_dates))
    gate = (len(both) >= 60 and len(by_block) >= 4 and count(rows)[3] >= 15 and bool(other_dates))
    print('necessary support conditions met', gate)
    ref = runpy.run_path(str(ROOT / 'ra_reference.py'))['audit']
    assert ref(s19, 'primary') == {k: v[:2] for k,v in rows.items()}
    print('independent primary key, follow length and outsider checks passed')
    return rows


def previous_data(s01, s19):
    _, _, old = previous['original'](s01, s19)
    recs, _, bad, missing = previous['full'](s01)
    assert not bad and not missing
    out, _ = enumerate_rec(recs)
    assert count(out) == (15, 14, 9, 5)
    assert set(k for k, v in out.items() if v[0] == 2) == set(
        k for k, v in old.items() if v[0] == 2)
    return recs, out


def matches(new, old, info, strict):
    left, right = defaultdict(list), defaultdict(list)
    for name in new.keys() & old.keys():
        for a in new[name]:
            for b in old[name]:
                if abs(a.start-b.start) > TOL:
                    continue
                if strict and (info[a.line][4] or len(a.clicks) != len(b.clicks)
                               or any(abs(x-y) > TOL for x, y in zip(a.clicks, b.clicks))):
                    continue
                left[a.line].append(b.line)
                right[b.line].append(a.line)
    pair = {a: bs[0] for a, bs in left.items() if len(bs) == 1 and len(right[bs[0]]) == 1}
    assert len(set(pair.values())) == len(pair)
    print('S19A rows matched / ambiguous / no candidate', len(pair),
          len(left)-len(pair), len(info)-len(left))
    return pair


def pattern(lines, roles):
    order = {}
    return tuple(order.setdefault(roles[i], len(order)) for i in lines)


def compare(start, pair, former, roles, older):
    anchors = submitted = four = same = resolved = 0
    for key, v in start.items():
        if any(i not in pair for i in key):
            continue
        anchors += 1
        old_key = tuple(pair[i] for i in key)
        submitted += old_key in former
        lines = key + v[3]
        if v[0] != 2 or any(i not in pair for i in lines):
            continue
        four += 1
        mapped = tuple(pair[i] for i in lines)
        same += pattern(lines, roles) == pattern(mapped, older)
        resolved += old_key in former and former[old_key][3] == mapped[2:]
    print('primary anchor rows both mapped / also issued in S01', anchors, submitted)
    print('primary resolved windows, all four mapped / same label pattern / '
          'identical S01 issued and resolved sequence', four, same, resolved)


def crosswalk(s01, s19):
    old, formerly = previous_data(s01, s19)
    recs, info, tags = read(s19)
    issued, _ = enumerate_rec(recs, info, tags)
    roles = lambda rec: {m.line: m.role for marks in rec.values() for m in marks}
    print('exact REC identifiers S19A / S01 / shared', len(recs), len(old), len(recs.keys() & old.keys()))
    print('S01 pooled no cuts issued first both outsider', *count(formerly))
    print('S19A primary issued first both outsider', *count(issued))
    for strict in (True, False):
        print('all clicks within 2 ms' if strict else 'onset alone within 2 ms')
        pair = matches(recs, old, info, strict)
        compare(issued, pair, formerly, roles(recs), roles(old))


def included(small, large):
    for key, v in small.items():
        assert key in large and large[key][3][:v[0]] == v[3]


def limits(s01, s19):
    old, old_numeric = previous_data(s01, s19)
    new, info, tags = read(s19)
    primary_rows, _ = enumerate_rec(new, info, tags)
    truncated, = [i for i, v in info.items() if v[4]]
    names = set(old) | set(new)
    verify = runpy.run_path(str(ROOT / 'ra_reference.py'))['audit']
    for unique in (False, True):
        mode = 'unique' if unique else 'numeric'
        newer, _ = enumerate_rec(new, unique=unique)
        older = enumerate_rec(old, unique=True)[0] if unique else old_numeric
        if unique:
            included(prev, newer)
            included(old_numeric, older)
            assert count(older)[:3] == (86, 76, 45)
        else:
            included(primary_rows, newer)
            prev = newer
        exact = {k: v[:2] for k, v in newer.items()}
        assert verify(s19, mode) == exact
        print(mode, 'all S19A issued / first / both', *count(newer)[:3],
              'outsider', '-' if unique else count(newer)[3])
        a, b = (Counter(v[2] for v in seq.values() if v[0] == 2) for seq in (older, newer))
        # At most one adjacent pair has the incomplete row as its second anchor.
        # Other roles in a window cannot become more eligible by adding later clicks.
        spare = int(not any(j == truncated and v[0] == 2 for (i, j), v in newer.items()))
        if spare:
            b[info[truncated][0]] += 1
        one = sum(max(a[name], b[name]) for name in names)
        all_copies = sum(a.values()) + sum(b.values())
        print('extra allowance for incomplete B', spare)
        print('S01 / S19A with allowance / best intact export per REC / both summed',
              sum(a.values()), sum(b.values()), one, all_copies)
        print('minimum shortfall for one export per REC', max(0, 60-one))
    print('all primary keys retained, second reader matches pooled keys and resolutions')


def group_by_tag(records):
    result = defaultdict(list)
    for name, marks in records.items():
        result[name[:6]].extend(marks)
    return result


def complete_links(current, old, links):
    first = {k+v[3] for k, v in current.items() if v[0] == 2}
    second = {k+v[3] for k, v in old.items() if v[0] == 2}
    matched = {seq: tuple(links[i] for i in seq)
               for seq in first if all(i in links for i in seq)}
    assert len(matched) == len(set(matched.values()))
    repeated = {seq for seq, dst in matched.items() if dst in second}
    # Cross-check from the other release, reversing the fixed row map.
    back = {v: k for k, v in links.items()}
    other = {tuple(back[i] for i in seq) for seq in second if all(i in back for i in seq)}
    assert first.intersection(other) == repeated
    return matched, repeated


def link(s01, s19):
    old, formerly = previous_data(s01, s19)
    recs, info, tags = read(s19)
    rows, _ = enumerate_rec(recs, info, tags)
    older = {m.line: rec for rec, ms in old.items() for m in ms}
    roles = lambda rec: {m.line: m.role for marks in rec.values() for m in marks}
    pooled = {False: (enumerate_rec(recs)[0], formerly),
              True: (enumerate_rec(recs, unique=True)[0], enumerate_rec(old, unique=True)[0])}
    truncated, = [i for i, v in info.items() if v[4]]
    for strict in (True, False):
        print('same tag:', 'all clicks' if strict else 'onset only')
        pair = matches(group_by_tag(recs), group_by_tag(old), info, strict)
        print('linked rows with different REC', sum(info[i][0] != older[j] for i,j in pair.items()))
        compare(rows, pair, formerly, roles(recs), roles(old))
        mapped, duplicate = complete_links(rows, formerly, pair)
        def different(seq):
            return any(info[i][0] != older[pair[i]] for i in seq)
        print('primary windows mapped across REC change / identical window across change',
              sum(map(different, mapped)), sum(map(different, duplicate)))
        for unique, (now, before) in pooled.items():
            mapped, duplicate = complete_links(now, before, pair)
            spare = int(not any(j == truncated and v[0] == 2 for (i,j), v in now.items()))
            raw = count(now)[2] + count(before)[2] + spare
            print('unique' if unique else 'numeric', 'entries with allowance', raw,
                  'linked four-row windows', len(duplicate), 'conditional ceiling', raw-len(duplicate))


if __name__ == '__main__':
    modes = {'primary': primary, 'crosswalk': crosswalk, 'limits': limits, 'link': link}
    if len(sys.argv) != 4 or sys.argv[3] not in modes:
        sys.exit('usage: retag_coverage.py S01.csv S19A.csv primary|crosswalk|limits|link')
    modes[sys.argv[3]](Path(sys.argv[1]), Path(sys.argv[2]))
