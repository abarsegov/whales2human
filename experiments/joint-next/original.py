"""FL150. Raw-prefix contrast using the published 52 lines and both fits."""
from collections import Counter,defaultdict
from contextlib import redirect_stdout
import csv
from decimal import Decimal as D, InvalidOperation
import io
from math import log2
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from joining import blob,load_dataset
from forecast import inputs


def number(x):
    try:
        n = D(x)
    except InvalidOperation:
        return None
    return n if n.is_finite() else None


def adjust(p,role):
    a,b = (1-p,p/2) if role=='C' else ((1-p)/2,p)
    return b/(a+b)


def evaluate(file,cases,latest):
    raw = file.read_bytes().replace(b'\r\n',b'\n')
    assert blob(raw)=='6a6b6949b8d64286f5d809a65a02d55f9987a340'
    groups = defaultdict(dict)
    for v in csv.DictReader(raw.decode().splitlines()):
        line = int(v['opener'])
        g = groups[v['fit']]
        assert line not in g
        g[line] = v
    assert set(groups)=={'other','earlier'}
    keys = None
    for name,records in sorted(groups.items()):
        assert records.keys()==cases.keys()
        out = defaultdict(list)
        diffs = set()
        for line,r in records.items():
            c = cases[line]
            j = 'C' if c['cue']>0 else 'W'
            last = latest[line][1]
            assert (j,last,c['date'])==(r['joiner'],r['recent'],r['day'])
            p,q,t = [float(r[x]) for x in ('clock','order','last')]
            assert abs(q-adjust(p,j))<1e-12 and abs(t-adjust(p,last))<1e-12
            if j!=last:
                diffs.add(line)
            out[c['date']].append(log2(q/t if c['y'] else (1-q)/(1-t)))
        gain = mean(map(mean,out.values()))
        assert round(gain,5)==dict(other=.10538,earlier=.11191)[name]
        assert diffs=={1352,1368}
        print(name,'verified forecasts',len(records),'differ',len(diffs),'J vs L bits %.9f'%gain)
        if keys is not None:
            assert keys==diffs
        keys = diffs
    return sorted(keys)


def main(source,path,file):
    with redirect_stdout(io.StringIO()):
        up,panel,(marks,_,links,shared) = load_dataset((source,path))
        s,first = inputs(up,path)
        study = s.Study(first)
    cases = {c['line']:c for c in panel}
    assert len(cases)==52
    table = {i:r for i,r in enumerate(csv.DictReader(io.StringIO(
        path.read_text(encoding='utf-8-sig'),newline='')),2)}
    recordings = defaultdict(list)
    for i,r in table.items():
        t = number(r['TsTo'])
        f = number(r['Focal'])
        if t is not None and f in (0,1):
            recordings[r['Tag'].strip(),r['REC'].strip()].append((t,i,'W' if f else 'C'))
    latest = {}
    for i,c in cases.items():
        r = table[i]
        issue = D(r['TsTo'])+1
        a = marks[i]
        assert issue==a.time+1
        t,l,role = max(x for x in recordings[a.tag,a.rec] if x[0]<=issue)
        assert t>=marks[c['joiner_line']].time
        latest[i] = l,role
    diff = evaluate(file,cases,latest)
    ledger = {k.line:k for k in study.pairs}
    counts = Counter()
    for i in diff:
        c = cases[i]
        k = ledger[i]
        l = latest[i][0]
        a,b,last,nxt = [marks[x] for x in (i,c['joiner_line'],l,c['reference_next'])]
        assert (k.next.line,k.pair[1].line)==(nxt.line,b.line)
        now = a.time+1
        recent = max((x for x in k.home.codas if x.t<=now),key=lambda x:(x.t,x.line))
        assert recent.line==l and a.focal==last.focal==0 and b.focal==1
        def known(x):
            return bool(a.bout and a.bout==x.bout and a.rec==x.rec and
                        x.focal is not None and x.role is not None)
        same = ('unknown' if not all(map(known,(a,b,last))) else
                'opener' if a.role==last.role else 'distinct')
        nextrole = ('unknown' if same=='unknown' or not known(nxt) else 'joiner' if nxt.focal else
                    'opener' if nxt.role==a.role else 'latest' if nxt.role==last.role else 'other')
        for x in (a,b,last,nxt):
            assert number(table[x.line]['Whale'])==x.role
            assert number(table[x.line]['TsTo'])==x.time
        series = k.pair[0].clicks
        assert series[-1]==a.time+sum(a.gaps)
        overlap = (int(max(v for v in series if v<=now)>=last.time),int(series[-1]>=last.time))
        anchor = marks[c['alternate']]
        def link(x):
            z = up.counterpart(x,anchor.tag,links)
            if not z or up.counterpart(z,x.tag,links)!=x:
                return (0,0,0)
            sound = bool(z.rec==anchor.rec and z.bout and z.bout==anchor.bout
                         and up.sound_credit(x,shared) and up.sound_credit(z,shared))
            return (1,int(sound),int(sound and {x.focal,z.focal}=={0,1}))
        pairs = link(a),link(last)
        counts[same,nextrole,overlap,pairs] += 1
    print('latest vs opener, next label, overlap by issue/full, links opener/latest (reciprocal screened complementary)')
    for key,n in sorted(counts.items()):
        print(n,*key)
    print('raw prefixes, classes, odds, dated gains and deduplicated cases verified')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
