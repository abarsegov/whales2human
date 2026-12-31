"""FL119. Frozen sign ablation and influence after the S04 diagnostic."""
from collections import Counter
from dataclasses import replace
from decimal import Decimal as D
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import cdf
import later
import parts
from support import load_inputs


def check_cells(rows,root,clips,bad,s):
    import xlrd
    seen = {(r.rec,r.line):r for r in rows}
    assert len(seen)==len(rows)
    count = Counter()
    for name,calls in clips.items():
        book = xlrd.open_workbook(str(root/'S04'/(name+'.xls')))
        sheet = book.sheet_by_index(0)
        for line in range(2,sheet.nrows+1):
            count['body lines'] += 1
            if (name,line) not in seen:
                count['omitted'] += 1
                continue
            row = seen[name,line]
            cells = sheet.row_values(line-1)
            ts = [D(str(v)) for v in cells[4:] if isinstance(v,float)]
            assert cells[0]==len(ts) and cells[1]==row.focal and ts==row.clicks
            count['checked'] += 1
        for c in s.opportunities([calls],set(),bad):
            if c.y is None:
                continue
            when = D(c.t)
            n = sum(rows[r.line].clicks[0]>=when+D('.6') for r in calls)
            assert n>0
            role = [r for r in calls if r.role==1]
            t2 = min([when+D('.6')]+[v for r in role for v in rows[r.line].clicks if v>when])
            assert float(t2-when)==c.y
            count['scored'] += 1
            if t2<when+D('.6'):
                count['near all other marks'] += any(abs(u-t2)<=D('.001')
                    for r in calls for u in r.times if r.line!=c.b or u!=t2)
    assert count['scored']==12 and count['checked']==len(rows)
    print('cell audit',sorted(count.items()))


def differences(train,items,bounds):
    test = [r for _,_,r in items]
    zero = [replace(r,x=(*r.x[:-1],0.)) for r in test]
    for r,u in zip(test,zero):
        assert cdf.vector(r,'S')[:-1]==cdf.vector(u,'S')[:-1]
        assert cdf.vector(u,'S')[-1]==0.
    fits = {a:parts.predict(train,test,a) for a in 'ABDS'}
    fits['Z'] = parts.predict(train,zero,'S')
    e = fits['S'][0]
    assert all(np.array_equal(v[0],e) for v in fits.values())
    output = []
    for j,(name,ext,r) in enumerate(items):
        ps = {a:v[1][j] for a,v in fits.items()}
        if r.inferred is not None:
            assert np.max(np.abs(ps['Z']-ps['S']))<1e-9
        loss = {a:parts.crps(e,f,r.across) for a,f in ps.items()}
        val = [loss[a]-loss[b] for a,b in ('AB','DS','DZ','ZS')]
        assert abs(val[1]-val[2]-val[3])<1e-9
        if bounds:
            lo,hi = later.limits(e,ps['Z'],ps['S'])
            assert lo-1e-9<=val[3]<=hi+1e-9
            val += [lo,hi]
        output.append((name,ext,r,[float(x)*1000 for x in val]))
    return output


def avg(records):
    return [cdf.aggregate([(r,v[j]) for _,_,r,v in records]) for j in range(len(records[0][3]))]


def show(tag,records):
    if not records:
        print(tag,'empty')
        return
    values = avg(records)
    print(tag,len(records),'cases',len({r.day for _,_,r,_ in records}),'days',
          *('%+.8f'%v for v in values))
    return values


def by_day(tag,records):
    for d in ('140','143'):
        show(tag+' '+d,[v for v in records if v[2].day==d])
    if len({r.day for _,_,r,_ in records})==2:
        return show(tag+' equal',records)


def earlier(train):
    vals = []
    for held in sorted({r.block for r in train}):
        fit = [r for r in train if r.block!=held]
        test = [('',False,r) for r in train if r.block==held]
        vals += differences(fit,test,False)
    show('all',vals)
    show('resolved', [v for v in vals if v[2].inferred is not None])
    u = show('unresolved',[v for v in vals if v[2].inferred is None])
    if len(train)==111:
        assert abs(u[1]-1.52189308)<1e-6
    check = [v for v in parts.collect(train) if v[0].inferred is None]
    assert abs(cdf.aggregate([(r,float(g[1][0])) for r,g,_ in check])-u[1])<1e-6


def main(args):
    if len(args)==6:
        sys.path.insert(0,args[5])
    s,_,_ = load_inputs(args[:3])
    train = cdf.panel(args[:3])
    root = Path(args[3])
    rows = later.sheets(root,Path(args[4]))
    clips,bad = later.convert(s,rows)
    check_cells(rows,root,clips,bad,s)
    origin = later.build(s,clips,bad,True)
    data = np.array([r.x for r in train])
    items,clamped = [],[]
    for name,_,r in origin:
        x = tuple(np.clip(r.x,data.min(0),data.max(0)))
        assert x[2:]==r.x[2:]
        items.append((name,x!=r.x,r))
        clamped.append((name,x!=r.x,replace(r,x=x)))
    assert sum(e for _,e,_ in items)==2
    print('columns ms A-B D-S D-Z Z-S and for May min max of Z-S')
    result = differences(train,items,True)
    means = by_day('original',result)
    assert max(abs(means[0]-.02230316),abs(means[1]+7.13622823))<1e-6
    for label,x in [('within',[v for v in result if not v[1]]),
                    ('outside',[v for v in result if v[1]]),
                    ('clamped',differences(train,clamped,True)),
                    ('resolved',[v for v in result if v[2].inferred is not None]),
                    ('unresolved',[v for v in result if v[2].inferred is None])]:
        by_day(label,x)
    for name in sorted(set(v[0] for v in result)):
        by_day('omit '+name,[v for v in result if v[0]!=name])
    for label in ('140','143','equal'):
        vals = []
        for i in range(len(result)):
            remain = result[:i]+result[i+1:]
            sub = [v for v in remain if label=='equal' or v[2].day==label]
            if len({v[2].day for v in sub})==(2 if label=='equal' else 1):
                vals.append(avg(sub)[:2])
        print('delete one',label,len(vals),'supported out of',len(result),
              'min max A-B then D-S',*('%.8f'%q for z in zip(*vals) for q in (min(z),max(z))))
    print('earlier held groups')
    earlier(train)
    print('earlier excluding 061')
    earlier([r for r in train if r.block!='061'])
    print('original scores, cells and fixed-coefficient decompositions verified')


if __name__=='__main__':
    main(sys.argv[1:])
