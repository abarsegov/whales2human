"""FL123. Independent May implementation of the #3324 sound comparison."""
from collections import Counter
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import later
from coverage import earlier,table
from support import load_inputs

WIDTHS = (30,75)
GUARDS = (0,9,12)


def vector(v):
    z = v-np.mean(v)
    scale = np.linalg.norm(z)
    assert scale>0
    return z/scale


def pulse(y,w):
    i = 1000-w+int(np.argmax(abs(y[1000-w:1001+w])))
    if not y[i]:
        return None
    x = y[i-20:i+400]/abs(y[i])
    window = np.hanning(24)
    ref = x[:80]*np.r_[window[:12],np.ones(56),window[12:]]
    z = np.correlate(x,ref,'valid')
    f = abs(np.fft.rfft(x[8:72]*np.hanning(64),256))**2
    if z[0]<=0 or not f.sum():
        return None
    return z[80:340]/z[0],f[13:113]/f.sum()


def representation(data):
    z,p = [np.mean(values,axis=0) for values in zip(*data)]
    return z,vector(np.log(p+.0001))


def compare(q,ref):
    x,u = q
    y,v = ref
    scores = []
    for lag in range(-2,3):
        n = len(x)-abs(lag)
        i,j = max(lag,0),max(-lag,0)
        scores.append(float(vector(x[i:i+n])@vector(y[j:j+n])))
    return np.array([max(scores),u@v])


def features(rows,books,root,ids):
    import soundfile as sf
    from scipy.signal import resample_poly,sosfiltfilt,butter
    band = butter(4,(2500,20500),fs=50000,btype='bandpass',output='sos')
    inventory = {v['path']:v for v in table('inputs')}
    values,meta = {},{}
    for name in sorted(books):
        path = 'S04/'+name+'.flac'
        assert sha256((root/path).read_bytes()).hexdigest()==inventory[path]['sha256']
        audio,fs = sf.read(str(root/path))
        assert fs==60000 and audio.ndim==1
        marks = [(round(t*10**9),(ids[i],j)) for i,r in enumerate(rows) if r.rec==name
                 for j,t in enumerate(r.clicks,1)]
        for t,key in marks:
            room = min(abs(m-t) for m,k in marks if k!=key)/1e6
            n = round(t*fs/1e9)
            if n<1200 or n+1200>len(audio):
                continue
            clipped = int(np.max(abs(audio[n-120:n+540]))>=.999)
            meta[key] = (room,clipped)
            y = sosfiltfilt(band,resample_poly(audio[n-1200:n+1200],5,6))
            for w in WIDTHS:
                item = pulse(y,w)
                if item is not None:
                    values[key,w] = item
    return meta,values


def allowed(bank,key,w,g):
    meta,values = bank
    if (key,w) not in values:
        return False
    room,rail = meta[key]
    return g==0 or (not rail and room>=g)


def score(bank,key,own,rival,w):
    def desc(keys):
        return representation([bank[1][k,w] for k in keys])
    q = desc([key])
    a,b = compare(q,desc(own))-compare(q,desc(rival))
    return float(a),float(b),float(a/.28+b/.08)


def sequence(refs,line):
    return [(line,j) for j in range(1,len(refs[line].clicks)+1)]


def historical(rows,root,ids,refs,old):
    bank = features(rows,{refs[c].rec for c,k,b in old},root,ids)
    errors = []
    states = Counter()
    used = set()
    for v in table('results/sound_order'):
        if v['source']!='May':
            continue
        c,k,b,j,w,g = (int(v[x]) for x in ('C','k','B','j','width','guard'))
        assert (c,k,b) in old and j==1 and v['phone']=='0'
        targets = [(c,k),(b,j)]
        groups = []
        for t,side in zip(targets,'CB'):
            row = [q for q in sequence(refs,t[0]) if q!=t and allowed(bank,q,w,g)]
            groups.append(row)
            assert len(row)==int(v['n'+side])
            if t in bank[0]:
                room,rail = bank[0][t]
                assert rail==int(v['clipped_'+side]) and abs(room-float(v['room_'+side]))<1e-6
            else:
                assert not v['room_'+side] and not v['clipped_'+side]
        status = ('target' if not all(allowed(bank,t,w,g) for t in targets)
                  else 'few' if min(map(len,groups))<2 else 'ok')
        assert status==v['status']
        states[g,status] += 1
        used.add((c,k,b,w,g))
        if status=='ok':
            for i,side in enumerate('CB'):
                a = score(bank,targets[i],groups[i],groups[1-i],w)
                keys = ('pulse_'+side,'tone_'+side,side+'_margin')
                errors.extend(abs(u-float(v[col])) for u,col in zip(a,keys))
    assert len(used)==sum(states.values())==len(old)*6==78
    print('parent cells',len(used),'status counts',sorted(states.items()))
    print('component and margin comparisons',len(errors),'max error %.3g'%max(errors))
    assert max(errors)<=1e-6
    return bank


def decide(bank,t,prefix,exclude,guards,stress):
    results,perturbed = set(),set()
    for g in guards:
        for w in WIDTHS:
            if not allowed(bank,t,w,g):
                return 'target',False
            clean = [r for r in prefix if r not in exclude and allowed(bank,r,w,g)]
            own = [r for r in clean if r[0]==t[0]]
            rival = [r for r in clean if r[0]!=t[0]]
            if min(len(own),len(rival))<2:
                return 'few',False
            def classify(a,b):
                return int(np.sign(score(bank,t,a,b,w)[2]))
            results.add(classify(own,rival))
            if stress:
                for drop in clean:
                    perturbed.add(classify([q for q in own if q!=drop],[q for q in rival if q!=drop]))
    vote = 'listed' if results=={1} else 'rival' if results=={-1} else 'mixed'
    stable = stress and vote!='mixed' and results==perturbed
    return vote,stable


def inspect(bank,items,strict,guards):
    stress = strict and 0 not in guards
    summary = Counter()
    case = Counter()
    focus = []
    for b,a,k,h,has_next,selected in items:
        prefix = [(b,i) for i in range(1,k+1)]+[(a,i) for i in range(1,h+1)]
        marks = [('issue',(b,k))]+[('sign',(a,i)) for i in range(h-2,h+1)]
        if has_next:
            marks.append(('target',(b,k+1)))
        blocked = {t for _,t in marks}
        results = []
        for name,t in marks:
            vote,stable = decide(bank,t,prefix,blocked if strict else {t},guards,stress)
            results.append((vote,stable))
            summary[name,vote] += 1
            if stable:
                summary[name,'stable '+vote] += 1
            if selected:
                focus.append((name,t[1],vote,stable if stress else None))
        case['any vote'] += any(v in ('listed','rival') for v,s in results)
        case['all voted'] += all(v in ('listed','rival') for v,s in results)
        case['all listed'] += all(v=='listed' for v,s in results)
        if stress:
            case['all stable listed'] += all(v=='listed' and s for v,s in results)
    assert sum(v for (label,name),v in summary.items() if not name.startswith('stable'))==54
    print('withhold set',strict,'guards',guards)
    print('votes',sorted(summary.items()))
    print('cases',sorted(case.items()))
    print('B25 13/14',focus)


def main(args):
    sys.path.extend(args[5:])
    s,_,_ = load_inputs(args[:3])
    root = Path(args[3])
    rows = later.sheets(root,Path(args[4]))
    clips,bad = later.convert(s,rows)
    ids,refs,old,_,_ = earlier(rows,root)
    historical(rows,root,ids,refs,old)
    print('historical replay passed')
    items,names = [],set()
    for name in sorted(clips):
        for c in s.opportunities([clips[name]],set(),bad):
            if c.y is None:
                continue
            selected = (name,rows[c.b].line,rows[c.a].line)==('sw140b_Coda_25',13,14)
            items.append((ids[c.b],ids[c.a],c.k,c.h,c.y<.6,selected))
            names.add(name)
    assert len(items)==12 and len(names)==5 and sum(v[-1] for v in items)==1
    bank = features(rows,names,root,ids)
    for guards in ((9,12),(0,)):
        for strict in (True,False):
            inspect(bank,items,strict,guards)
    print('new checks finished')


if __name__=='__main__':
    main(sys.argv[1:])
