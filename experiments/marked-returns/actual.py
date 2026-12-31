"""Fixed T-380 forward issues with an offline S01/S19A coverage check."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from contextlib import redirect_stdout
import csv
from decimal import Decimal as D, InvalidOperation
import hashlib
import io
import math
from pathlib import Path
from statistics import mean
import subprocess
import sys
from tempfile import TemporaryDirectory


AUDIT = {"birth_labels.py":"58b4d2ea41e626c40da15c147d33da8638a31188",
         "match_latency.py":"ba62f80e565d71bad7bb878456e5b6a8753c1b73",
         "match_latency_audit.py":"dcc043f972d017e46a255436f2e226e5815dc397"}
FAULTS = "7138223b62b4a8869ad4e5764afc3c8036bdc17a"
PAIRS = "e53c56648399f475e24362a5442157bb6596e90f"
LEDGER = "ff448825d7f8a1becfbc53b8f15a1e0e86cfb145fd70f72e6dc5366585770bbb"
EPS = D(".001")
PAD = 2*EPS


def blob(pin):
    data = subprocess.check_output(["git","cat-file","blob",pin])
    assert hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()==pin
    return data


def imports():
    # Keep the exact reviewed source bytes, including upstream cutoff tests.
    with TemporaryDirectory() as tmp:
        for name,pin in AUDIT.items():
            (Path(tmp)/name).write_bytes(blob(pin))
        sys.path.insert(0,tmp)
        import match_latency_audit as a
        assert Path(a.__file__).parent==Path(tmp)
        sys.path[:] = [v for v in sys.path if v!=tmp]
    return a


def flags():
    def table(key):
        return csv.DictReader(io.StringIO(blob(key).decode("utf-8-sig")))
    bad = {int(r["line"]) for r in table(FAULTS)}
    paired = {int(r[k]) for r in table(PAIRS) if r["table"]=="dialogues" for k in ("line","other_line")}
    assert len(bad)==76
    return bad,paired


def forward(s01,s19):
    a = imports()
    m = a.m
    source = m.read_s01(s01)
    assert m.sha256(s19)==a.RETAGGED
    recs = m.s01_groups(source,{tag:("dev",day) for tag,day in m.DEV.items()})
    with redirect_stdout(io.StringIO()) as log:
        checked = a.forward(recs)
    assert LEDGER in log.getvalue()
    scores,opened,keys = [],[],[]
    for (_,date,rec),calls,stop in a.clean(recs):
        roles = a.group(calls,lambda c:c.role)
        for c in calls:
            t = c.end+.5
            if not c.ok or t>stop:
                continue
            for role,item in a.issue(calls,c,t,Counter()).items():
                nxt = next((x for x in roles[role] if t<=x.start<=c.end+10),None)
                keys.append((c.row,item["rows"][1],item["rows"][2],nxt.row if nxt else 0,item["match"]))
                row = dict(item,date=date,rec=rec,t=t,u=c.end,stop=stop,
                           aid=c.row,pid=item["rows"][1],role=role,x=nxt)
                if nxt:
                    latency = nxt.start-c.end
                    row.update(y=math.log(latency),latency=latency,rows=item["rows"]+(nxt.row,))
                    scores.append(row)
                else:
                    opened.append(row)
    digest = hashlib.sha256("".join("%d,%d,%d,%d,%d\n"%k for k in sorted(keys)).encode()).hexdigest()
    assert digest==LEDGER
    assert [o["rows"] for o in scores]==[o["rows"] for o in checked]
    assert all(o["features"]==r["features"] and o["y"]==r["y"] for o,r in zip(scores,checked,strict=True))
    n = len({r["x"].row for r in scores})
    assert (len(scores),len(opened),n)==(598,658,397)
    prediction = []
    folds = m.score_lodo(scores,predictions=prediction)
    assert len(folds)==7
    loss = [mean(r[k] for r in folds.values()) for k in (0,1)]
    assert abs(loss[0]-.53126503)<1e-8 and abs(loss[1]-.53285994)<1e-8
    for r,b,f in prediction:
        r.update(base=b,full=f)
    print("forward keys",digest)
    print("decisions scored targets unresolved losses",len(keys),len(scores),n,len(opened),*(f"{v:.10f}" for v in loss))
    with Path(s19).open(encoding="utf-8-sig",newline="") as f:
        retag = dict(enumerate(csv.DictReader(f),2))
    return scores,opened,dict(enumerate(source,2)),retag


def number(v):
    try:
        x = D(v or "")
        if x.is_finite():
            return x
    except (TypeError,InvalidOperation):
        pass
    return None


def role(row):
    return number(row["Whale"])


def block(row):
    return tuple(row[k].strip() for k in ("Tag","REC","Bout"))


def triple(rows,left):
    out = {}
    for i,r in rows.items():
        tag = r["REC"][:6] if left else r["Tag"]
        t,a,b = [number(r[k]) for k in ("TsTo","ICI1","ICI2")]
        if None not in (t,a,b) and min(a,b)>0:
            out[i] = tag,t,a,b
    return out


def join(one,two,shift):
    slots = defaultdict(list)
    for j,(tag,t,a,b) in two.items():
        slots[tag].append((t,j))
    for s in slots.values():
        s.sort()
    ab,ba = [],[]
    buckets = defaultdict(list)
    for i,(tag,t,a,b) in one.items():
        t += shift
        buckets[tag,int(t*1000)].append((i,t,a,b))
        seq = slots[tag]
        for _,j in seq[bisect_left(seq,(t-EPS,)):bisect_right(seq,(t+EPS,10**8))]:
            _,_,x,y = two[j]
            if max(abs(a-x),abs(b-y))<=EPS:
                ab.append((i,j))
    for j,(tag,t,a,b) in two.items():
        for k in range(int(t*1000)-2,int(t*1000)+3):
            for i,u,x,y in buckets[tag,k]:
                if abs(u-t)<=EPS and abs(x-a)<=EPS and abs(y-b)<=EPS:
                    ba.append((i,j))
    assert sorted(ab)==sorted(ba)
    l,r = Counter(i for i,j in ab),Counter(j for i,j in ab)
    return {i:j for i,j in ab if l[i]==r[j]==1}


def anchor(o,links,source,retag,bad):
    i,j = o["aid"],o["pid"]
    if i not in links or j not in links:
        return "absent",None
    if {links[i],links[j]} & bad:
        return "fault",None
    a,p = (retag[links[k]] for k in (i,j))
    if any(role(source[k]) is None or role(source[k])!=role(retag[links[k]]) for k in (i,j)):
        return "role",None
    key = block(a)
    if block(p)!=key or any(v.lower() in ("","na","nan","none") for v in key):
        return "block",None
    return "ok",key+(role(p),)

def clicks(raw):
    n = number(raw["nClicks"])
    t = number(raw["TsTo"])
    if n is None or t is None or n<1 or n!=int(n):
        return []
    ans = [t]
    for k in range(1,int(n)):
        g = number(raw.get("ICI"+str(k)))
        if g is None:
            break
        ans.append(ans[-1]+g)
    return ans


def screens(source,retag,bad):
    starts,marks,intervals = defaultdict(list),defaultdict(list),defaultdict(list)
    for r in source.values():
        tag = r["REC"][:6]
        t = number(r["TsTo"])
        if t is not None:
            starts[tag].append(t)
        c = clicks(r)
        if c:
            marks[tag].extend(c)
            intervals[tag,role(r)].append((c[0],c[-1]))
    for seq in list(starts.values())+list(marks.values()):
        seq.sort()
    def close(seq,t):
        i = bisect_left(seq,t-PAD)
        return i<len(seq) and seq[i]<=t+PAD
    def check(i,r):
        tag = r["Tag"]
        times = clicks(r)
        if i in bad:
            return "fault"
        if len(times)!=number(r["nClicks"]) or not 3<=len(times)<=12:
            return "incomplete-or-count"
        if any(not D(".02")<=y-x<=D("1.5") for x,y in zip(times,times[1:])):
            return "gap"
        if tag=="sw106a" and times[-1]>30625:
            return "tag-stop"
        if close(starts[tag],times[0]):
            return "known-start"
        if any(close(marks[tag],t) for t in times[:3]):
            return "shared-mark"
        if any(times[0]<=hi and times[-1]>=lo for lo,hi in intervals[tag,role(r)]):
            return "role-overlap"
        return "pass"
    return {i:check(i,r) for i,r in retag.items()}


def gather(scores,opened,source,retag):
    bad,paired = flags()
    earlier,later = triple(source,True),triple(retag,False)
    data = scores+opened
    for delta in (-30,30,0):
        links = join(earlier,later,delta)
        good = sum(anchor(o,links,source,retag,bad)[0]=="ok" for o in data)
        print("joins",delta,len(links),"decision anchors",good)
        if delta:
            assert good==0
    reason = screens(source,retag,bad)
    slots = defaultdict(list)
    for i,r in retag.items():
        t = number(r["TsTo"])
        if t is not None:
            slots[block(r)+(role(r),)].append((t,i))
    for seq in slots.values():
        seq.sort()
    for name,panel in (("scored",scores),("unresolved",opened)):
        failures,seen,allrows = Counter(),Counter(),set()
        for o in panel:
            state,k = anchor(o,links,source,retag,bad)
            failures[state] += 1
            o.update(eligible=state=="ok",raw=[],buffered=[],extra=[],
                     clean=not {o["aid"],o["pid"]}.intersection(paired))
            if k is None:
                continue
            assert k[-1]==number(o["role"])
            t = D(str(o["t"]))
            end = min(D(str(o["u"]))+10,D(str(o["stop"])))
            x = D(str(o["x"].start)) if o["x"] else D("Infinity")
            seq = slots[k]
            obs = seq[bisect_left(seq,(t,)):bisect_right(seq,(end,10**9))]
            o["raw"] = [(v,i) for v,i in obs if v<x]
            o["buffered"] = [(v,i) for v,i in obs if t+PAD<=v<=x-PAD]
            for v,i in o["buffered"]:
                seen[reason[i]] += 1
                allrows.add(i)
                if reason[i]=="pass":
                    o["extra"].append((v,i))
            direct = sorted((v,i) for v,i in seq if v>=t+PAD and v<=end and
                            (not o["x"] or x-v>=PAD) and reason[i]=="pass")
            assert direct==o["extra"]
        print(name,"anchors",sorted(failures.items()))
        print(name,"buffered hits",sorted(seen.items()),"distinct",sorted(Counter(reason[i] for i in allrows).items()))
        def counts(sub):
            return (len(sub),sum(o["eligible"] for o in sub),*(q for key in ("raw","buffered","extra")
                    for q in (sum(bool(o[key]) for o in sub),len({i for o in sub for v,i in o[key]}))))
        print(name,"n anchored raw rows buffered rows extra rows",*counts(panel))
        for label,subset in [("role1",[o for o in panel if number(o["role"])==1]),
                             ("unpaired",[o for o in panel if o["clean"]])]:
            print(name,label,*counts(subset))
        for day in sorted({o["date"] for o in panel}):
            print("date",name,day,*counts([o for o in panel if o["date"]==day]))
        for i in sorted(allrows):
            rowset = [o for o in panel if any(j==i for v,j in o["buffered"])]
            print("detail",name,i,reason[i],len(rowset),min(o["aid"] for o in rowset),
                  "role1",role(retag[i])==1)
    return reason


def score(scores,key):
    by = defaultdict(list)
    for o in scores:
        y = math.log(float(o[key][0][0])-o["u"]) if key and o[key] else o["y"]
        value = (o["base"]-y)**2-(o["full"]-y)**2
        assert abs(value-(o["base"]-o["full"])*(o["base"]+o["full"]-2*y))<1e-12
        by[o["date"]].append(value)
    days = [mean(by[k]) for k in sorted(by)]
    print("gain",key or "original",f"{mean(days):.10f}","dates",*(f"{g:.8f}" for g in days))
    return mean(days)


def main(s01,s19):
    assert __debug__
    scores,opened,left,right = forward(Path(s01),Path(s19))
    gather(scores,opened,left,right)
    original = score(scores,None)
    assert abs(original+.00159491)<1e-8
    score(scores,"buffered")
    score(scores,"extra")


if __name__=="__main__":
    main(*sys.argv[1:])
