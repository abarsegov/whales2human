"""WY-10. Use the WY-09 arguments."""
from collections import Counter
from dataclasses import replace
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from outside_minute import load, dataset, catalogue, keep, start, role, block, evaluate, table
from outside_first import disputed


def fractions(group):
    callers = [r for r in group if first[r]!='none']
    clear = [r for r in callers if first[r]!='tie']
    return (sum(r.target for r in callers)/len(callers) if callers else None,
            sum(first[r]=='5R1' for r in clear)/len(clear) if clear else None)


def describe(name,group):
    print('sample',name,len(group),'5R1 cells',table(group))
    supported = True
    for cue in (0,1):
        arm = [r for r in group if r.cue==cue]
        callers = [r for r in arm if first[r]!='none']
        dates = len({r.day for r in callers})
        supported &= len(callers)>=10 and dates>=5
        print('arm',cue,'wearers',len({r.subject for r in arm}),
              'encounters',len({block(r.tag) for r in arm}),
              'first',dict(Counter(first[r] for r in arm)),
              'caller dates',dates,'any/first fractions',fractions(arm))
    deltas = []
    for day in [None]+sorted({r.day for r in group}):
        low,high = [fractions([r for r in group if r.cue==c and r.day!=day]) for c in (0,1)]
        if None in low+high:
            supported = False
        else:
            deltas.append([b-a for a,b in zip(low,high)])
    stable = all(min(d)>0 for d in deltas)
    if deltas:
        print('minimum differences including full sample',list(map(min,zip(*deltas))))
    print('specificity',('pursue' if stable else 'failed') if supported else 'insufficient')


if __name__=='__main__':
    file,repo,csv,*paths = map(Path,sys.argv[1:])
    rows,tracks = load(repo,csv,*paths)
    data = dataset(rows,tracks,catalogue(file))
    assert len(data)==126 and list(table(data))==[108,7,6,5]
    rows = {t:[r for r in seq if keep(t,r)] for t,seq in rows.items()}
    flags = disputed(rows)
    first,clean = {},[]
    for x in data:
        window = [r for r in rows[x.tag] if x.a<=start(r)<x.a+300]
        if not any(id(r) in flags for r in window):
            clean.append(x)
        later = sorted((r for r in window if role(r)=='own' and start(r)>=x.a+60),key=start)
        assert x.target==any(r['guy_coda_type']=='5R1' for r in later)
        labels = [r['guy_coda_type'] for r in later if start(r)==start(later[0])]
        first[x] = ('none' if not labels else 'tie' if len(labels)>1 else
                    '5R1' if labels[0]=='5R1' else 'unknown' if not labels[0].strip() else 'other')
    print('credits flagged',len(flags),'decisions lost',len(data)-len(clean))
    for name,group in [('full',data),('uncontested',clean)]:
        describe(name,group)
        print('forecast any',name)
        evaluate([replace(r,target=int(first[r]!='none')) for r in group])
        if name=='uncontested':
            print('forecast 5R1',name)
            evaluate(group)
    describe('omit-April-1',[r for r in data if r.day!='2015-04-01'])
