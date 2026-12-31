"""FL147. Paired gate, estimation and membership changes for all assignments."""
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import labels
import panel
import uniform

ORIGINAL = '000111'


def encode(mask):
    return ''.join(map(str,mask))


def index(rows):
    v = {(r.slot.tag,r.slot.t):r for r in rows}
    assert len(v)==len(rows)
    return v


def calc(v,keys,gate=None):
    counts = Counter(v[k].slot.group for k in keys)
    gain = F(0)
    for k in keys:
        if (v if gate is None else gate)[k].slot.mark:
            x,_,p,q = v[k]
            gain += (q-p)*(2*x.outcome-p-q)/counts[x.group]
    return gain/len(counts),set(counts)


def render(values):
    return ' '.join('%.12f'%float(v) for v in values)


def compare(ref,v,tokens):
    assert labels.summary(ref,v)==list(map(int,tokens[11:17]))
    k = ref.keys()&v.keys()
    base,groups = calc(ref,ref)
    a,aa = calc(ref,k)
    b,bb = calc(ref,k,v)
    c,cc = calc(v,k)
    d,dd = calc(v,v)
    assert aa==bb==cc==dd==groups
    _,g,u = labels.gains(list(v.values()))
    assert g==d
    _,oc,ou = labels.gains([ref[i] for i in k])
    _,vc,vu = labels.gains([v[i] for i in k])
    assert a==oc and c==vc
    assert render([g,u,vc-oc,vu-ou]).split()==tokens[-4:]
    parts = [a-base,b-a,c-b,d-c]
    assert sum(parts)==d-base
    return (base,a,b,c,d),parts


def main(path,table):
    doc = uniform.rows(table)
    base,grids = labels.prepare(path,check_singles=True)
    prev = (Path(__file__).with_name('labels.txt')).read_text(encoding='utf8').splitlines()
    checks = iter([v.split() for v in prev if v.startswith('variant ')])
    fitted = {r:panel.Grid(r) for r in grids}
    for omit in [None,'sw16_130']:
        print('population',omit)
        ref = index(fitted[base].fit(omit))
        g = calc(ref,ref)[0]
        row = next(x for x in doc[31:59] if x[0]==(omit or 'none'))
        assert g>0 and abs(F(row[3])-g)<=uniform.R9
        values = {}
        print('masks, reference ref_shared gate_shared refitted_shared refitted_all, four deltas')
        for roster,masks in grids.items():
            tokens = next(checks)
            assert int(tokens[1])==len(masks)
            assert [len(roster),sum(x.mark for x in roster)]==list(map(int,tokens[3:5]))
            v = index(fitted[roster].fit(omit))
            sequence,parts = compare(ref,v,tokens)
            print('class',','.join(map(encode,masks)),render(sequence),render(parts))
            for mask in masks:
                values[encode(mask)] = sequence
        assert len(values)==64 and values[ORIGINAL]==(g,)*5
        print('nonpositive by stage',*(sum(x<=0 for x in col) for col in zip(*values.values())))
        print('sign switches',*(sum((x[j]>0)!=(x[j+1]>0) for x in values.values()) for j in range(4)))
        for j in range(6):
            one = list(ORIGINAL)
            one[j] = str(1-int(one[j]))
            key = ''.join(one)
            bad = [sum(v[-1]<=0 for k,v in values.items() if k[j]==s) for s in '01']
            print('single',j+1,key,render(values[key]),'nonpositive if absent present',*bad)
        for x in '01':
            for y in '01':
                key = 3*x+3*y
                print('policy',key,render(values[key]))
    assert next(checks,None) is None
    print('all scores, key summaries, contributions and earlier rows verified')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
