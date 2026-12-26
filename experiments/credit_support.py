"""PC-02 and PC-03. Compare pair links, never substitute the other tag's values."""
from functools import partial
from pathlib import Path
import sys

import listener_credits as lc
import identity_turn_audit as it
from native_links import listing,edges,rule

MODES = ['legacy','native','whole','union']


def window_check(paths,lookup):
    calls,pressure = lc.read(*paths)

    def linked(key,tag,whole=False):
        return any(not r.own and (key,r.key) in lookup and (not whole or not lookup[key,r.key])
                   for r in calls[tag])

    old = None
    for option in MODES:
        windows,counts = lc.rebuild(calls,pressure,partial(rule,lookup,option))
        strict = {i for i,r in windows.items() if r.strict}
        first = {i:r.answers()[0] for i,r in windows.items() if r.answers()}
        race = {i for i,b in first.items() if not any(
            u.key not in windows[i].disputed and windows[i].cue.end < u.start <= b.start-windows[i].offset
            for u in windows[i].stream)}
        if old is None:
            assert (len(windows), len(strict), len(set(first)&strict), len(set(first)-strict)) == (160,118,28,17)
            old = windows
            loose = windows.keys()-strict
            print('Legacy 42 loose-only: direct, whole, newly dual',
                  sum(linked(i,windows[i].partner) for i in loose),
                  sum(linked(i,windows[i].partner,True) for i in loose),
                  sum(any(b.own and (i,b.key) in lookup for b in calls[windows[i].partner]) for i in loose))
        print(option, 'double', counts['double'],'kept',len(windows),'out/in',
              len(old.keys()-windows.keys()),len(windows.keys()-old.keys()),
              'no loose row',sum(not r.copies for r in windows.values()))
        for label,bucket in [('strict',strict),('loose-only',windows.keys()-strict)]:
            direct = {i for i in bucket if linked(i,windows[i].partner)}
            print(label, 'N/direct/whole/any B/B first',len(bucket),len(direct),
                  sum(linked(i,windows[i].partner,True) for i in bucket),len(bucket&first.keys()),len(bucket&race))
        unique = {(b.key,windows[i].cue.tag) for i,b in first.items()}
        print('Distinct first B, direct, whole',len(unique),
              sum(linked(k,tag) for k,tag in unique),sum(linked(k,tag,True) for k,tag in unique))


def movement_check(paths,lookup):
    args = it.pins(paths)
    old = None
    for option in MODES:
        rows = it.cohort(*args,'acc',link_rule=partial(rule,lookup,option))
        by_id = {r.id:r for r in rows}
        if old is None:
            assert len(rows)==138 and sum(r.identity for r in rows)==121 and sum(r.match for r in rows)==60
            old = by_id
        assert all(old[i].turn==by_id[i].turn and old[i].identity==by_id[i].identity
                   for i in old.keys()&by_id.keys())
        print(option,'removed/added',len(old.keys()-by_id.keys()),len(by_id.keys()-old.keys()),
              'pooled turns',*[round(sum(r.turn for r in rows if r.identity==flag)/
                                     sum(r.identity==flag for r in rows),4) for flag in [True,False]])
        paired = [r for r in rows if r.match]
        print('linked by class',*[sum(r.identity==flag for r in paired) for flag in [True,False]],
              'mixed episodes all / linked',*[sum(tag=='pooled' for _,tag,_ in it.groups(g))
                                               for g in [rows,paired]])
        for use in [rows,paired]:
            mixed = [(ep,tag,group) for ep,tag,group in it.groups(use)
                     if tag!='pooled' and len({r.identity for r in group})==2]
            print('mixed listener-episodes', 'all' if use is rows else 'linked',len(mixed))
            for ep,tag,group in mixed:
                n,ways,lo,hi = it.extrema((it.tick(r.end),it.tick(r.end+30),r.identity,r.turn) for r in group)
                sizes,diff = it.contrast(group)
                print(ep,tag,*sizes,'gap',round(diff[0],4),'disjoint n/ways/range',n,ways,
                      f'{lo:+.3f} {hi:+.3f}' if n else 'unsupported')


if __name__ == '__main__':
    case,*args = sys.argv[1:]
    paths = list(map(Path,args))
    lookup = edges(listing(paths.pop()))
    {'window':window_check,'turn':movement_check}[case](paths,lookup)
