"""Count row pairs still possible from Table 1 reporting fields alone.

Read Vogt et al. (2025), doi:10.1371/journal.pone.0337093, pp. 21-24,
and supplement S1. The table is a raster in the publisher PDF. Visually
check its fields before reusing this transcription on another version.
"""
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import sys

# Table 1 in order, (physical logger ID, total minutes, behavioral/environmental data).
# All ten entries have audio. Durations are included only to separate repeat IDs.
ROWS = [(1,95,1),(2,724,1),(3,54,1),(4,268,0),(5,264,0),(6,268,1),
        (7,530,1),(7,125,1),(7,124,0),(8,184,1)]


def run(main,supp):
    assert sha256(main.read_bytes()).hexdigest()=="6e6fc684f82c961a0033a036102059a6cd1afa3b71507ef216c7539fec6726b7"
    assert sha256(supp.read_bytes()).hexdigest()=="c914d3a92e9272ccd02c18004247711cc7160168b95b2fc687f59092e439a2d0"
    # The ten displayed minutes sum to 2636. The printed aggregate is 2635.
    # This could be rounding. Neither value is a deployment clock.
    minutes = sum(m for _,m,_ in ROWS)
    print("row sum and printed total (min)",minutes,2635)
    assert len(ROWS)==10 and minutes==2636 and sum(g for _,_,g in ROWS)==7
    assert len({i for i,_,_ in ROWS})==8
    for label,eligible in [("audio",ROWS),("both streams",[v for v in ROWS if v[2]])]:
        pairs = list(combinations(eligible,2))
        distinct = [(a,b) for a,b in pairs if a[0]!=b[0]]
        total = sum(sum(y[0]!=x[0] for y in eligible) for x in eligible)
        assert total==2*len(distinct)
        print(label,len(eligible),len(pairs),len(distinct),len({(x[0],y[0]) for x,y in distinct}))


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
