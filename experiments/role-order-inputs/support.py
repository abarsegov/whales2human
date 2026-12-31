"""Optimistic counts at every landmark on five T-5383 dates. No outcomes."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from hashlib import sha1,sha256
from itertools import product
from pathlib import Path
import csv
import io
import subprocess
import sys


def roster():
    key = "7b45cbd174a1681bd9d3fef89ee43f2fe42a7d70"
    raw = subprocess.check_output(["git","cat-file","blob",key])
    assert sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==key
    choices = {}
    for r in csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))):
        d = r["encounter"]
        if d in ("dm119","dm078","dm090","dm091","dm133"):
            choices[d] = sorted(x.split(":")[1] for x in r["views"].split() if x.startswith("S19A:"))
            assert choices[d][0]==d[2:]+"a"
    assert len(choices)==5 and sum(map(len,choices.values()))==11
    return choices


def integer(x):
    try:
        return int(F(x)) if F(x).denominator==1 else None
    except ValueError:
        return None


def tag_data(path,choices):
    raw = Path(path).read_bytes()
    assert sha256(raw).hexdigest()=="17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    by_tag = defaultdict(list)
    tags = {t for v in choices.values() for t in v}
    for i,r in enumerate(csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))):
        tag = r["Tag"].removeprefix("sw")
        if tag not in tags:
            continue
        f,w,k = [integer(r[z]) for z in ("Focal","Whale","IDN")]
        role = ("A" if f==w==1 and (k or 0)>0 else
                "B" if f==k==0 and (w or 0)>=2 else "?")
        ctx = (r["REC"].strip(),r["Bout"].strip())
        by_tag[tag].append((F(r["TsTo"]),i,role,k if role=="A" else w,ctx,r))
    assert set(by_tag)==tags
    return {k:sorted(v) for k,v in by_tag.items()}


def excluded():
    # Only for reproducing the published initial candidate denominator.
    def table(rev,path):
        key = {"tools/shared-clicks.csv":"ba595c1890613f6619598b8293ba375d1e04f14f",
               "experiments/s19a-rows/rows.csv":"7138223b62b4a8869ad4e5764afc3c8036bdc17a"}[path]
        # The cited revision can be on a separate branch. Pin the
        # verified blob itself, present in this branch's history.
        assert len(rev)==40
        s = subprocess.check_output(["git","cat-file","blob",key])
        assert sha1(b"blob "+str(len(s)).encode()+b"\0"+s).hexdigest()==key
        return csv.DictReader(io.StringIO(s.decode("utf-8-sig")))
    echoes = {899,900,901,902,3783,3784,3785,3786,3798,3799}
    bad = set(echoes)  # zero-based data indices
    for row in table("39df4cc25ff3271bc66df2bb73a8aa34e459c36d","tools/shared-clicks.csv"):
        if row["table"]=="S19A":
            bad.update(int(row[k])-2 for k in ("line","other_line"))
    for row in table("9a17c9e08387038e559216913ad1c80fe01b9b38","experiments/s19a-rows/rows.csv"):
        bad.add(int(row["line"])-2)
    return bad


def duplicated(rows,cast):
    def vector(r):
        n = integer(r["nClicks"])
        x = tuple(cast(F(r[f"ICI{i}"])) for i in range(1,min(n or 0,41)))
        return n,x,cast(F(r["Duration"]))
    vectors = [vector(r[-1]) for r in rows]
    lost = set()
    for j,(nj,y,dj) in enumerate(vectors):
        for i in range(j-1,-1,-1):
            dt = cast(rows[j][0])-cast(rows[i][0])
            if dt>cast(F(".15")):
                break
            ni,x,di = vectors[i]
            if ni==nj and ((dt==0 and di==dj) or
                           (x and max(abs(a-b) for a,b in zip(x,y))<=cast(F(".005")))):
                lost.update((i,j))
    return lost


def scan(rows,cast,bad):
    def end(start,row):
        n = integer(row["nClicks"])
        if n is None or not 2<=n<=41 or start<0:
            return None
        try:
            length = F(row["Duration"])
            gaps = [cast(F(row[f"ICI{k}"])) for k in range(1,n)]
        except ValueError:
            return None
        eps = cast(F(15,1000))
        if length<=0 or min(gaps)<eps or abs(cast(length)-sum(gaps))>eps:
            return None
        return start+sum(gaps)
    ts = [cast(r[0]) for r in rows]
    last = [end(t,r[-1]) for t,r in zip(ts,rows)]
    duplicate = duplicated(rows,cast)
    raw,loose,fixed = {},{},{}
    for i in range(3,len(rows)):
        four = rows[i-3:i+1]
        pattern = "".join(r[2] for r in four)
        if pattern not in ("BABA","ABBA"):
            continue
        label = int(pattern=="ABBA")
        key = (rows[i][1],label)
        anchor = ts[i]
        next_t = ts[i+1] if i+1<len(rows) else anchor+60
        native = anchor+1<=next_t and ts[i-3]>=anchor+1-30
        if native:
            raw[key] = last[i] is not None and rows[i][1] not in bad and i not in duplicate
        if len({r[4] for r in four})!=1 or not all(four[0][4]):
            continue
        if len({(r[2],r[3]) for r in four})!=2:
            continue
        if any(t is None for t in last[i-3:i+1]):
            continue
        if any(last[j]>=ts[j+1] for j in range(i-3,i)):
            continue
        ceiling = min(next_t,ts[i-3]+30)
        lower = last[i]
        if native and lower<anchor+1:
            fixed[key] = True
        if lower>=ceiling:
            continue
        lo,hi = F(lower)-F(anchor),F(ceiling)-F(anchor)
        assert lo>=0 and hi>lo
        witness = F(anchor)+(lo+hi)/2
        assert F(last[i])<witness<=F(next_t) and witness-30<=F(ts[i-3])
        assert sum(witness-30<=F(t)<witness for t in ts[i-3:i+1])==4
        loose[key] = (lo,hi)
    return raw,loose,fixed


def summarize(choices,windows):
    # Changes just after a lower or upper endpoint never add cases
    # beyond some common upper endpoint of all currently active cases.
    tags = {k for lst in choices.values() for k in lst}
    points = sorted({F(1)}|{hi for k in tags for z in windows[k].values() for lo,hi in z})
    all_options = {"primary":[[l[0]] for l in choices.values()],
                   "choice":list(choices.values()),
                   "pooled":[[tuple(l)] for l in choices.values()]}
    for label,options in all_options.items():
        designs = list(product(*options))
        for schedule in ("one_second","one_common","per_anchor"):
            times = {"one_second":[F(1)],"one_common":points,"per_anchor":[None]}[schedule]
            results = []
            for t in times:
                hist = {}
                for k in tags:
                    hist[k] = Counter(z[1] for z,span in windows[k].items()
                                      if t is None or any(lo<t<=hi for lo,hi in span))
                for combo in designs:
                    counts = []
                    for choice in combo:
                        if isinstance(choice,str):
                            choice = [choice]
                        counts.append(sum((hist[k] for k in choice),Counter()))
                    a,b = [sum(h[v] for h in counts) for v in range(2)]
                    mixed = sum(h[0]>0 and h[1]>0 for h in counts)
                    results.append((a,b,mixed,int(a>=10 and b>=10 and mixed>=3)))
            print(label,schedule,*(max(z) for z in zip(*results)))
    print("reference choices and delay witnesses",prod_len(choices),len(points))


def prod_len(choices):
    n = 1
    for v in choices.values():
        n *= len(v)
    return n


def main(path):
    choices = roster()
    data = tag_data(path,choices)
    raw = [Counter(),Counter()]
    windows = {}
    bad = excluded()
    initial = Counter()
    expected = {"119a":(2,4),"078a":(14,6),"090a":(25,6),"091a":(13,2),"133a":(1,2)}
    disagreements = Counter()
    for tag,rows in sorted(data.items()):
        exact,flt = [scan(rows,kind,bad) for kind in (F,float)]
        if tag.endswith("a"):
            initial.update(label for i,label in exact[0])
            for k,model in enumerate((exact,flt)):
                ok = Counter(label for (i,label),good in model[0].items() if good)
                assert (ok[0],ok[1])==expected[tag],(tag,k,ok)
                raw[k].update(ok)
        for k in range(3):
            disagreements[k] += len(set(exact[k])^set(flt[k]))
        cases = set(exact[1])|set(flt[1])
        windows[tag] = {z:[v[1][z] for v in (exact,flt) if z in v[1]] for z in cases}
        for j,v in enumerate((exact,flt)):
            implied = {z for z,(lo,hi) in v[1].items() if lo<1<=hi}
            assert implied==set(v[2])
    print("primary unfiltered",initial[0],initial[1])
    print("primary clean anchor BABA ABBA exact and float",*(h[k] for h in raw for k in range(2)))
    assert all(h==Counter({0:55,1:20}) for h in raw)
    print("raw free fixed eligibility disagreements",*(disagreements[k] for k in range(3)))
    for d,tags in choices.items():
        print("date",d,"BABA ABBA by tag in suffix order",
              *(sum(k==v for i,k in windows[tag]) for tag in tags for v in range(2)))
    print("columns: view policy, delay policy, max BABA, max ABBA, max mixed, any joint pass")
    for group in [choices,{d:v for d,v in choices.items() if d!="dm133"}]:
        print("dates",len(group))
        summarize(group,windows)


if __name__=="__main__":
    main(sys.argv[1])
