"""FL70. Rebuild the specified controls without selecting a winning analysis."""
import sys
from build import collect, read_tracks
from score import run


if __name__ == "__main__":
    data = read_tracks(sys.argv[1:])
    print("check stage n dates blocks uncapped mixed H-MSE G-MSE gain omission-low high")
    rows = collect(data)
    for m in (0,15000):
        alt = collect(data,merge=m,check=True)
        for k in (1,2):
            run(alt,"merge-"+str(m),k)
    for k in (1,2):
        run(rows,"coverage",k,coverage=True)
        run([r for r in rows if r["first"]],"first-tag",k)
    for offset in (-100000,100000):
        alt = collect(data,shift=offset)
        assert len(alt) == len(rows)
        assert all(a["key"][:4] == b["key"][:4] and a["x1"] == b["x1"]
                   for a,b in zip(alt,rows))
        run(alt,"B"+format(offset,"+d"),2)
