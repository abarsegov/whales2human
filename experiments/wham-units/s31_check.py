from pathlib import Path
import csv
import numpy as np

ROOT = Path(__file__).resolve().parent
ARMS = ('H-G', 'HR-G', 'D-G', 'P')
VIEWS = ('A', 'B', 'E', 'R')
REFS = ('Minus', 'Plus', 'Noise')
DEN = 88200
TOL = 1e-10

def rows(name):
    with (ROOT / name).open(newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))

def equal(x, y):
    x, y = float(x), float(y)
    assert (np.isnan(x) and np.isnan(y)) or abs(x-y) <= TOL, (x, y)

def indexed(rs, keys):
    out = {}
    for r in rs:
        key = tuple(r[k] for k in keys)
        assert key not in out, key
        out[key] = r
    return out

def clock(v):
    origin = (16000 - (7000 if v == 'E' else 0)) * DEN
    x = origin + (2*np.arange(575, dtype=np.int64)+1)*768*16000
    return x[(x >= 96000*DEN) & (x < 160000*DEN)]

def peakmask(t, power):
    eligible = power >= 2
    selected = np.zeros(len(t), dtype=np.uint8)
    while eligible.any():
        i = int(np.argmax(np.where(eligible, power, -np.inf)))
        selected[i] = 1
        eligible &= np.abs(t-t[i]) > 800*DEN
    return selected

def match(t, x):
    j = int(np.argmin(np.abs(t-x)))
    return j if 2*abs(int(t[j])-int(x)) <= 2*768*16000 else -1

def main():
    with np.load(ROOT/'s31-tracks.npz', allow_pickle=False) as z:
        raw, pred, keep = z['raw'], z['pred'], z['keep']
        ticks, ref, bias = z['ticks'], z['ref'], z['bias']
        draws, cases, views = z['draw'], z['case'], z['view']
    assert raw.shape == pred.shape == (720,4,230,2)
    assert keep.shape == (720,4,230) and ticks.shape == (4,230)
    assert ref.shape == (3,2) and bias.shape == (2,)
    assert np.isfinite(raw).all() and np.isfinite(pred).all()
    assert np.isfinite(ref).all() and np.isfinite(bias).all()
    assert set(np.unique(keep)).issubset({0,1})
    assert draws.shape == cases.shape == views.shape == (720,)
    for v in range(4):
        assert np.array_equal(ticks[v], clock(VIEWS[v]))
    lookup = {}
    for n in range(720):
        i, c, v = int(draws[n]), str(cases[n]), str(views[n])
        assert 0 <= i < 44 and c in (('Minus','Plus','Noise') if i < 20 else ('Minus','Plus','Noise','Low','High')) and v in VIEWS
        assert (i,c,v) not in lookup
        lookup[i,c,v] = n
        expected = np.empty((4,230,2))
        for a, source in ((0,0),(2,2)):
            expected[a,:,0] = raw[n,source,:,0] - raw[n,source,:,0].mean() + bias[0]
            expected[a,:,1] = raw[n,source,:,1] - ref[source,1] + bias[1]
        expected[1,:,0] = expected[0,:,0]
        expected[1,:,1] = raw[n,1,:,1] - ref[1,1] + bias[1]
        expected[3] = raw[n,3]
        assert np.allclose(pred[n], expected, rtol=0, atol=TOL)
        t = ticks[VIEWS.index(v)]
        for a in range(4):
            assert np.array_equal(keep[n,a], peakmask(t, expected[0 if a == 1 else a,:,0]))
    assert len(lookup) == 720
    truth = indexed(rows('s31-truth.csv'), ('draw',))
    assert set(truth) == {(str(i),) for i in range(20,44)}
    for r in truth.values():
        assert 96000 <= float(r['sample']) < 160000 and .20 <= float(r['u']) <= .28
    thresholds = indexed(rows('s31-thresholds.csv'), ('arm','view'))
    assert len(thresholds) == 16
    def compare(i, arm, view, reference, query):
        a, v = ARMS.index(arm), VIEWS.index(view)
        r, q = lookup[i,reference,'A'], lookup[i,query,view]
        candidates = np.flatnonzero(keep[r,a])
        pairs = [(int(k), match(ticks[v], ticks[0,k])) for k in candidates]
        good = [(k,j) for k,j in pairs if j >= 0]
        if not good:
            return -1, -1, 0., len(pairs)
        changes = [float(pred[q,a,j,1]-pred[r,a,k,1]) for k,j in good]
        ix = int(np.argmax(np.abs(changes)))
        return good[ix][0], good[ix][1], changes[ix], len(pairs)-len(good)
    limits = {}
    for arm in ARMS:
        for view in VIEWS:
            values = [abs(compare(i,arm,view,c,c)[2]) for i in range(20) for c in REFS]
            threshold = max(1e-10, max(values))
            equal(thresholds[arm,view]['threshold'], threshold)
            limits[arm,view] = threshold
    dec = indexed(rows('s31-decisions.csv'), ('draw','arm','view','ref','edit'))
    assert len(dec) == 24*4*4*7
    results = {}
    for i in range(20,44):
        target = float(truth[str(i),]['sample'])*DEN
        for arm in ARMS:
            for view in VIEWS:
                for reference in REFS:
                    edits = ('Null',) if reference == 'Noise' else ('Null','Cross','Within')
                    for edit in edits:
                        querycase = reference if edit == 'Null' else (('Plus' if reference == 'Minus' else 'Minus') if edit == 'Cross' else ('Low' if reference == 'Minus' else 'High'))
                        winner, query, delta, omitted = compare(i,arm,view,reference,querycase)
                        call = int(abs(delta) > limits[arm,view])
                        direction = (1 if reference == 'Minus' else -1) * (1 if edit == 'Cross' else -1)
                        loc = winner >= 0 and abs(ticks[0,winner]-target) <= 2*768*16000
                        rawhit = int(edit != 'Null' and abs(delta) > 1e-10 and loc and delta*direction > 0)
                        hit = int(rawhit and call)
                        key = (str(i),arm,view,reference,edit)
                        r = dec[key]
                        for field, value in [('omitted',omitted),('winner',winner),('query',query),('call',call),('raw_hit',rawhit),('hit',hit)]:
                            assert int(r[field]) == value, (key,field,r[field],value)
                        equal(r['delta'],delta)
                        results[i,arm,view,reference,edit] = (call,rawhit,hit)
    shape = indexed(rows('s31-shape.csv'), ('draw','arm','view','ref'))
    assert len(shape) == 24*4*4*2
    shapes = {}
    for i in range(20,44):
        target = float(truth[str(i),]['sample'])*DEN
        for view in VIEWS:
            v = VIEWS.index(view)
            for reference in ('Minus','Plus'):
                r = lookup[i,reference,'A']
                ks = [int(k) for k in np.flatnonzero(keep[r,0]) if abs(ticks[0,k]-target) <= 2*768*16000]
                assert len(ks) <= 1
                k = ks[0] if ks else -1
                j = match(ticks[v],ticks[0,k]) if k >= 0 else -1
                for arm in ARMS:
                    a = ARMS.index(arm)
                    if j >= 0:
                        vals = [pred[lookup[i,c,view],a,j,1] for c in ('Low','Minus','Plus','High')]
                        inc = np.diff(vals)
                        rising = int(np.all(inc > 0))
                        center = int(inc[1] > 0 and inc[1] > 2*max(abs(inc[0]),abs(inc[2])))
                    else:
                        inc = [float('nan')]*3
                        rising = center = 0
                    row = shape[str(i),arm,view,reference]
                    for field, value in [('peak',k),('query',j),('rising',rising),('center',center)]:
                        assert int(row[field]) == value, (i,arm,view,reference,field)
                    for field,value in zip(('L','C','U'),inc): equal(row[field],value)
                    shapes[i,arm,view,reference] = (rising,center)
    summary = indexed(rows('s31-summary.csv'), ('arm','view'))
    assert len(summary) == 20
    for arm in ARMS:
        for view in (*VIEWS,'All'):
            vs = VIEWS if view == 'All' else (view,)
            sets = {k:set() for k in ('cross','within','raw_cross','raw_within','false_any','false_sign','false_noise','rising','center')}
            for i in range(20,44):
                for edit, key in (('Cross','cross'),('Within','within')):
                    for ix, prefix in ((2,''),(1,'raw_')):
                        if all(results[i,arm,v,r,edit][ix] for v in vs for r in ('Minus','Plus')):
                            sets[prefix+key].add(i)
                fs = any(results[i,arm,v,r,'Null'][0] for v in vs for r in ('Minus','Plus'))
                fn = any(results[i,arm,v,'Noise','Null'][0] for v in vs)
                if fs: sets['false_sign'].add(i)
                if fn: sets['false_noise'].add(i)
                if fs or fn: sets['false_any'].add(i)
                for ix,key in enumerate(('rising','center')):
                    if all(shapes[i,arm,v,r][ix] for v in vs for r in ('Minus','Plus')): sets[key].add(i)
            counts = {k:len(s) for k,s in sets.items()}
            counts['cross_only'] = len(sets['cross']-sets['within'])
            counts['within_only'] = len(sets['within']-sets['cross'])
            counts['transfer'] = int(counts['cross'] >= 20 and counts['within'] >= 20 and counts['false_any'] <= 3)
            row = summary[arm,view]
            for k,value in counts.items(): assert int(row[k]) == value, (arm,view,k,row[k],value)
    from statistics import median
    from hashlib import sha256
    import json
    def sha(path):
        return sha256((ROOT/path).read_bytes()).hexdigest()
    def load(path):
        return json.loads((ROOT/path).read_text('utf8'))
    gains = indexed(rows('s31-increments.csv'), ('arm','view'))
    assert len(gains) == 20
    for (arm,view), rec in gains.items():
        use = [r for r in shape.values() if r['arm']==arm and view in ('All',r['view']) and int(r['query'])>=0]
        assert len(use)==int(rec['n'])
        for k in 'LCU':
            vals = [float(r[k])/(2*float(truth[r['draw'],]['u'])) for r in use]
            equal(rec[k],median(vals) if vals else float('nan'))
    lock = load('s31-lock.json')
    assert sha('s31-tracks.npz')==lock['predictions']
    assert sha('s31-seal.json')==lock['seal']
    stamp = load('s31-seal.json')
    assert sha('s31-ref.json')==stamp['ref'] and len(stamp['entries'])==720
    meta = load('s31-ref.json')
    assert np.array_equal(ref,meta['ref']) and np.array_equal(bias,meta['bias'])
    assert len(set(r['input'] for r in stamp['entries']))==720
    for k,r in enumerate(stamp['entries']):
        assert lookup[r['draw'],r['case'],r['view']]==k
    cal = load('s31-cal.json')
    prop = load('s31-proposed.json')
    ledger = load('s31-ledger.json')
    assert cal['lock']==sha('s31-lock.json') and cal['thresholds']==sha('s31-thresholds.csv')
    assert prop['cal']==sha('s31-cal.json') and prop['proposals']==sha('s31-proposals.csv')
    proposal = indexed(rows('s31-proposals.csv'),('draw','arm','view','ref','edit'))
    assert set(proposal)==set(dec)
    for key,r in proposal.items():
        assert all(dec[key][k]==x for k,x in r.items())
    assert ledger['proposal_lock']==sha('s31-proposed.json')
    assert len(ledger['outputs'])==5 and all(sha(n)==d for n,d in ledger['outputs'].items())
    for kind,digest in [('select',lock['script']),('source',meta['source']),('collect',meta['code']),
                        ('pairs',cal['code']),('score',ledger['code'])]:
        assert sha256((ROOT/f's31_{kind}.py').read_text('utf8').encode()).hexdigest()==digest
    h,hr,d,p = [int(summary[a,'All']['center']) for a in ARMS]
    assert ledger['center_lead']==(h>=20 and h-d>=5 and h-p>=5 and hr<20)
    assert ledger['transfer']==int(summary['H-G','All']['transfer'])
    print('PASS 2880 tracks, 16 thresholds, 2688 comparisons, 768 shape rows, 20 summaries, hashes')

if __name__ == '__main__':
    if not __debug__: raise RuntimeError('Assertions required')
    main()
