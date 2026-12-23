"""WY-13. Same arguments as WY-09."""
from collections import Counter,defaultdict
from dataclasses import replace
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from outside_minute import load, catalogue, dataset, role, start, keep, table, infer, eligible


def compare(train,test,split=False):
    counts = Counter(x.day for x in test)
    pieces = defaultdict(float)
    h,c,minimum = 0.,0.,len(train)
    for x in test:
        sample = [r for r in train if eligible(x,r)]
        minimum = min(minimum,len(sample))
        assert sample
        _,q,p = infer(x,sample)[0]
        weight = 1/(len(counts)*counts[x.day])
        a,b = weight*(x.target-q)**2,weight*(x.target-p)**2
        h += a
        c += b
        pieces[x in inside,x.cue] += a-b
    print('train test dates min',len(train),len(test),len(counts),minimum,
          'history cue gain pct',round(h,8),round(c,8),round(100*(1-c/h),7))
    assert abs(sum(pieces.values())-(h-c))<1e-12
    if split:
        for key in sorted(pieces):
            print('inside cue contribution',*key,round(pieces[key],8))
    return h-c,100*(1-c/h)


file,repo,csv,*paths = map(Path,sys.argv[1:])
rows,tracks = load(repo,csv,*paths)
data,restricted = [],[]
for x in dataset(rows,tracks,catalogue(file)):
    marks = [(start(r)-x.a,role(r)) for r in rows[x.tag] if keep(x.tag,r) and role(r) in ('own','outside')]
    u = replace(x,target=int(any(60<=s<300 and w=='own' for s,w in marks)))
    data.append(u)
    if any(s<0 for s,_ in marks) and any(s>=300 for s,_ in marks):
        restricted.append(u)
inside = set(restricted)
assert table(data)==[99,16,3,8] and table(restricted)==[31,9,2,4]
a,pa = compare(data,data,True)
b,_ = compare(data,restricted)
c,_ = compare(restricted,data)
d,pd = compare(restricted,restricted)
assert abs(pa-13.4105806)<1e-6 and abs(pd-.0077512)<1e-6
for name,u,v in [('test first',a-b,b-d),('train first',c-d,a-c),
                 ('mean',(a-b+c-d)/2,(b-d+a-c)/2)]:
    assert abs(u+v-(a-d))<1e-12
    print(name,'loss from test and training',round(u,8),round(v,8),
          'larger','test' if u>v else 'training' if v>u else 'tie')
