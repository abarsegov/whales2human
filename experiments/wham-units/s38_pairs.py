"""Descriptive paired counts for S38, with no change to the decision rule."""
import sys,csv,json,math
from pathlib import Path
from hashlib import sha256
from collections import defaultdict
ROOT=Path(__file__).resolve().parent
CASES=('Binary','M0','M2','Uniform','Random','Drift','Wave','Spin','Noise','Flip')
ARMS=('H-G','HR-G','D-G','P','Oracle')
VIEWS=('A','B','E','F')


def table(key):
    return ROOT/('s38-'+key+'.csv')


def read(key):
    with table(key).open(encoding='utf8',newline='') as f:
        return list(csv.DictReader(f))


def link(a,b):
    return (len(a&b),len(a-b),len(b-a),24-len(a|b))


def main():
    if not __debug__:
        raise RuntimeError('Assertions required')
    ledger=json.loads((ROOT/'s38-ledger.json').read_text())
    for key in ('summary','results','quality','gates'):
        assert sha256(table(key).read_bytes()).hexdigest()==ledger['outputs'][table(key).name]
    rows=read('results')
    assert len(rows)==4080
    lookup={(int(r['draw']),r['case'],r['arm'],r['view']):r for r in rows}
    assert len(lookup)==len(rows)
    sums={(r['arm'],r['case']):r for r in read('summary')}
    assert len(sums)==50
    out=[]
    threshold=math.log(100)
    for case in CASES:
        def fitted(arm):
            return {d for d in range(24) if all(int(lookup[d,case,arm,v]['detected']) for v in VIEWS)}
        def calls(arm,name):
            return {d for d in range(24) if any(int(lookup[d,case,arm,v][name]) for v in VIEWS)}
        h=fitted('H-G')
        p=fitted('P')
        old=calls('H-G','call')
        new=calls('H-G','transfer')
        assert len(h)==int(sums['H-G',case]['all_detected'])
        assert len(p)==int(sums['P',case]['all_detected'])
        assert len(old)==int(sums['H-G',case]['any_call'])
        assert len(new)==int(sums['H-G',case]['any_transfer'])
        both,h_only,p_only,neither=link(h,p) if case in CASES[:4] else ('',)*4
        x,y,z,u=link(old,new)
        selected=[r for r in rows if r['case']==case and r['arm']=='H-G' and int(r['eligible'])]
        assert len(selected)==int(sums['H-G',case]['views_eligible'])
        beats=[r for r in selected if float(r['vs_fair'])>=threshold]
        shift={i for i,r in enumerate(beats) if float(r['vs_shift'])<threshold}
        wave={i for i,r in enumerate(beats) if float(r['vs_wave'])<threshold}
        lost={i for i,r in enumerate(beats) if not int(r['transfer'])}
        assert shift|wave<=lost
        transferred=[r for r in selected if int(r['transfer'])]
        assert len(beats)-len(lost)==len(transferred)==int(sums['H-G',case]['views_transfer'])
        out.append(dict(case=case,both_detected=both,H_only=h_only,P_only=p_only,neither_detected=neither,
                        both_calls=x,prefix_only=y,transfer_only=z,neither_call=u,eligible_views=len(selected),
                        beat_fair=len(beats),failed_shift=len(shift),failed_wave=len(wave),failed_both=len(shift&wave),
                        failed_either=len(shift|wave),failed_other_only=len(lost-(shift|wave)),transfers=len(transferred)))
    quality=defaultdict(lambda:[0]*5)
    for r in read('quality'):
        dest=quality[r['case'],r['region']]
        for j,k in enumerate(('events','matched','missed','extra','wrong')):
            dest[j]+=int(r[k])
    measured=[]
    for c in CASES:
        for region in ('Bridge','Future'):
            total,match,missed,extra,wrong=quality[c,region]
            assert total==match+missed and 0<=wrong<=match
            measured.append(dict(case=c,region=region,events=total,matched=match,missed=missed,extra=extra,wrong=wrong))
    for name,items in [('pairs',out),('measurement',measured)]:
        # This script may also be run against the archived tables to check them.
        if not table(name).exists():
            with table(name).open('x',encoding='utf8',newline='') as f:
                w=csv.DictWriter(f,fieldnames=tuple(items[0]),lineterminator='\n')
                w.writeheader()
                w.writerows(items)
        assert read(name)==[{k:str(v) for k,v in row.items()} for row in items]
    print('PASS paired draw, competitor, and acoustic measurement totals')


if __name__=='__main__':
    main()
