"""Calibration of both searches on the fixed known-target roster. No field inference."""
from collections import Counter
from dataclasses import replace
from fractions import Fraction as F
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from alarms import assess, learner, predict, cohort, FIXED, threshold

def main():
    rows = [q for q in cohort.assemble(*sys.argv[1:])["all"] if q.y is not None]
    assert rows == sorted(rows,key=lambda q:(q.day,q.t,q.line))
    assert len(rows)==20
    rng = Random(4891)
    print("Seed 4891, 199 null draws then 199 planted draws, 20 known opportunities each")
    for planted in (False,True):
        counters = Counter()
        for r in range(199):
            def response(q):
                if planted:
                    return threshold.ring(q.marks,*FIXED) + F(rng.randint(1,2000),1000)
                return F(rng.randint(1,10000),1000)
            panel = [replace(q,y=response(q),warning=None) for q in rows]
            assert all(0<q.y<=10 for q in panel)
            fit = learner(panel,r==0)
            reset, offset = fit()
            difference, size, dates = assess(panel,fit,check=(r==0))
            counters["size"] += size
            counters["size_dates"] += size and dates
            counters["hindsight"] += reset[0] > offset[0]
            counters["held"] += difference[1] > 0
            assert reset[0]>=offset[0]
            if planted:
                assert all(cohort.hit(predict(q.marks,*FIXED),q.y) for q in panel)
                assert reset[0]==1 and reset[1]==20
        print("planted" if planted else "null",
              "size vs both",counters["size"],"also three dates",counters["size_dates"],
              "best beats best offset",counters["hindsight"],"held beats offset",counters["held"])
    print("First draw in each condition cross-checked on every fold. Planted rule always hit 20/20.")

if __name__ == "__main__":
    main()
