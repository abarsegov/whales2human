"""Summarize only the fixed retrospective S11 comparisons."""
import csv
import json
from pathlib import Path
from statistics import median

ROOT=Path(__file__).resolve().parent


def main():
    with (ROOT/'s11-table.csv').open(encoding='utf8',newline='') as src:
        rows=list(csv.DictReader(src))
    def select(a,c):
        return sorted([x for x in rows if x['arm']==a and x['case']==c],key=lambda x:int(x['draw']))
    def gain(r,k):
        return float(r[k])-float(r[k+'_ref'])
    def report(g):
        def mid(k):
            return median(float(x[k]) for x in g)
        out={'n':len(g),'called':sum(int(x['called']) for x in g),'prominence':mid('prominence')}
        if g[0]['axis']:
            out.update(axis=mid('axis'),rest=mid('rest'),
                       majority=sum(float(x['axis'])>.5*float(x['prominence'])+1e-12 for x in g))
        for k in ['phase','energy']:
            if g[0][k]:
                out[k]=[mid(k),median(gain(x,k) for x in g),mid(k+'_rank')]
        return out
    result={}
    for a in 'HDE':
        result[a]={c:report(select(a,c)) for c in
                   ('repeat','smooth','shuffle','regular','noise','receiver','earlier')}
        pairs=list(zip(select(a,'smooth'),select(a,'shuffle')))
        if len(pairs)!=16 or not all(x['draw']==y['draw'] for x,y in pairs):
            raise ValueError('matched sets')
        result[a]['phase_wins']=sum(gain(x,'phase')>gain(y,'phase')+1e-12 for x,y in pairs)
    result['H']['smooth_called']=report([x for x in select('H','smooth') if x['called']=='1'])
    print(json.dumps(result,allow_nan=False,indent=2))


if __name__=='__main__':
    main()
