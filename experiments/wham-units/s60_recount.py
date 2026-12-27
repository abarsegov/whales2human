"""Independent S60 synthetic post-prediction recount. --toy reads no study files."""
from pathlib import Path
import argparse
import csv
import json
import math
import sys
import numpy as np
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from s57_clock import CASES as BASE, DEN, decision, recovery
CASES = BASE + ('Osc8','Grid8','Osc16','Grid16')
POS = ('Binary','PhaseBits')
SMOOTH = ('Oscillator','OnGrid','Osc8','Grid8','Osc16','Grid16')

def need(ok, message):
    if not ok:
        raise ValueError(message)

def integer_list(x):
    return isinstance(x,list) and all(type(v) is int for v in x)

def load(name):
    out = {}
    with (ROOT/name).open(encoding='utf-8') as f:
        for line in f:
            x=json.loads(line)
            r=x['row']
            need(type(r) is int and 0 <= r < 6656 and r not in out, name+': row')
            out[r]=x
    need(set(out)==set(range(6656)), name+': inventory')
    return out

def pairs(samples, offset, n):
    need(offset>=0 and len(samples)>=offset+2*n+1, 'pair bounds')
    return ([samples[offset+2*j+2]-samples[offset+2*j] for j in range(n)],
            [samples[offset+2*j+1]-samples[offset+2*j] for j in range(n)])

def gated(samples, phase, n, call, classify):
    if not call or not n:
        return 0
    lengths, first=pairs(samples,phase,n)
    if len(set(lengths)) != 1 or lengths[0] % 2:
        return 0
    return int(classify(lengths[0],first,0)=='yes')

def trajectory(draw, length, gain, ongrid):
    g=np.random.default_rng([26122760,draw,3])
    h=int(g.integers(2,6))
    phase=float(g.random())
    off=h+float(g.choice([-1,1]))*float(g.uniform(.10,.49))
    x=np.sin(2*np.pi*((h if ongrid else off)*np.arange(14)/14+phase))
    u=np.tanh(gain*x)
    u=u*(.14/np.sqrt(np.mean(u*u)))
    return np.rint(length*(.5+u)).astype(np.int64).tolist()

def verify():
    from s60_box import classify
    events=load('s60-events.jsonl')
    truths=load('s60-truth.jsonl')
    predictions=load('s60-predictions.jsonl')
    bykey={}
    calculated={}
    totals={c:[0,0,0] for c in POS+SMOOTH}
    for row in range(6656):
        e,t,p=events[row],truths[row],predictions[row]
        d,c=t['draw'],t['case']
        need(type(d) is int and 0<=d<512 and c in CASES, f'{row}: key')
        need((d,c) not in bykey, 'duplicate draw/case')
        bykey[d,c]=row
        s=e['samples']
        need(integer_list(s) and all(a<b for a,b in zip(s,s[1:])), f'{row}: samples')
        need((len(s)==0)==(c=='Noise'), f'{row}: emptiness')
        off,lab=t['offset'],t['labels']
        need(type(off) is int and off in ((-1,) if c in ('Shuffle','Noise') else (0,1)), f'{row}: offset')
        need(integer_list(lab) and ((len(lab)==14 and set(lab)<={0,1}) if c in POS else lab==[]), f'{row}: labels')
        tick=tuple(v*DEN for v in s)
        phase,n,labels,period,call,flat,score=decision(tick)
        expected=dict(phase=phase,n=n,labels=list(labels),period=period,call=call,flat=flat)
        for name,val in expected.items():
            need(p[name]==val, f'{row}: prediction {name}')
        need(math.isfinite(p['score']) and abs(p['score']-score)<=1e-8, f'{row}: score')
        gate=gated(s,phase,n,call,classify)
        need(p['gate']==gate, f'{row}: gate')
        event=dict(samples=s,offset=off,labels=lab)
        ok=(-1 if c=='Permuted' else recovery(event,tick,phase,n,labels,call) if c in POS else 1-call)
        gok=(-1 if c=='Permuted' else recovery(event,tick,phase,n,labels,gate) if c in POS else 1-gate)
        result=dict(draw=d,case=c,call=call,gate=gate,ok=ok,gok=gok)
        if off>=0:
            lengths,first=pairs(s,off,14)
            need(len(set(lengths))==1 and lengths[0]%2==0, f'{row}: planted period')
            for radius in (0,16,48,96):
                value=classify(lengths[0],first,radius)
                need(value in ('yes','no','edge'), 'classifier result')
                result['r'+str(radius)]=value
        else:
            result.update({f'r{r}':'na' for r in (0,16,48,96)})
        calculated[row]=result
        if c in totals:
            totals[c][0]+=1
            totals[c][1]+=ok if c in POS else call
            totals[c][2]+=gok if c in POS else gate
    need(set(bykey)=={(d,c) for d in range(512) for c in CASES}, 'draw/case inventory')
    for d in range(512):
        b=bykey[d,'Binary']
        bs,bo=events[b]['samples'],truths[b]['offset']
        bl,_=pairs(bs,bo,14)
        length=bl[0]
        for c in CASES:
            if c in ('Shuffle','Noise'):
                continue
            r=bykey[d,c]
            s,off=events[r]['samples'],truths[r]['offset']
            ls,first=pairs(s,off,14)
            need(off==bo and len(s)==len(bs) and ls==bl and
                 s[off:off+29:2]==bs[bo:bo+29:2] and s[0]==bs[0] and s[-1]==bs[-1], f'{d}/{c}: shared endpoints')
            if c in SMOOTH:
                gain=4 if c in ('Oscillator','OnGrid') else 8 if c.endswith('8') else 16
                need(first==trajectory(d,length,gain,c in ('OnGrid','Grid8','Grid16')), f'{d}/{c}: trajectory')
    seen=set()
    with (ROOT/'s60-records.csv').open(newline='',encoding='utf-8') as f:
        reader=csv.DictReader(f)
        need(set(('row','draw','case','call','gate','ok','gok','r0','r16','r48','r96'))<=set(reader.fieldnames or []), 'CSV columns')
        for record in reader:
            row=int(record['row'])
            need(row in calculated and row not in seen, 'CSV row')
            seen.add(row)
            for name,value in calculated[row].items():
                actual=int(record[name]) if isinstance(value,int) else record[name]
                need(actual==value, f'{row}: CSV {name}')
    need(seen==set(events), 'CSV inventory')
    counts='; '.join(f'{c} raw={v[1]}/{v[0]} gated={v[2]}/{v[0]}' for c,v in totals.items())
    print('PASS S60 6656 anonymous predictions, geometry, trajectories, records; '+counts)

def toy():
    s=[100]
    for x in [20,30]*7:
        s.extend([s[-1]+x,s[-1]+100])
    need(pairs(s,0,14)==([100]*14,[20,30]*7), 'toy pairs')
    need(gated(s,0,14,1,lambda L,a,r:'yes')==1, 'toy positive gate')
    need(gated(s,0,14,1,lambda L,a,r:'edge')==0, 'toy edge')
    need(gated(s,0,14,0,lambda *a: (_ for _ in ()).throw(ValueError('called')))==0, 'toy short circuit')
    bad=s.copy(); bad[-1]+=1
    need(gated(bad,0,14,1,lambda *a:'yes')==0, 'toy unequal')
    need(gated([0,20,101],0,1,1,lambda *a:'yes')==0, 'toy odd length')
    need(decision(())[3:]==(0,0,0,0.0), 'toy empty decision')
    need(trajectory(999,7200,8,False)==trajectory(999,7200,8,False), 'toy deterministic')
    print('PASS S60 fabricated pair geometry, gate rejection/short circuit, empty prediction, trajectory determinism; no study files read')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--toy',action='store_true')
    args=parser.parse_args()
    try:
        toy() if args.toy else verify()
    except (OSError,ValueError,KeyError,TypeError,IndexError,OverflowError) as exc:
        print('FAIL S60: '+str(exc),file=sys.stderr)
        return 1
    return 0
if __name__=='__main__':
    raise SystemExit(main())
