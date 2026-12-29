"""Verify decisions against the separate program and localize every repeated hit."""
import json
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from prefix import build, stamp_key, subset, frozen_hash, fingerprint
HERE = Path(__file__).resolve().parent
from follow import observe


def main():
    cases = build()
    assert "preselection "+frozen_hash(cases) in (HERE/"prefix.txt").read_text().splitlines()
    cmd = [sys.executable, "-I", "-B", str(HERE/"second.py"), *sys.argv[1:3], "--cases"]
    output = subprocess.check_output(cmd, text=True).splitlines()
    other, checks = {}, {}
    for line in output:
        if line.startswith("case "):
            d = json.loads(line[5:])
            other[d["echo"],d["key"]] = d
        elif line.startswith("{"):
            d = json.loads(line)
            checks[d["echo"],d["group"],d["omit"]] = d
    assert len(other)==438
    fields = {"pre":"pre0","two":"both0","any":"post_either0","plus":"post_both9",
              "minus":"post_both-9","peer":"companion_any","allpeers":"companion_all"}
    print("echo measured case_agreements prefix_agreements both_agreements")
    for echo in (False,True):
        past, future = defaultdict(list),defaultdict(list)
        for measured in (True,False):
            base = subset(cases,echo,measured)
            results = list(observe(base))
            for ((a,b,u,t),r,m,x,y),z in zip(base,results,strict=True):
                k = stamp_key(r)
                alt = other[echo,k]
                assert (alt["group"]=="measured")==measured
                assert int(alt["available384"])==u
                for col,field in fields.items():
                    assert bool(alt.get(field))==z[col],(k,echo,col)
                for rot in (9,-9):
                    assert (r["b"] in m[rot])==bool(alt[f"pre{rot}"])
                if not z["pre"]:
                    continue
                assert z["link"].twice==alt["lag2"]
                assert np.allclose(z["link"].axis,alt["axis"],rtol=0,atol=1e-12)
                for index in z["before"]:
                    past[index].append((a,b,t,r["b"]))
                for index in z["used"]:
                    future[index].append((a,b,t,r["b"]))
            for omit in [None,*sorted({z["row"]["block"] for z in results})]:
                chosen = [z for z in results if z["row"]["block"]!=omit]
                ref = checks[echo, "measured" if measured else "missing",omit]
                assert len(chosen)==ref["n"]
                for col,field in [("pre","pre0"),("two","both0")]:
                    assert fingerprint([z["row"] for z in chosen if z[col]]) == ref["hashes"][field]
            print(int(echo),int(measured),len(results),sum(z["pre"] for z in results),
                  sum(z["two"] for z in results))
        assert all(len(v)==1 for v in [*past.values(),*future.values()])
        reused = sorted(past.keys() & future.keys())
        same_id = 0
        gaps = Counter()
        blocks = set()
        for i in reused:
            (a,b,t,j), (c,d,s,k) = past[i][0],future[i][0]
            assert (a,b)==(c,d) and t>s
            gaps[t-s]+=1
            blocks.add((a,b))
            same_id+=int(j==k)
        print("overlap",int(echo),len(reused),"files",len(blocks),"same 705 ID",same_id,
              "elapsed seconds",dict(gaps),"within issue",0)
    print("All 438 case comparisons and 16 paired key-hash checks passed.")


if __name__=="__main__":
    main()
