"""SR-01. python -IB stereo_reference.py S07_FOLDER S19A_CSV. No model evaluation."""
from collections import Counter,defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import combinations
from pathlib import Path
import sys
import numpy as np
import soundfile as sf

sys.path.insert(0,str(Path(__file__).resolve().parent))
from caller_audio import verify_s07,read_s19a,join_s07

FS = 120000
MS = FS//1000


@dataclass
class Clip:
    key: int
    line: int
    recording: str
    focal: int
    origin: Decimal
    times: list
    audio: np.ndarray


def inventory(folder,table):
    verify_s07(folder)
    rows = read_s19a(table)
    joined,_ = join_s07(folder,rows)
    by_length = {int(v['key'].split(':')[1]):int(v['file'].stem) for v in joined}
    assert len(by_length)==189
    recs = list(dict.fromkeys(r['REC'] for r in rows[:218]))
    lines = sorted(range(2,220),key=lambda i:(recs.index(rows[i-2]['REC']),
                                              int(rows[i-2]['Whale']),i))
    keys = [k for k in range(1204,1423) if k!=1390]
    panels = dict(prefix=[],positive=[],complete=[])
    sparse = []
    for line,key in zip(lines,keys,strict=True):
        assert line not in by_length or by_length[line]==key
        r = rows[line-2]
        assert r['Tag']=='sw061b'
        path = folder/f'{key}.wav'
        info = sf.info(str(path))
        assert info.subtype=='PCM_16' and info.channels==2 and info.samplerate==FS
        audio,_ = sf.read(path,dtype='int16',always_2d=True)
        assert abs(len(audio)-FS*(1+float(r['Duration'])))<=2.00001
        gaps = [Decimal(r[f'ICI{j}'] or 0) for j in range(1,41)]
        valid = [u for u in gaps if u>0]
        n = int(r['nClicks'])
        assert len(valid)==n-1 and abs(sum(valid)-Decimal(r['Duration']))*FS<1
        prefix = next((j for j,v in enumerate(gaps) if v<=0),len(gaps))+1
        assert prefix<=n
        if prefix<n:
            sparse.append(line)
        position = Decimal('.5')
        times = [FS//2]
        for gap in valid:
            position += gap
            times.append(round(FS*position))
        # Keep distinct event IDs when a sub-sample interval rounds to zero.
        assert times==sorted(times) and 0<=times[0] and times[-1]<len(audio)
        origin = Decimal(r['TsTo'])-Decimal('.5')
        for name,panel in panels.items():
            if name=='complete' and prefix<n:
                continue
            panel.append(Clip(key,line,r['REC'],int(float(r['Focal'])),origin,
                              times[:prefix] if name=='prefix' else times,audio))
    assert sorted(sparse)==[110,156,182]
    for name,clips in panels.items():
        count = sum(len(c.times) for c in clips)
        assert count=={'prefix':1310,'positive':1321,'complete':1294}[name]
        print('inventory',name,len(clips),count,'by focal label',
              sorted(Counter(c.focal for c in clips).items()))
    return panels


def overlap(a,b,k):
    # b starts k samples after a.
    return max(0,k), min(len(a.audio),k+len(b.audio))


def align(clips):
    shifts,hyp,verified = [],[],[]
    for a,b in combinations(clips,2):
        if a.recording!=b.recording:
            continue
        k = round(FS*(b.origin-a.origin))
        left,right = overlap(a,b,k)
        if right<=left:
            continue
        hyp.append((a.key,b.key))
        possible = []
        for q in range(k-4,k+5):
            lo,hi = overlap(a,b,q)
            if hi-lo<50*MS:
                continue
            x,y = a.audio[lo:hi],b.audio[lo-q:hi-q]
            if np.array_equal(x,y) and x.min()<x.max():
                possible.append(q)
        if len(possible)==1:
            verified.append((a,b,possible[0]))
            shifts.append(possible[0]-k)
    print('intersections',len(hyp),'files',len({k for ab in hyp for k in ab}),
          'verified',len(verified),'unresolved',len(hyp)-len(verified),
          'sample corrections',sorted(Counter(shifts).items()))
    return verified


def transfer(pairs,guard,onsets):
    extra = defaultdict(dict)
    contributing = 0
    for a,b,k in pairs:
        any_added = False
        for to,src,q in [(a,b,k),(b,a,-k)]:
            lo,hi = overlap(to,src,q)
            for i,t in enumerate(src.times[:1] if onsets else src.times):
                if lo+guard<=t+q<hi-guard:
                    extra[to.key][src.line,i] = t+q
                    any_added = True
        contributing += any_added
    return extra,contributing


def greedy(pred,truth,tol):
    # Chronological nearest, one-to-one, ties by truth order (#296).
    available = set(range(len(truth)))
    tp = 0
    for p in sorted(pred):
        legal = [(abs(p-truth[i]),i) for i in available if abs(p-truth[i])<=tol]
        if legal:
            _,i = min(legal)
            available.remove(i)
            tp += 1
    return tp,len(pred)-tp,len(truth)-tp


def audit(clips,pairs,guard_ms,kind):
    start = kind=='onsets'
    extra,n = transfer(pairs,guard_ms*MS,start)
    tol = (45 if start else 15)*MS
    counts = Counter()
    observed = Counter()
    filtered = Counter()
    totals = np.zeros((2,3),int)
    by_role = defaultdict(Counter)
    for c in clips:
        ref = c.times[:1] if start else c.times
        additions = list(extra[c.key].items())
        clean = []
        stats = Counter(files=1,references=len(ref),affected=int(bool(additions)),extra=len(additions))
        for key,u in additions:
            observed[key] += 1
            stats['inside_span' if c.times[0]<=u<=c.times[-1] else 'outside_span'] += 1
            if min(abs(u-t) for t in ref)>tol:
                stats['far_from_central'] += 1
                if all(abs(t-u)>tol for other,t in additions if key!=other):
                    clean.append(u)
                    filtered[key] += 1
        stats['isolated'] = len(clean)
        counts.update(stats)
        by_role[c.focal].update(stats)
        for j,events in enumerate(([u for _,u in additions],clean)):
            result = greedy(ref+events,ref,tol)
            assert result==(len(ref),len(events),0)
            totals[j] += result
    print('coverage',kind,guard_ms,'pairs',n,'extra IDs',len(observed),
          'isolated IDs',len(filtered),*sorted(counts.items()))
    if guard_ms==2:
        for role,sub in sorted(by_role.items()):
            print('role',kind,role,*sorted(sub.items()))
    scores = []
    for label,(tp,fp,fn) in zip(['union','isolated'],totals):
        precision,recall = tp/(tp+fp),tp/(tp+fn)
        f1 = 2*tp/(2*tp+fp+fn)
        assert tp==counts['references'] and fp==counts['extra' if label=='union' else 'isolated']
        print('score',kind,guard_ms,label,'TP FP FN',tp,fp,fn,'P R F1',
              *[f'{v:.8f}' for v in (precision,recall,f1)])
        scores.append(f1)
    return scores


def main(folder,table):
    for name,clips in inventory(folder,table).items():
        print('panel',name)
        pairs = align(clips)
        for guard in ((2,0,15) if name=='prefix' else (2,)):
            for kind in ('clicks','onsets'):
                scores = audit(clips,pairs,guard,kind)
                if guard==2 and kind=='clicks':
                    print('decision loss at least .02',bool(pairs) and 1-scores[0]>=.02)


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
