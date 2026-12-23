"""SR-02. python -IB stereo_pulse.py S07_FOLDER S19A_CSV."""
from collections import Counter,defaultdict
from pathlib import Path
import sys
import numpy as np
from scipy.signal import butter,sosfiltfilt,hilbert

sys.path.insert(0,str(Path(__file__).resolve().parent))
from stereo_reference import inventory,align,transfer,overlap,greedy,FS,MS
from caller_audio import measure_click

BAND = butter(4,(2000,24000),btype='bandpass',fs=FS,output='sos')


def pulse(signal,t):
    x = signal[t-50*MS:t+50*MS,0]
    assert len(x)==100*MS
    env = np.abs(hilbert(sosfiltfilt(BAND,x)))
    offset = np.argmax(env[48*MS:52*MS+1])-2*MS
    height = env[50*MS+offset]/max(np.median(env),1e-12)
    return bool(abs(offset)<=MS and height>=6),int(offset),height


def verified(signal,t):
    result,offset,height = pulse(signal,t)
    check = measure_click(signal,FS,t/FS)
    assert check is not None and round(check['time']*FS)==t+offset
    assert abs(height-check['snr'])<=1e-6*max(1,height)
    assert result == (abs(round(check['time']*FS)-t)<=MS and check['snr']>=6)
    return result


def main(folder,table):
    panels = inventory(folder,table)
    all_clips = panels['positive']
    joined = align(all_clips)
    # Never discard labels from the neighbour screen.
    known,_ = transfer(joined,0,False)
    support,_ = transfer(joined,80*MS,False)
    good = {c.line for c in panels['complete'] if np.diff(c.times).min()>=15*MS}
    print('screen total, clean, removed',len(all_clips),len(good),len(all_clips)-len(good))
    # Diagnose the coverage gate, without promoting any further edges.
    edges = {(a.key,b.key) for a,b,_ in joined}
    unresolved = Counter()
    for i,a in enumerate(all_clips):
        for b in all_clips[i+1:]:
            if a.recording!=b.recording or (a.key,b.key) in edges:
                continue
            lo,hi = overlap(a,b,round((b.origin-a.origin)*FS))
            if hi>lo:
                unresolved['short' if hi-lo<50*MS else 'other'] += 1
    print('check unresolved',dict(unresolved))
    ids,kept_ids = set(),set()
    stats = defaultdict(Counter)
    totals = np.zeros(3,int)
    for c in all_clips:
        if c.line not in good:
            continue
        signal = c.audio.astype(np.float64)/32768
        accepted = []
        cell = stats[c.focal]
        cell['files'] += 1
        cell['central'] += len(c.times)
        for key,t in support[c.key].items():
            if key[0] not in good:
                continue
            cell['interior'] += 1
            if any(abs(t-z)<=15*MS for z in c.times):
                continue
            if any(k!=key and abs(t-z)<=15*MS for k,z in known[c.key].items()):
                continue
            ids.add(key)
            cell['eligible'] += 1
            test = verified(signal,t)
            cell['early'] += pulse(signal,t-30*MS)[0]
            cell['late'] += pulse(signal,t+30*MS)[0]
            if test:
                accepted.append(t)
                kept_ids.add(key)
                cell['passes'] += 1
        cell['affected'] += int(bool(accepted))
        listing = sorted(c.times+accepted)
        assert min(np.diff(listing))>=15*MS
        result = greedy(listing,c.times,15*MS)
        assert result==(len(c.times),len(accepted),0)
        totals += result
    overall = Counter()
    for role,s in sorted(stats.items()):
        print('role',role,dict(s))
        overall.update(s)
    print('coverage total',dict(overall),'unique source IDs eligible, passing',len(ids),len(kept_ids))
    if not overall['eligible']:
        print('decision insufficient coverage')
        return
    tp,fp,fn = totals
    score = 2*tp/(2*tp+fp+fn)
    rates = np.array([overall[k] for k in ['passes','early','late']])/overall['eligible']
    difference = rates[0]-rates[1:].mean()
    print('score main, -30ms, +30ms, difference',*rates,difference)
    print('score TP FP FN F1',*totals,score)
    print('decision',bool(rates[0]>=.8 and difference>=.30 and 1-score>=.02))


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
