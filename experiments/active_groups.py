"""AV-05/06. Simultaneous fit by number of recently active C labels."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import runpy
import sys

base = Path(__file__).resolve().parent
stage = sys.argv[1]
sys.argv[1] = 'verify'
with redirect_stdout(StringIO()):
    av = runpy.run_path(str(base / 'active_voices.py'))
sys.path.insert(0,str(base))
from av_lp import _vertices, solve

study, group, collect = av['study'], av['group'], av['collect']
geo, totals = av['geo'], av['totals']


def solve_group(pop, optional=True, add=.001, check=False):
    assert pop
    option = 'optional_both' if optional else 'full'
    polygons, all_vertices = [], []
    for s in pop:
        rates = []
        for dt,v in s.parts:
            assert dt > 0
            w, low, high = av['limits'](v,option,add)
            rates.extend([(w,low),(w,high)])
        assert any(w+c > 0 for w,c in rates)
        polygons.append(geo['varying'](rates))
        if check:
            alt = set()
            for w,c in rates:
                if w+c:
                    alt.update(_vertices(w,c))
            if max(w for w,c in rates) and max(c for w,c in rates):
                alt.add((1.,1.))
            all_vertices.append(sorted(alt))
    lo,hi = totals(pop)
    score = geo['separation'](polygons,lo,hi)
    if check:
        solve(all_vertices,lo,hi,score[0])
    return score


def groups(pop):
    one = [s for s in pop if s.n == 1]
    many = [s for s in pop if s.n > 1]
    assert len(pop) == len(one)+len(many)
    return pop,one,many


def cancellation(g):
    return g[0] <= 1e-5 and max(g[1:]) > 5


def inspect():
    print('AV-05 scores by current C-label count (all / one / several)')
    for joined in (1,0):
        parts = groups(group(av['rows'],joined))
        print('joined' if joined else 'plain')
        for pop in parts:
            print('  n, dates, W C, W C upper',len(pop),len({s.day for s in pop}),*totals(pop))
        for optional,add in [(True,.001),(False,.001),(True,0.),(False,0.)]:
            result = [solve_group(r,optional,add,True) for r in parts]
            vals = [q[0] for q in result]
            print('  optional',int(optional),'add',add,'gaps',
                  *(f'{x:.7f}' for x in vals),'cancellation',cancellation(vals))
            for name,q in zip(['all','one','many'],result):
                if q[0]>1e-5:
                    print('   ',name,'normal, support, box maximum',*(f'{x:.7f}' for x in q[5:9]))
    print('all-piece LP matched 24 comparisons within 1e-5')


if stage in ('strata','all'):
    inspect()

def stress():
    print('AV-06 joined, within-slot, +.001/s, optional older C and newcomer')
    print('name, n all one many, gaps all one many, cancellation')

    def show(name, rows):
        parts = groups(rows)
        if not all(parts):
            print(name,*(len(r) for r in parts),'no fit for empty strata')
            return
        val = [solve_group(r)[0] for r in parts]
        print(name,*(len(r) for r in parts),*(f'{x:.6f}' for x in val),cancellation(val))

    for day in study.dates:
        show('drop-'+day,group(collect(omit=day)))
    show('positive-W',[s for s in av['j'] if s.total[0] > 0])
    show('one-second',group(collect(width=1)))
    end,keep = {},set()
    for k in sorted(study.all,key=lambda k:(k.date,k.tag,k.rec,k.t,k.line)):
        key = (k.date,k.tag,k.rec)
        if key not in end or k.t+1 > end[key]:
            keep.add(id(k))
            end[key] = k.t+16
    sparse = [s for s,k in zip(av['rows'],study.cases,strict=True) if id(k) in keep]
    print('reserved all / resolved',len(keep),len(sparse))
    show('reserved',group(sparse))


if stage in ('sensitivity','all'):
    stress()
assert stage in ('strata','sensitivity','all')
