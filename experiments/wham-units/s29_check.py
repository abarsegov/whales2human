import csv
import sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
if not __debug__:
    raise RuntimeError('Run without -O')
ARMS = ('H-L','H-G','H-M','HR','D-L','D-G','D-M','P')
CASES = ('Binary','Spread','Plus','Minus','FlipPlus','FlipMinus','Noise')
VIEWS = ('A','B','E')
DEN = 88200
TABLE = 'draw,case,view,arm,actual,peaks,matched,correct,changes,proposed,hits,oracle,timing,marked,switch,adjacent,possible'
SUMMARY = 'arm,binary,spread,order,plus,minus,constant,false_any,flip_plus,flip_minus,isolated,adjacent,possible,noise_A,noise_B,noise_E,all_ok,reliable'
COMPARE = 'metric,before,after,gains,losses,net,useful'

def require(ok, msg):
    if not ok: raise ValueError(msg)

def rows(path, header):
    with path.open(newline='', encoding='utf-8') as f:
        require(f.readline().rstrip('\r\n') == header, path.name + ': header')
        return list(csv.reader(f, strict=True))

def truth(draw, case):
    r = np.random.default_rng(np.random.SeedSequence([26122729, draw, 0]))
    first = int(r.integers(640,1920))
    centers = np.concatenate(([first], first + np.cumsum(r.integers(1280,2561,size=200))))
    centers = centers[centers < 175360]
    r = np.random.default_rng(np.random.SeedSequence([26122729, draw, 4]))
    signs = 2*r.integers(0,2,size=len(centers))-1
    r.uniform(.15,.85,size=len(centers))
    inside = (centers >= 96000) & (centers < 160000)
    centers, signs = centers[inside], signs[inside]
    exception = None
    if case in ('Plus','FlipPlus'): signs = np.ones_like(signs)
    if case in ('Minus','FlipMinus'): signs = -np.ones_like(signs)
    if case.startswith('Flip'):
        require(len(centers) >= 3, 'too few interior events')
        r = np.random.default_rng(np.random.SeedSequence([26122729, draw, 5]))
        exception = int(r.integers(1,len(centers)-1))
        signs[exception] *= -1
    if case == 'Noise': centers, signs = centers[:0], signs[:0]
    return centers, signs, exception

def f1(hit, predicted, actual):
    return 1.0 if predicted+actual == 0 else 2.0*hit/(predicted+actual)

def score(ticks, pred, case, draw):
    centers, signs, exception = truth(draw, case)
    order = sorted(range(len(ticks)), key=lambda i: (-pred[i,0], int(ticks[i])))
    chosen = []
    for i in order:
        if pred[i,0] < 2: break
        if all(abs(int(ticks[i])-int(ticks[j])) > 800*DEN for j in chosen): chosen.append(i)
    chosen.sort(key=lambda i: int(ticks[i]))
    marks = np.where(pred[chosen,1] >= 0, 1, -1)
    matches = []
    for i in chosen:
        cand = [j for j,c in enumerate(centers) if abs(int(ticks[i])-int(c)*DEN) <= 768*16000*2]
        require(len(cand) <= 1, 'ambiguous event match')
        matches.append(cand[0] if cand else -1)
    matched = [m for m in matches if m >= 0]
    require(len(matched) == len(set(matched)), 'event matched twice')
    correct = sum(m >= 0 and marks[k] == signs[m] for k,m in enumerate(matches))
    changes = int(np.count_nonzero(signs[1:] != signs[:-1]))
    proposed = int(np.count_nonzero(marks[1:] != marks[:-1]))
    def hits(ms):
        return sum(ms[k] != ms[k+1] and matches[k] >= 0 and matches[k+1] == matches[k]+1 and ms[k] == signs[matches[k]] and ms[k+1] == signs[matches[k+1]] for k in range(len(chosen)-1))
    hit = hits(marks)
    oracle = sum((1 if pred[min(range(len(ticks)), key=lambda i:(abs(int(ticks[i])-int(c)*DEN),int(ticks[i]))),1] >= 0 else -1) == s for c,s in zip(centers,signs))
    mask = np.zeros(len(ticks), dtype=np.uint8); mask[chosen] = 1
    vals = (len(centers),len(chosen),len(matched),int(correct),changes,proposed,int(hit),int(oracle),f1(len(matched),len(chosen),len(centers)),f1(correct,len(chosen),len(centers)),f1(hit,proposed,changes))
    adjacent = possible = None
    if exception is not None:
        adjacent = int(vals[8] >= .9 and any(matches[k:k+3] == [exception-1,exception,exception+1] for k in range(len(matches)-2)))
        # Enumerate all distinct threshold splits, including both constant assignments.
        scores = pred[chosen,1]
        unique = np.unique(scores)
        success = False
        for split in range(len(unique)+1):
            ms = np.where(np.searchsorted(unique, scores) >= split, 1, -1)
            if np.count_nonzero(ms[1:] != ms[:-1]) == 2 and hits(ms) == 2 and all(m < 0 or ms[k] == signs[m] for k,m in enumerate(matches)):
                success = True
        possible = int(bool(adjacent) and success)
        if adjacent:
            idx = matches.index(exception)
            strict = bool(np.all(np.delete(scores,idx) > scores[idx])) if case == 'FlipPlus' else bool(np.all(np.delete(scores,idx) < scores[idx]))
            require(possible == int(strict), 'enumeration/extremum disagreement')
    return mask, vals, adjacent, possible

def main(folder):
    with np.load(folder/'s29-tracks.npz', allow_pickle=False) as z:
        require(set(z.files) == {'arms','cases','views','ticks','pred','keep','raw','ref','bias'}, 'archive keys')
        require(tuple(z['arms'].tolist()) == ARMS and tuple(z['cases'].tolist()) == CASES and tuple(z['views'].tolist()) == VIEWS, 'labels')
        ticks,pred,keep,raw,ref,bias = (z[x] for x in ('ticks','pred','keep','raw','ref','bias'))
    clocks = []
    for advance in (0,0,7000):
        t = np.array([(16000-advance)*DEN+(2*f+1)*768*16000 for f in range(575)], dtype=np.int64)
        clocks.append(t[(t >= 96000*DEN)&(t < 160000*DEN)])
    require(ticks.shape == (3,230) and np.issubdtype(ticks.dtype,np.integer), 'ticks shape/type')
    require(pred.shape == (24,7,3,8,230,2) and pred.dtype == np.float64 and np.isfinite(pred).all(), 'pred')
    require(keep.shape == (24,7,3,8,230) and keep.dtype == np.uint8 and np.isin(keep,(0,1)).all(), 'keep')
    require(raw.shape == (24,7,3,4,230,2) and raw.dtype == np.float64 and np.isfinite(raw).all(), 'raw')
    require(ref.shape == (3,2) and ref.dtype == np.float64 and np.isfinite(ref).all() and bias.shape == (2,) and bias.dtype == np.float64 and np.isfinite(bias).all(), 'ref/bias')
    expected = {}
    for vi,t in enumerate(clocks):
        n = len(t)
        require(np.array_equal(ticks[vi,:n],t) and np.all(ticks[vi,n:] == -1), 'clock')
        require(np.all(pred[:,:,vi,:,n:,:] == 0) and np.all(keep[:,:,vi,:,n:] == 0) and np.all(raw[:,:,vi,:,n:,:] == 0), 'padding')
        for di in range(24):
            for ci,case in enumerate(CASES):
                z = raw[di,ci,vi,:,:n,:]
                reconstructed = []
                for ri in (0,2):
                    base = z[ri] - z[ri].mean(axis=0) + bias
                    glob = base.copy(); glob[:,1] = z[ri,:,1] - ref[ri,1] + bias[1]
                    measured = base.copy(); measured[:,1] = z[ri,:,1] - z[ri,:,1].mean() + z[3,:,1].mean()
                    reconstructed.append((base,glob,measured))
                hr = z[1] - z[1].mean(axis=0) + bias
                check = (*reconstructed[0],hr,*reconstructed[1],z[3])
                for ai,arm in enumerate(ARMS):
                    require(np.max(np.abs(pred[di,ci,vi,ai,:n] - check[ai])) < 1e-8, 'projection/offset mismatch')
                    mask,vals,adj,pos = score(t,pred[di,ci,vi,ai,:n],case,di)
                    require(np.array_equal(mask,keep[di,ci,vi,ai,:n]), 'mask')
                    expected[(str(di),case,VIEWS[vi],arm)] = (vals,adj,pos)
                for group in ((0,1,2),(4,5,6)):
                    require(all(np.array_equal(keep[di,ci,vi,group[0],:n],keep[di,ci,vi,j,:n]) for j in group[1:]), 'shared peaks')
    table = rows(folder/'s29-table.csv',TABLE)
    seen = set()
    for row in table:
        require(len(row)==17, 'table columns')
        key = tuple(row[:4]); require(key in expected and key not in seen, 'table key'); seen.add(key)
        vals,adj,pos = expected[key]
        require(row[4:12] == [str(x) for x in vals[:8]], 'table counts')
        require(all(np.isfinite(float(row[12+i])) and abs(float(row[12+i])-vals[8+i]) <= 1e-12 for i in range(3)), 'table F1')
        # Feasibility uses the L scores for each neural family, regardless of displayed arm.
        base = {'H-G':'H-L','H-M':'H-L','D-G':'D-L','D-M':'D-L'}.get(key[3],key[3])
        _,adj,pos = expected[(key[0],key[1],key[2],base)]
        require(row[15:] == (['',''] if adj is None else [str(adj),str(pos)]), 'table bound')
    require(len(seen)==len(expected), 'missing table rows')
    result = {}; flags_by_arm = {}
    for arm in ARMS:
        flags = {k:[] for k in ('binary','spread','order','plus','minus','constant','quiet','flip_plus','flip_minus','isolated','adjacent','possible','all_ok')}
        noise = [0,0,0]
        for d in range(24):
            def get(case,view,field=0): return expected[(str(d),case,view,arm)][field]
            def order(case): return all(v[8]>=.9 and v[9]>=.9 and v[10]>=.8 for v in (get(case,x) for x in VIEWS))
            binary,spread = order('Binary'),order('Spread')
            def const(case): return all(v[9]>=.9 and v[5]==0 for v in (get(case,x) for x in VIEWS))
            plus,minus = const('Plus'),const('Minus')
            quiet = all(get(case,x)[5]==0 for case in ('Plus','Minus') for x in VIEWS)
            def flip(case): return all(v[8]>=.9 and v[9]>=.9 and v[5]==2 and v[6]==2 for v in (get(case,x) for x in VIEWS))
            fp,fm = flip('FlipPlus'),flip('FlipMinus')
            base = {'H-G':'H-L','H-M':'H-L','D-G':'D-L','D-M':'D-L'}.get(arm,arm)
            adjacent = all(expected[(str(d),case,x,base)][1] for case in ('FlipPlus','FlipMinus') for x in VIEWS)
            possible = all(expected[(str(d),case,x,base)][2] for case in ('FlipPlus','FlipMinus') for x in VIEWS)
            for vi,x in enumerate(VIEWS): noise[vi] += int(get('Noise',x)[1] > 0)
            v = (binary,spread,binary and spread,plus,minus,plus and minus,quiet,fp,fm,fp and fm,adjacent,possible,binary and spread and plus and minus and fp and fm)
            for k,value in zip(flags,v): flags[k].append(bool(value))
        counts = {k:sum(v) for k,v in flags.items()}
        reliable = int(counts['order']>=20 and counts['constant']>=20 and counts['isolated']>=20 and all(n<=3 for n in noise))
        result[arm] = [counts[x] for x in ('binary','spread','order','plus','minus','constant')] + [24-counts['quiet']] + [counts[x] for x in ('flip_plus','flip_minus','isolated','adjacent','possible')] + noise + [counts['all_ok'],reliable]
        flags_by_arm[arm] = flags
    summary = rows(folder/'s29-summary.csv',SUMMARY); seen=set()
    for row in summary:
        require(len(row)==18 and row[0] in result and row[0] not in seen, 'summary key/columns')
        seen.add(row[0]); require(row[1:] == [str(x) for x in result[row[0]]], 'summary mismatch')
    require(len(seen)==len(result), 'missing summary rows')
    pairs = {}
    for metric in ('order','constant','isolated','quiet'):
        before,after = flags_by_arm['H-L'][metric],flags_by_arm['H-G'][metric]
        gains = sum(not a and b for a,b in zip(before,after)); losses = sum(a and not b for a,b in zip(before,after))
        pairs[metric] = (sum(before),sum(after),gains,losses,gains-losses)
    useful = int(pairs['constant'][4]>=5 and pairs['order'][3]<=2 and pairs['isolated'][3]<=2 and result['H-G'][-1] == 1)
    compare = rows(folder/'s29-compare.csv',COMPARE)
    require(len(compare)==4, 'compare row count')
    for row,metric in zip(compare,('order','constant','isolated','quiet')):
        require(row == [metric]+[str(x) for x in pairs[metric]]+[str(useful)], 'compare mismatch')
    diagnostics = rows(folder/'s29-diagnostics.csv',
                       'arm,background,changes_A,changes_B,changes_E,records_A,records_B,records_E,adjacent,possible')
    require(len(diagnostics)==16, 'diagnostic count')
    done=set()
    for row in diagnostics:
        arm,pol=row[:2]
        require(arm in ARMS and pol in ('Plus','Minus') and (arm,pol) not in done, 'diagnostic key')
        done.add((arm,pol))
        base={'H-G':'H-L','H-M':'H-L','D-G':'D-L','D-M':'D-L'}.get(arm,arm)
        counts=[[expected[(str(i),pol,v,arm)][0][5] for i in range(24)] for v in VIEWS]
        wanted=[sum(x) for x in counts]+[sum(y>0 for y in x) for x in counts]
        for q in (1,2):
            wanted.append(sum(all(expected[(str(i),'Flip'+pol,v,base)][q] for v in VIEWS) for i in range(24)))
        require(row[2:]==[str(x) for x in wanted], 'polarities and false switches')
    print('S29 archive replay passed. Physical inputs and training references have separate checks.')

if __name__ == '__main__':
    require(len(sys.argv) <= 2, 'usage: python s29_check.py [directory]')
    main(Path(sys.argv[1]) if len(sys.argv)==2 else ROOT)
