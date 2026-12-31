"""FL91. Remove at most one certified joining onset before searching for a new one."""
from collections import Counter
from decimal import Decimal as D
from fractions import Fraction as F
from hashlib import sha1
from pathlib import Path
import shutil
import sys
import tempfile
import types


def blob(raw):
    return sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()


def acquire(file):
    raw = file.read_bytes().replace(b'\r\n',b'\n')
    if blob(raw)!='92f4006fe7782e13939350facbea5f68b6efb631':
        raise ValueError('unexpected check.py')
    up = sys.modules['joint_parent'] = types.ModuleType('joint_parent')
    exec(compile(raw,'check.py','exec'),up.__dict__)
    assert up.BASE=='39df4cc25ff3271bc66df2bb73a8aa34e459c36d'
    for path,key in {
        'experiments/after-overlap/score.py':'8079c5f3883ca5684c7b275074c5d93081eaa683',
        'experiments/after-overlap/duration-risk.py':'7a4ae28084dbf510988f4aa41b82993f46fb5ac5',
        'experiments/after-overlap/inputs.sha256':'4505732cb7914ff66d2904ac37d468b81e5447b6',
        'tools/coda-pairs.csv':'e53c56648399f475e24362a5442157bb6596e90f',
        'tools/shared-clicks.csv':'ba595c1890613f6619598b8293ba375d1e04f14f',
    }.items():
        if blob(up.pinned(path)) != key:
            raise ValueError(path)
    up.self_test()
    return up


def load_dataset(args):
    source,retag = map(Path,args)
    up = acquire(source)
    with tempfile.TemporaryDirectory(dir=source.resolve().parent) as folder:
        root = Path(folder)
        shutil.copyfile(retag,root/'retag.csv')
        raw,pairs,inventory = up.inputs(root)
        panel,census = up.compare(root)
    marks,recordings = up.read_marks(raw)
    links,shared = up.read_links(pairs,marks),up.read_shared(inventory)
    assert sum(census.values())==498 and len(panel)==52
    assert Counter(c['cue'] for c in panel)=={.5:29,-.5:23}
    assert Counter(c['date'] for c in panel)=={'119':7,'078':2,'090':28,'091':15}
    for field,expected,total in [('nominal',(-30.34,-41.58,-1.70),42),
                                 ('guarded',(-30.34,-41.58,27.68),34)]:
        actual = tuple(round(float(100*v),2) for v in up.metrics(panel,field))
        assert actual==expected,(field,actual)
        assert sum(len(c[field]['values'])==1 for c in panel)==total
    return up,panel,(marks,recordings,links,shared)


def data_for(up,c,data,strict=True):
    marks,recordings,links,shared = data
    anchor,ref = marks[c['alternate']],marks[c['reference_next']]
    origin,join = marks[c['line']],marks[c['joiner_line']]
    assert up.choose_anchor(origin,links)==anchor
    assert origin.time<=join.time<=origin.time+1
    matched = up.counterpart(join,anchor.tag,links)
    remove = None
    if (matched and matched.rec==anchor.rec and matched.bout and matched.bout==anchor.bout
            and up.sound_credit(matched,shared) and up.sound_credit(join,shared)
            and (not strict or {matched.focal,join.focal}=={0,1})):
        assert up.counterpart(matched,join.tag,links)==join
        assert matched.line!=anchor.line
        remove = matched.line
    orig = recordings[anchor.tag,anchor.rec]
    kept = [m for m in orig if m.line != remove]
    assert len(orig)-len(kept)==int(remove is not None)
    return anchor, ref, orig, kept, remove


def cuts(marks,t,g):
    # An onset becomes admissible at its deadline equality and exits at issue equality.
    points = {-g,g}
    for m in marks:
        for p in (m.time-t-1,m.time-t-16):
            if -g <= p <= g:
                points.add(p)
    ordered = sorted(points)
    return sorted(points|{(x+y)/2 for x,y in zip(ordered,ordered[1:])})


def possible(up,marks,anchor,ref,links,shared,offset):
    now = anchor.time+offset
    live = [m for m in marks if now+1 < m.time <= now+16]
    if not live:
        return {0,1}
    first = min(m.time for m in live)
    return set().union(*(up.credit(m,anchor,ref,links,shared,False)[0]
                         for m in live if m.time-first<=D('.010')))


def interval(cases,field):
    w = Counter(c['cue'] for c in cases)
    if len(w)<2:
        return None
    low = high = F()
    for c in cases:
        weight = F(1 if c['cue']>0 else -1,w[c['cue']])
        values = [weight*(F(y)-F(c['p'])) for y in c[field]]
        low += min(values)
        high += max(values)
    return low,high


def show(v):
    return 'unavailable' if v is None else '%.6f to %.6f'%(v[0]*100,v[1]*100)


def audit(up,panel,data,strict,field,g):
    marks,recordings,links,shared = data
    outcomes = []
    counts = Counter()
    for c in panel:
        anchor,ref,base,kept,remove = data_for(up,c,data,strict)
        before = c[field]
        candidates = {e[0] for e in before['evidence']}
        assert anchor.line not in candidates
        after = up.window(kept,anchor,ref,links,shared,g)
        assert all(e[0]!=remove for e in after['evidence'])
        if remove not in candidates:
            assert before['values']==after['values']
        exact = set().union(*(possible(up,kept,anchor,ref,links,shared,s)
                              for s in cuts(kept,anchor.time,g)))
        values = set(after['values'])
        prev = set(before['values'])
        assert exact and exact<=values
        counts['clean links'] += remove is not None
        counts['removed candidates'] += remove in candidates
        counts['different line set'] += candidates!={e[0] for e in after['evidence']}
        counts['different credit'] += values!=prev
        counts['resolved'] += len(prev)==2 and len(values)==1
        counts['new unknown'] += len(prev)==1 and len(values)==2
        counts['no certain onset'] += after['absent']
        counts['singleton'] += len(values)==1
        counts['definite flip'] += c['y'] not in values
        counts['tighter exact'] += exact!=values
        outcomes.append(dict(c,outer=values,exact=exact))
    print('strict' if strict else 'relaxed',field,'outer',show(interval(outcomes,'outer')),
          'exact',show(interval(outcomes,'exact')))
    print(' | '.join(k+' '+str(n) for k,n in counts.items()))
    if strict and field=='guarded':
        for omit in [('119',),('078',),('090',),('091',),('090','091')]:
            subset = [c for c in outcomes if c['date'] not in omit]
            print('omit','+'.join(omit),len(subset),show(interval(subset,'outer')),
                  'exact',show(interval(subset,'exact')))
        for cue in (.5,-.5):
            arm = [c for c in outcomes if c['cue']==cue]
            print('arm',cue,'original unknown',sum(len(c[field]['values'])==2 for c in arm),
                  'new unknown total',sum(len(c['outer'])==2 for c in arm))
        print('strict negative',interval(outcomes,'outer')[1]<0)
    return outcomes


if __name__=='__main__':
    up,panel,data = load_dataset(sys.argv[1:])
    print('source digests, 498/483/52, reference, both intervals and guard counts verified')
    for strict in (True,False):
        for field,g in [('guarded',up.GUARD),('nominal',D(0))]:
            audit(up,panel,data,strict,field,g)
