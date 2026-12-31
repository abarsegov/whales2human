"""Reconstruct offers, histories and targets on the same seven T-380 dates."""
from bisect import bisect_left
from collections import Counter, defaultdict
from contextlib import redirect_stdout
import hashlib
import io
from itertools import accumulate, product
import math
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import actual as a
import weighting as w


POLICIES = list(product(("omit","listed","add"),("omit","six","five")))


def build(audit,source):
    m = audit.m
    recs = m.s01_groups(source,{tag:("dev",day) for tag,day in m.DEV.items()})
    orig = {c.row:c for calls in recs.values() for c in calls if c.row in (52,129,3514)}
    assert [orig[i].n for i in (52,129,3514)]==[21,20,6]
    def restore(i,key):
        c = orig[i]
        gaps = c.gaps.copy()
        if key=="add":
            if i==52:
                j = min(range(len(gaps)),key=lambda k:abs(gaps[k]-.205))
                assert abs(gaps[j]-.205)<.002
                gaps[j:j+1] = [.093,gaps[j]-.093]
            elif i==129:
                gaps.append(.172)
            else:
                raise ValueError(i)
        if key=="five":
            assert i==3514 and abs(gaps[-1]-6.9499)<.002
            gaps = gaps[:4]
        new = m.Coda(i,c.role,c.start,gaps)
        assert min(gaps)>=.001
        assert new.ok==(key=="five")
        old = list(accumulate(c.gaps,initial=c.start))
        check = list(accumulate(gaps,initial=c.start))
        if i==52 and key=="add":
            check.pop(j+1)
            assert abs(c.end-new.end)<1e-6
        if i==3514:
            old = old[:5]
        assert len(check)>=len(old) and max(abs(v-u) for v,u in zip(check,old))<1e-6
        return new
    schedules = {}
    with redirect_stdout(io.StringIO()):
        cleaned = list(audit.clean(recs))
    for (_,day,rec),calls,stop in cleaned:
        affected = [i for i in (52,129,3514) if source[i-2]["REC"]==rec]
        for choice in POLICIES:
            alternatives = tuple((i,choice[int(i==3514)]) for i in affected if choice[int(i==3514)]!="omit")
            # Memoize only an identical recording under identical added rows.
            k = rec,alternatives
            if k not in schedules:
                mixed = calls+[restore(i,mode) for i,mode in alternatives]
                ordered = sorted(mixed,key=lambda c:(c.start,c.row))
                schedules[k] = issue(audit,ordered,day,rec,stop)
            yield choice,schedules[k]


def issue(audit,ordered,day,rec,stop):
    times = defaultdict(list)
    for c in ordered:
        times[c.role].append((c.start,c.row))
    out = {}
    tests = 0
    for c in ordered:
        t = c.end+.5
        if not c.ok or t>stop:
            continue
        offered = audit.issue(ordered,c,t,Counter())
        audit.cutoff_check(ordered,c,t,offered)
        tests += 1
        for role,entry in offered.items():
            k = rec,c.row,role
            assert k not in out
            x = audit.next_mark(ordered,role,c.end)
            candidates = times[role]
            j = bisect_left(candidates,(t,))
            alt = candidates[j][1] if j<len(candidates) and candidates[j][0]<=c.end+10 else 0
            assert (x.row if x else 0)==alt
            o = dict(entry,date=day,rec=rec,t=t,u=c.end,aid=c.row,pid=entry["rows"][1],
                     role=role,target=alt)
            if x is not None:
                o.update(rows=o["rows"]+(x.row,),latency=x.start-c.end,y=math.log(x.start-c.end))
            out[k]=o
    return out,tests


def metric(m,panel):
    assert len({(o["aid"],o["pid"]) for o in panel})==len(panel)
    pred = {}
    for day in sorted({o["date"] for o in panel}):
        tr = [r for r in panel if r["date"]!=day]
        te = [r for r in panel if r["date"]==day]
        pred.update(w.predict(m,tr,te))
    assert len(pred)==len(panel)
    return w.grade(panel,set(pred),pred)


def main(s01,s19):
    assert __debug__
    scores,opened,left,_ = a.forward(Path(s01),Path(s19))
    audit = sys.modules["match_latency_audit"]
    sets = {k:{} for k in POLICIES}
    tests = Counter()
    for choice,(out,n) in build(audit,[left[i] for i in sorted(left)]):
        assert not out.keys() & sets[choice].keys()
        sets[choice].update(out)
        tests[choice] += n
    ref = sets[POLICIES[0]]
    rows = sorted((r["aid"],r["pid"],r["rows"][2],r["target"],r["match"]) for r in ref.values())
    assert hashlib.sha256("".join("%d,%d,%d,%d,%d\n"%z for z in rows).encode()).hexdigest()==a.LEDGER
    assert tests[POLICIES[0]]==2290
    assert set(ref)=={(r["rec"],r["aid"],r["role"]) for r in scores+opened}
    common = set.intersection(*[{k for k,v in roster.items() if v["target"]} for roster in sets.values()])
    print("common scored keys",len(common))
    print("policy cutoffs issued scored unresolved distinct gains all first common")
    fitted = {}
    def fit(panel):
        key = tuple((o["aid"],o["pid"],o["target"],o["match"],o["y"],tuple(o["features"])) for o in panel)
        if key not in fitted:
            fitted[key] = metric(audit.m,panel)
        return fitted[key]
    for choice,roster in sets.items():
        panel = [v for v in roster.values() if v["target"]]
        first = w.first(panel)
        only = [v for v in panel if (v["aid"],v["pid"]) in first]
        stable = [v for k,v in roster.items() if k in common]
        full,one,shared = map(fit,(panel,only,stable))
        if choice==POLICIES[0]:
            for r,x,y in ((full,.53126503,.53285994),(one,.59055503,.59153935)):
                assert max(abs(r[0]-x),abs(r[1]-y))<1e-8
        print("history",*choice,tests[choice],len(roster),len(panel),len(roster)-len(panel),len(only),
              *(f"{z[2]:.10f}" for z in (full,one,shared)))
        retained = ref.keys() & roster.keys()
        changed = [k for k in retained if any(ref[k][f]!=roster[k][f] for f in ("features","match"))]
        target = [k for k in retained if ref[k]["target"]!=roster[k]["target"]]
        print("delta lost gained features moved-target new-score lost-score",len(ref.keys()-roster.keys()),
              len(roster.keys()-ref.keys()),len(changed),sum(bool(ref[k]["target"] and roster[k]["target"]) for k in target),
              sum(not ref[k]["target"] for k in target),sum(not roster[k]["target"] for k in target))
        for label,keys in (("lost",ref.keys()-roster.keys()),("new",roster.keys()-ref.keys()),("target",target)):
            for k in sorted(keys):
                print("detail",*choice,label,k[1],k[2],ref.get(k,{}).get("target","-"),
                      roster.get(k,{}).get("target","-"))
    print("all cutoff, earliest-target, independent fold and source checks passed")


if __name__=="__main__":
    main(*sys.argv[1:])
