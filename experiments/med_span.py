"""T-2360 local span sensitivity to the Mediterranean duplicate rule. Pure Python."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
import hashlib
import math
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE),str(HERE/"local-file-span")]
from med_pairs import groups, reconstruct, read, day, intervals, UNRESOLVED
import run as ref


def mean(seq):
    valid = [x for x in seq if x is not None]
    return sum(valid,F(0))/len(valid) if valid else None


def file_score(annotations):
    blocks = []
    counts = Counter()
    for i in range(0,len(annotations)-11,12):
        w = annotations[i:i+12]
        positions = defaultdict(list)
        for j,(num,kind,n,v) in enumerate(w):
            if v is not None:
                positions[kind,n].append(j)
        answers = []
        for (k,s),(l,t) in combinations(positions.items(),2):
            if k[0]==l[0] or k[1]==l[1]:
                continue
            if max(s[0],t[0]) >= min(s[-1],t[-1]):
                continue
            def sign(pos):
                a,b = w[pos[0]][-1],w[pos[-1]][-1]
                return int(b>a)-int(b<a)
            z = sign(s)*sign(t)
            answers.append(z+1)
        if answers:
            counts.update(answers)
            blocks.append(F(sum(answers),2*len(answers)))
    return (mean(blocks),len(blocks),counts[2],counts[0],counts[1])


def via_ref(file, rows):
    panel = ref.scan({file:list(rows)},False)[0]["primary"]
    scores = [F(sum(s),2*len(s)) for s in panel.values()]
    cnt = Counter(a for s in panel.values() for a in s)
    return (mean(scores),len(scores),cnt[2],cnt[0],cnt[1])


class Record:
    def __init__(self,path):
        raw = read(path,"S28M")
        analysed = read(path,"S782M")
        assert hashlib.sha256(Path(ref.__file__).read_bytes()).hexdigest() == (
            "b3e80d85638590b3dbd3584787aac196b7ec19af7db5e8fdf9b7058ce730f3f9")
        self.ref = ref.load(path/"S782M.csv")[0]
        self.rows = defaultdict(list)
        self.by_day = defaultdict(list)
        self.location = {}
        for row in analysed:
            key = (day(row),row["loc"],row["file"])
            number, n = int(row["codanum"]),int(row["nclicks"])
            assert number not in self.location
            self.location[number] = key
            label = row["codatype"]
            span = None
            if row["codacontam"]=="clean" and label not in ("NA","") and 3<=n<=10:
                x = intervals(row)
                if all(u.is_finite() and u>0 for u in x):
                    span = sum(x)
            self.rows[key].append((number,label,n,span))
        for key in self.rows:
            self.rows[key].sort()
            self.by_day[key[0]].append(key)
        self.matches = sorted(reconstruct(groups(raw)))
        assert len(self.matches)==33
        self.standard = {key:self.one(key,set()) for key in self.rows}

    def one(self,key,removed):
        result = file_score([x for x in self.rows[key] if x[0] not in removed])
        other = via_ref(key,[x for x in self.ref[key] if x.number not in removed])
        assert result == other
        return result

    def on_day(self,d,changes):
        regions = defaultdict(list)
        counts = [0]*4
        for k in self.by_day[d]:
            score,*nums = changes.get(k,self.standard[k])
            regions[k[1]].append(score)
            counts = [x+y for x,y in zip(counts,nums)]
        return (mean(mean(l) for l in regions.values()),*counts)

    def rebuild(self,remove):
        changed = {key:self.one(key,remove) for key in {self.location[x] for x in remove}}
        parts = [self.on_day(d,changed) for d in self.by_day]
        scores = [p[0] for p in parts if p[0] is not None]
        return (mean(scores),len(scores),*(sum(x) for x in list(zip(*parts))[1:]))


def calibrate(r):
    higher = {b for a,b,t in r.matches}
    lower = {a for a,b,t in r.matches}
    tight = {b for a,b,t in r.matches if t=="sure"}
    print("label removed dates blocks agree opposite tie date_mean")
    for name, remove in [("raw",set()),("higher",higher),("lower",lower),
                         ("tight_higher",tight),("both",higher|lower)]:
        score,dates,blocks,yes,no,tie = r.rebuild(remove)
        print(name,len(remove),dates,blocks,yes,no,tie,f"{float(score):.9f}")
        if name=="raw":
            assert (dates,blocks,yes,no,tie)==(47,119,101,98,0)
            assert round(float(score),8)==.46530339
        if name=="higher":
            assert round(float(score)*100,2)==47.54

def bounds(r, model):
    family = defaultdict(list)
    pairs = r.matches.copy()
    if model == "optional":
        pairs += [(a,b,"uncertain") for a,b in sorted(UNRESOLVED)]
    assert len({n for a,b,_ in pairs for n in (a,b)}) == 2*len(pairs)
    for a,b,kind in pairs:
        file = r.location[a]
        assert file == r.location[b]
        family[file].append((a,b,kind))
    moving = {key[0] for key in family}
    assert len(moving) == len(family) == 7
    print(model,"first ID in file, local choices, date outcomes")
    layers = []
    for file, group in sorted(family.items()):
        ways = Counter()
        witness = {}
        if model=="file":
            decisions = [tuple(row[k] for row in group) for k in (0,1)]
        else:
            decisions = product(*[(a,b,None) if model=="optional" and tag!="sure" else (a,b)
                                  for a,b,tag in group])
        for choice in decisions:
            remove = set(choice)-{None}
            value = r.on_day(file[0],{file:r.one(file,remove)})
            ways[value] += 1
            witness.setdefault(value,remove)
        print(min(x[0] for x in r.rows[file]),sum(ways.values()),len(ways))
        layers.append([(v,n,witness[v]) for v,n in ways.items()])
    fixed = [r.on_day(d,{}) for d in r.by_day if d not in moving]
    values = Counter()
    samples = {}
    for selections in product(*layers):
        parts = fixed+[item[0] for item in selections]
        scores = [x[0] for x in parts if x[0] is not None]
        result = (mean(scores),len(scores),*(sum(col) for col in list(zip(*parts))[1:]))
        values[result] += math.prod(item[1] for item in selections)
        samples.setdefault(result,set().union(*(item[2] for item in selections)))
    expected = {"file":2**7,"pair":2**33,"optional":2**26*3**10}[model]
    assert sum(values.values())==expected
    print(model,"assignments",expected,"joint aggregates",len(values))
    print("dates min max",min(z[1] for z in values),max(z[1] for z in values),
          "blocks min max",min(z[2] for z in values),max(z[2] for z in values))
    print("insufficient support",sum(n for z,n in values.items() if z[1]<20 or z[2]<80),
          "supported and above .5",sum(n for z,n in values.items()
                                        if z[1]>=20 and z[2]>=80 and z[0]>F(1,2)))
    for label,op in (("low",min),("high",max)):
        endpoint = op(values)
        score,dates,blocks,yes,no,tie = endpoint
        witness = samples[endpoint]
        assert r.rebuild(witness)==endpoint
        assert len(witness) >= 26
        print(model,label,score,f"{float(score):.9f}","dates blocks agree opposite tie",
              dates,blocks,yes,no,tie,"multiplicity",sum(n for z,n in values.items() if z[0]==score))
    assert all(z[1]>=20 and z[2]>=80 and z[0]<=F(1,2) for z in values), "replay full decision"

if __name__ == "__main__":
    r = Record(Path(sys.argv[2]))
    if sys.argv[1]=="calibrate":
        calibrate(r)
    elif sys.argv[1]=="representatives":
        bounds(r,"file")
        bounds(r,"pair")
    elif sys.argv[1]=="optional":
        bounds(r,"optional")
    else:
        raise ValueError("unknown mode")
