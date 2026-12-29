"""Check membership and all shift maxima with independent event sweeps."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import coverage as c
from sweep import self_test, sweep


if __name__ == "__main__":
    self_test()
    win = c.reconstruct(sys.argv[1])
    rows = c.request(sys.argv[2])
    panel, groups = c.sample(win,rows)
    direct = [(c.ticks(r["start_s"]),c.ticks(r["end_s"])) for r in rows
              if r["tag_hint"] == "sw15_061b"]
    assert direct == [(x,y) for x,y,_ in panel]
    assert all(a<b for a,b in direct)
    assert not any(a<=y and b>=x for a,b,_ in win.values() for x,y in direct)
    print("No endpoint contact. All tag matches pass the date check.")
    checked = 0
    for name,indices in groups.items():
        subset = [win[i][:2] for i in indices]
        for bound in (0,c.S//5,None):
            total,full = sweep(subset,direct,bound)
            assert (total,full) == c.extrema(subset,direct,bound)
            checked += 1
    print("Exact slope integral and inclusive coverage sweep agree in",checked,"comparisons")
