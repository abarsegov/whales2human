"""Check all S14 summary decisions directly from the exported table."""
import csv
from hashlib import sha256
import json
from pathlib import Path
from statistics import median
import sys

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s14_check import require,ARMS,TEST


def main():
    report=json.loads((ROOT/'s14-ledger.json').read_text())
    for name,key in [('s14-table.csv','table'),('s14-picks.json','seal'),('s14-limits.json','limits')]:
        require(sha256((ROOT/name).read_bytes()).hexdigest()==report[key],name)
    raw=json.loads((ROOT/'s14-picks.json').read_text())
    limits=json.loads((ROOT/'s14-limits.json').read_text())
    with (ROOT/'s14-table.csv').open(encoding='utf8',newline='') as f:
        rows=list(csv.DictReader(f))
    require(limits==report['thresholds'] and len(raw)==len(rows)==1743,'size or limits')
    for r,p in zip(rows,raw):
        for k,v in p.items():
            expected=' '.join(map(str,v)) if isinstance(v,list) else str(v)
            require(r[k]==expected,'sealed field')
        require(float(r['threshold'])==limits[r['arm']],'threshold')
    for arm in ARMS:
        result=report['summary'][arm]
        g={c:{int(r['draw']):r for r in rows if int(r['draw'])>=19 and r['arm']==arm
              and r['case']==c} for c in TEST}
        called={c:{i for i,r in x.items() if r['picks']} for c,x in g.items()}
        require(result['calls']=={c:len(v) for c,v in called.items()},'pick counts')
        counts=[]
        passed=set(range(19,43))
        conditions={'noise':len(called['noise'])<=3,'flat':len(called['flat'])<=3}
        for suffix in ('','_B','_early'):
            s,b='sharp'+suffix,'broad'+suffix
            good={i for i,r in g[s].items() if float(r['f1'])>=.8}
            paired=good-called[b]
            passed &= good
            conditions[s]=len(good)>=20
            conditions[b]=len(called[b])<=3
            conditions[s+'_joint']=len(paired)>=20
            def vals(c,k):
                return [float(r[k]) for r in g[c].values()]
            fast,slow=vals(s,'auc'),vals(b,'auc')
            high=sum(v>=.8 for v in fast)
            counts.append(high)
            require(result['views'][s]==dict(auc=median(fast),high=high,slow_auc=median(slow),
                    slow_high=sum(v>=.8 for v in slow),f1=median(vals(s,'f1')),ok=len(good),
                    joint=len(paired)),'view results')
        conditions['stable']=len(passed)>=20
        require(result['stable']==len(passed) and result['ranking']==(min(counts)>=20) and
                result['detection']==all(conditions.values()) and
                set(result['failed'])=={k for k,v in conditions.items() if not v},'decision')
    print('All seven compiled summaries, ranks and gates verified against the seal')


if __name__=='__main__':
    main()
