"""FL146. Rebuild every assignment of six documented coding choices."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import isfinite
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import panel
import uniform


def prepare(path,check_singles=False):
    tab,sounds = panel.raw(path)
    coda = sounds['label']=='CODA'
    orig = sounds['label_orig']
    loose = np.flatnonzero(coda & np.isin(orig,['clang','trumpet']))
    unsure = np.flatnonzero(coda & (orig=='coda?'))
    print('CODA, other names, uncertain',int(coda.sum()),len(loose),len(unsure))
    assert (coda.sum(),len(loose),len(unsure))==(324,3,3)
    indices = list(loose)+list(unsure)
    base = panel.roster(path,(tab,sounds))

    def direct(mask):
        updated = dict(sounds)
        updated['label'] = sounds['label'].copy()
        updated['label_orig'] = orig.copy()
        for keep,j in zip(mask,indices,strict=True):
            if keep:
                updated['label_orig'][j] = 'coda'
            else:
                updated['label'][j] = '-'
        return panel.roster(path,(tab,updated),reference=False)

    special = []
    for j in indices:
        name = str(sounds['ind'][j])
        ii = np.flatnonzero(tab['Deploy']==name)
        origin = tab['sfromtot'][ii[0]]
        s = sounds['sfromtot'][j]
        u = sounds['duration'][j]
        e = s+u if isfinite(u) else s
        special.append((name,(s-origin)/60,(e-origin)/60))
    none = panel.roster(path,(tab,dict(sounds,label=np.where(
        np.isin(np.arange(len(coda)),indices),'-',sounds['label']))),reference=False)
    assert direct((0,)*6)==none
    assert direct((0,0,0,1,1,1))==base
    # Only minutes on affected tags need reconsideration. Dropping extra
    # marks can never restore a minute excluded by the other marks.
    affected = {}
    for tag,s,e in special:
        if tag not in affected:
            affected[tag] = [x for x in none if x.tag==tag]

    def alternate(mask):
        modifications = {}
        for keep,(tag,s,e) in zip(mask,special,strict=True):
            if not keep:
                continue
            for x in affected[tag]:
                if s<x.t-1 and e>=x.t-32:
                    modifications[x] = None
                elif x.t-1<=s<x.t:
                    prior = modifications.get(x,x)
                    if prior is not None:
                        modifications[x] = x._replace(mark=True,ended=prior.ended or e<x.t)
        return [modifications.get(x,x) for x in none if modifications.get(x,x) is not None]

    assert alternate((0,0,0,1,1,1))==base
    assert alternate((1,)*6)==direct((1,)*6)
    assert alternate((0,)*6)==none
    if check_singles:
        for i in range(6):
            mask = tuple(int((j>=3) != (i==j)) for j in range(6))
            assert alternate(mask)==direct(mask)
        print('initial classes in order',*(str(orig[i]) for i in indices))
        print('all six direct single changes agree')
    grids = {}
    for mask in product((0,1),repeat=6):
        rows = alternate(mask)
        key = tuple(rows)
        grids.setdefault(key,[]).append(mask)
    assert sum(map(len,grids.values()))==64
    return tuple(base),grids


def gains(rows):
    by,(h,g,u) = panel.scores(rows)
    return len(by),h-g,u-g


def summary(base,v):
    common = base.keys()&v.keys()
    assert all(base[k].slot.outcome==v[k].slot.outcome for k in common)
    changed = sum(base[k].slot.mark!=v[k].slot.mark for k in common)
    predictions = lambda r:(r.p,r.q if r.slot.mark else r.p,r.q)
    moved = sum(predictions(base[k])!=predictions(v[k]) for k in common)
    return [len(v),sum(r.slot.mark for r in v.values()),len(v.keys()-common),
            len(base.keys()-common),changed,moved]


def collect(base,grids,table):
    doc = uniform.rows(table)
    model = panel.Grid(base)
    for omit in [None,'sw16_130']:
        ref = {(r.slot.tag,r.slot.t):r for r in model.fit(omit)}
        num,g,u = gains(list(ref.values()))
        row = next(x for x in doc[31:59] if x[0]==(omit or 'none'))
        assert (int(row[1]),int(row[2]))==(len(ref),num)
        assert abs(F(row[3])-g)<=uniform.R9 and abs(F(row[4])-u)<=uniform.R9
        print('population',omit,'reference',len(ref),'%.15f %.15f'%(float(g),float(u)))
        results = []
        for roster,masks in grids.items():
            rows = panel.Grid(roster).fit(omit)
            v = {(r.slot.tag,r.slot.t):r for r in rows}
            assert len(v)==len(rows)
            n,a,b = gains(rows)
            assert n==num
            common = sorted(ref.keys()&v.keys())
            _,c,d = gains([v[i] for i in common])
            _,e,f = gains([ref[i] for i in common])
            measures = summary(ref,v)
            print('variant',len(masks),'eligible',len(roster),sum(m.mark for m in roster),
                  'scored marked added removed reclassified predicted_change',*measures,
                  'gains vs history and always, paired gain shifts',
                  *('%.12f'%float(x) for x in (a,b,c-e,d-f)))
            results.extend([(a,b,v==ref)]*len(masks))
        print('assignments identical scored rows',sum(x[-1] for x in results),
              'nonpositive',sum(min(x[:2])<=0 for x in results))
        for i in (0,1):
            vec = [x[i] for x in results]
            print('range',i,'%.15f %.15f'%(float(min(vec)),float(max(vec))))


def main(path,table):
    base,grids = prepare(path)
    print('distinct rosters',len(grids),'of 64, original assignments',len(grids[base]))
    collect(base,grids,table)
    print('source, full and empty inclusion routes and reference scores checked')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
