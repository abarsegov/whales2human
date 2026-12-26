from pathlib import Path
import csv
import math
import numpy as np

if not __debug__:
    raise RuntimeError('Run without optimization')
ROOT = Path(__file__).resolve().parent
CASES = ('Binary', 'Exact', 'Near', 'Broad', 'Coin', 'IID', 'Drift', 'Noise')
STRUCT = CASES[:4]
ARMS = ('H-G', 'HR-G', 'D-G', 'P')
VIEWS = ('A', 'B', 'E', 'F')
DEN = 88200
TOL = 1e-10

def read(name, keys):
    with (ROOT / name).open(encoding='utf-8', newline='') as f:
        rows = list(csv.DictReader(f))
    out = {}
    for row in rows:
        key = tuple(row[x] for x in keys)
        assert key not in out, (name, key)
        out[key] = row
    return out

def close(a, b):
    assert math.isfinite(float(a)) and abs(float(a) - float(b)) <= TOL, (a, b)

def select(signs):
    options = []
    for k in (2, 3, 4):
        for a in range(k):
            products = [math.prod(signs[j:j+k]) for j in range(a, len(signs)-k+1, k)]
            n = len(products)
            if n < 6:
                continue
            positive = products.count(1)
            e = min(positive, n-positive)
            numerator = min(2**n, 2*sum(math.comb(n, j) for j in range(e+1)))
            # Exact comparison of rational binomial tails.
            options.append((numerator, 2**n, k, a, 1 if positive*2 >= n else -1, n, e))
    if not options:
        return (0, 0, 0, 0, 0, 1., 0)
    best = options[0]
    for option in options[1:]:
        lhs, rhs = option[0]*best[1], best[0]*option[1]
        if lhs < rhs or (lhs == rhs and option[2:4] < best[2:4]):
            best = option
    num, den, k, a, q, n, e = best
    return k, a, q, n, e, num/den, int(180*num <= den)

def peaks(t, power):
    # Explicit sorted traversal preserves earliest-index tie-breaking.
    order = sorted(range(len(t)), key=lambda i: (-float(power[i]), i))
    chosen = []
    for i in order:
        if power[i] < 2:
            break
        if all(abs(int(t[i])-int(t[j])) > 800*DEN for j in chosen):
            chosen.append(i)
    mask = np.zeros(len(t), dtype=np.uint8)
    mask[chosen] = 1
    return mask

def source(i):
    def rng(j):
        return np.random.default_rng([26122732,i,j])
    g=rng(0)
    pos=[int(g.integers(640,1920))]
    for d in g.integers(1280,2561,200):
        if pos[-1]+d>=175360:
            break
        pos.append(pos[-1]+int(d))
    assert len(pos)<=137
    m=rng(4)
    fair=np.where(m.integers(2,size=len(pos))==0,-1,1)
    mag=m.random(len(pos))*.9
    f=rng(5)
    start=int(f.integers(3))
    q=(-1,1)[f.integers(2)]
    rule=fair.copy()
    variants={'Near':fair.copy(),'Broad':fair.copy()}
    u=rng(6)
    full=list(range(start,len(pos)-2,3))
    assert len(full)<=45
    for j in full:
        rule[j+2]=int(q*fair[j]*fair[j+1])
        noise=u.random()
        for case,tau in [('Near',.02),('Broad',.30)]:
            prob=(1-math.prod(math.tanh(x/tau) for x in mag[j:j+3]))*.5
            variants[case][j+2]=rule[j+2]*(-1 if noise<prob else 1)
    z=rng(7).normal(size=len(pos))
    for j in range(1,len(pos)):
        z[j]=.85*z[j-1]+math.sqrt(1-.85**2)*z[j]
    C=.9/math.sqrt(3)
    marks={'Binary':rule*C,'Exact':rule*mag,'Near':variants['Near']*mag,
           'Broad':variants['Broad']*mag,'Coin':fair*C,'IID':fair*mag,
           'Drift':np.array([.9*math.erf(x/math.sqrt(2)) for x in z])}
    return pos,full,q,marks


def archive(truth,results,raw,pred,keep,tracks):
    from hashlib import sha256
    import json
    def sha(name):
        return sha256((ROOT/name).read_bytes()).hexdigest()
    def meta(name):
        return json.loads((ROOT/('s32-'+name+'.json')).read_text())
    ledger=meta('ledger')
    proposed=meta('proposed')
    stamp=meta('seal')
    lock=meta('lock')
    ref=meta('ref')
    assert ledger['proposal_lock']==sha('s32-proposed.json')
    assert len(ledger['outputs'])==5 and all(sha(k)==v for k,v in ledger['outputs'].items())
    assert proposed['proposals']==sha('s32-proposals.csv') and proposed['lock']==sha('s32-lock.json')
    assert lock['predictions']==sha('s32-tracks.npz') and lock['seal']==sha('s32-seal.json')
    assert stamp['ref']==sha('s32-ref.json')
    with np.load(ROOT/'s32-tracks.npz',allow_pickle=False) as f:
        assert np.array_equal(f['ref'],ref['ref']) and np.array_equal(f['bias'],ref['bias'])
    for kind,digest in [('source',ref['source']),('collect',ref['code']),('select',lock['script']),
                        ('propose',proposed['code']),('score',ledger['code'])]:
        assert sha256((ROOT/f's32_{kind}.py').read_text('utf8').encode()).hexdigest()==digest
    proposals=read('s32-proposals.csv',('draw','case','arm','view'))
    assert len(proposals)==3072
    assert set(proposals)==set(k for k in results if k[2]!='Oracle')
    for k,row in proposals.items():
        assert all(results[k][name]==value for name,value in row.items())
    seen={}
    items=stamp['entries']
    assert len(items)==768
    for ix,r in enumerate(items):
        assert tracks[r['draw'],r['case'],r['view']]==ix
        o=seen.setdefault(r['input'],ix)
        assert r['origin']==o
        if ix==o:
            continue
        x=items[o]
        assert (r['view'],r['draw'])==(x['view'],x['draw'])
        for data in (raw,pred,keep):
            assert np.array_equal(data[ix],data[o])
        for a in ARMS:
            def pick(w):
                return proposals[str(w['draw']),w['case'],a,w['view']]
            for field in ('k','a','q','n','e','b','call'):
                assert pick(r)[field]==pick(x)[field]
    assert 768-len(seen)==ledger['aliases']
    shared=read('s32-overlap.csv',('draw',))
    assert len(shared)==24
    different=0
    for i in range(24):
        pos,full,q,marks=source(i)
        idx=[j for j,p in enumerate(pos) if 96000<=p<160000]
        for c,z in marks.items():
            row=truth[str(i),c]
            assert int(row['q'])==(q if c in STRUCT else 0)
            assert list(map(int,row['samples'].split()))==[pos[j] for j in idx]
            assert list(map(int,row['signs'].split()))==[1 if z[j]>=0 else -1 for j in idx]
            expected=[j-idx[0] for j in full if j in idx and j+2 in idx] if c in STRUCT else []
            assert list(map(int,row['starts'].split()))==expected
        eq=int(np.array_equal(marks['Exact'],marks['Near']))
        o=shared[str(i),]
        assert int(o['full'])==eq
        same=[]
        for v in VIEWS:
            x,y=[items[tracks[i,c,v]] for c in ('Exact','Near')]
            assert int(x['full']==y['full'])==eq
            same.append(int(x['input']==y['input']))
            assert int(o[v])==same[-1]
        assert int(o['any_view'])==max(same) and int(o['all_views'])==min(same)
        different+=int(not any(same))
    assert ledger['empirical_max_gap_count']==different
    max_events=1+(175359-640)//1280
    assert max_events==137 and max_events//3==45
    mu=1+math.log((1+math.exp(-90))/2)/45
    bound=((1+mu**3)/2)**(max_events//3)
    close(ledger['mu'],mu)
    close(ledger['min_overlap'],bound)
    close(ledger['max_gap'],1-bound)
    assert 1-bound<17/24


def main():
    with np.load(ROOT/'s32-tracks.npz', allow_pickle=False) as z:
        raw, pred, keep = z['raw'], z['pred'], z['keep']
        ticks, ref, bias = z['ticks'], z['ref'], z['bias']
        draws, cases, views = z['draw'], z['case'], z['view']
    assert raw.shape == pred.shape == (768,4,230,2)
    assert keep.shape == (768,4,230) and ticks.shape == (4,230)
    assert ref.shape == (3,2) and bias.shape == (2,)
    assert draws.shape == cases.shape == views.shape == (768,)
    assert all(np.isfinite(x).all() for x in (raw,pred,ticks,ref,bias))
    assert np.isin(keep, (0,1)).all()
    for v, name in enumerate(VIEWS):
        origin = (16000 - (7000 if name in ('E','F') else 0))*DEN
        times = origin + (2*np.arange(575, dtype=np.int64)+1)*768*16000
        times = times[(times >= 96000*DEN) & (times < 160000*DEN)]
        assert np.array_equal(ticks[v], times), name
    tracks = {}
    for i in range(768):
        key = (int(draws[i]), str(cases[i]), str(views[i]))
        assert key not in tracks and 0 <= key[0] < 24 and key[1] in CASES and key[2] in VIEWS
        tracks[key] = i
        expected = np.empty((4,230,2))
        for a in (0,2):
            expected[a,:,0] = raw[i,a,:,0] - np.mean(raw[i,a,:,0]) + bias[0]
            expected[a,:,1] = raw[i,a,:,1] - ref[a,1] + bias[1]
        expected[1,:,0] = expected[0,:,0]
        expected[1,:,1] = raw[i,1,:,1] - ref[1,1] + bias[1]
        expected[3] = raw[i,3]
        assert np.allclose(pred[i], expected, rtol=0, atol=TOL), key
        t = ticks[VIEWS.index(key[2])]
        for a in range(4):
            assert np.array_equal(keep[i,a], peaks(t, expected[0 if a == 1 else a,:,0])), (key,a)
    assert len(tracks) == 24*len(CASES)*len(VIEWS)
    truth = read('s32-truth.csv', ('draw','case'))
    results = read('s32-results.csv', ('draw','case','arm','view'))
    summary = read('s32-summary.csv', ('arm','case'))
    gates = read('s32-gates.csv', ('arm',))
    assert len(truth) == 24*8 and len(results) == 24*8*(4*4+1)
    assert len(summary) == 5*8 and len(gates) == 5
    computed = {}
    for draw in range(24):
        for case in CASES:
            tr = truth[str(draw),case]
            qtrue = int(tr['q'])
            samples = [int(x) for x in tr['samples'].split()]
            signs = [int(x) for x in tr['signs'].split()]
            starts = [int(x) for x in tr['starts'].split()]
            assert len(samples) == len(signs) and all(96000 <= x < 160000 for x in samples)
            assert all(x < y for x,y in zip(samples,samples[1:])) and all(x in (-1,1) for x in signs)
            assert (qtrue in (-1,1)) if case in STRUCT else qtrue == 0
            if case not in STRUCT:
                assert not starts
            else:
                assert all(0 <= s <= len(samples)-3 for s in starts)
                assert all(y >= x+3 for x,y in zip(starts,starts[1:]))
            if case == 'Noise':
                assert not samples and not signs
            for arm in (*ARMS,'Oracle'):
                for view in (('O',) if arm == 'Oracle' else VIEWS):
                    if arm == 'Oracle':
                        ts = [x*DEN for x in samples]
                        ss = signs
                    else:
                        a = ARMS.index(arm)
                        idx = tracks[draw,case,view]
                        chosen = np.flatnonzero(keep[idx,a])
                        ts = [int(ticks[VIEWS.index(view),j]) for j in chosen]
                        ss = [1 if pred[idx,a,j,1] >= 0 else -1 for j in chosen]
                    k, a, q, n, e, b, call = select(ss)
                    matches = 0
                    if case in STRUCT and k == 3:
                        groups = [ts[j:j+3] for j in range(a,len(ts)-2,3)]
                        for group in groups:
                            hits = [s for s in starts if all(abs(group[j]-samples[s+j]*DEN) <= 2*768*16000 for j in range(3))]
                            assert len(hits) <= 1
                            matches += bool(hits)
                        assert matches <= len(starts)
                        f1 = 2*matches/(len(groups)+len(starts)) if len(groups)+len(starts) else 0.
                    else:
                        f1 = 0.
                    located = int(case in STRUCT and f1 >= .9 and q == qtrue)
                    detected = located*call
                    row = results[str(draw),case,arm,view]
                    for field,value in (('k',k),('a',a),('q',q),('n',n),('e',e),('call',call),('matches',matches),('located',located),('detected',detected)):
                        assert int(row[field]) == value, (draw,case,arm,view,field,row[field],value)
                    close(row['b'],b)
                    close(row['f1'],f1)
                    computed[draw,case,arm,view] = (call,located,detected,k)
    for arm in (*ARMS,'Oracle'):
        vs = ('O',) if arm == 'Oracle' else VIEWS
        counts = {}
        for case in CASES:
            per = [[computed[d,case,arm,v] for v in vs] for d in range(24)]
            count = {'any_call':sum(any(x[0] for x in group) for group in per),
                     'all_call':sum(all(x[0] for x in group) for group in per),
                     'located':sum(all(x[1] for x in group) for group in per),
                     'detected':sum(all(x[2] for x in group) for group in per)}
            for k in (0,2,3,4):
                count['k'+str(k)] = sum(x[3] == k for group in per for x in group)
            row = summary[arm,case]
            for field,value in count.items():
                assert int(row[field]) == value, (arm,case,field,row[field],value)
            counts[case] = count
        grouping = int(all(counts[c]['detected'] >= 20 for c in ('Binary','Exact')) and all(counts[c]['any_call'] <= 3 for c in ('Coin','IID','Drift','Noise')))
        strict = int(grouping and all(counts[c]['any_call'] <= 3 for c in ('Near','Broad')))
        assert int(gates[arm,]['grouping']) == grouping, arm
        assert int(gates[arm,]['strict']) == strict, arm
    archive(truth,results,raw,pred,keep,tracks)
    print('PASS 3072 searches, 192 oracle rows, all scores, clocks, masks, controls, seeds, aliases and bounds')

if __name__ == '__main__':
    main()
