"""Compare A with its simultaneous substitute under the frozen later-campaign forecast."""
from collections import defaultdict
import math,random,sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
from bench import cases

NAMES = ('R','Q','QC','blend')


def losses(rows):
    return [math.fsum((r[k]-r['y'])**2 for r in rows) for k in NAMES]


def report(name,rows):
    if not rows:
        print(name,'empty')
        return None
    s = losses(rows)
    gains = [100*(1-v/s[0]) for v in s[1:]]
    d = gains[0]-gains[1]
    assert abs(d-100*math.fsum(r['contrast'] for r in rows)/s[0])<1e-9
    mae = [1000*math.fsum(abs(math.exp(r[k])-math.exp(r['y'])) for r in rows)/len(rows) for k in NAMES]
    print(name,len(rows),len({r['B'] for r in rows}),len({r['station'] for r in rows}),
          len({r['week'] for r in rows}),*(f'{v:.6f}' for v in [*gains,d,*mae]))
    return gains[0],d


def interval(rows,width):
    by = defaultdict(list)
    for r in rows:
        by[r['week']//width].append(r)
    blocks = [losses(by[k]) for k in sorted(by)]
    draw = random.Random(5150)
    samples = []
    for _ in range(20000):
        total = [sum(v) for v in zip(*draw.choices(blocks,k=len(blocks)))]
        samples.append(100*(total[2]-total[1])/total[0])
    samples.sort()
    result = samples[499],samples[19499]
    print('days blocks D interval',7*width,len(blocks),*(f'{v:.6f}' for v in result))
    return result


def run(rows):
    print('panel n distinct_B stations weeks, QA QC blend savings vs R (%), D (pp), MAE ms R QA QC blend')
    if not rows:
        print('no same-file substitutes')
        return
    ga,d = report('matched',rows)
    earliest = {}
    for r in sorted(rows,key=lambda r:(r['issue'],r['A'])):
        earliest.setdefault(r['B'],r)
    first = report('earliest',list(earliest.values()))
    three = [r for r in rows if r['separate']]
    apart = report('all_three',three)
    report('strong',[r for r in rows if r['peaks']])
    report('printed_by_64',[r for r in rows if not r['Alate'] and not r['Clate']])
    sites = sorted({r['station'] for r in rows})
    weeks = sorted({r['week'] for r in rows})
    advance = []
    for site in sites:
        report('station'+str(site),[r for r in rows if r['station']==site])
        rest = report('omit'+str(site),[r for r in rows if r['station']!=site])
        if rest:
            advance.append(rest[1])
    ci = [interval(rows,k) for k in (1,4)]
    if len(rows)<100 or len(weeks)<20 or len(sites)<4:
        verdict = 'insufficient matched opportunity'
    elif d<=0:
        verdict = 'A advantage failed on matched panel'
    elif (d>=1 and ga>0 and all(x>0 for x,y in ci) and min(advance)>0 and first[1]>0
          and len(three)>=30 and len({r['station'] for r in three})>=3 and apart[1]>0):
        verdict = 'exploratory A advantage'
    else:
        verdict = 'A advantage unresolved'
    print('decision',verdict)
    print('intervals inside one point',*[lo>=-1 and hi<=1 for lo,hi in ci])
    for week in weeks:
        report('week'+str(week),[r for r in rows if r['week']==week])


if __name__=='__main__':
    run(cases())
