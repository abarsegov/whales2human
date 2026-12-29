"""Post-score audit. Replay the tables and check the first example of every observed transition."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import signs


def main(workers):
    capture = StringIO()
    with redirect_stdout(capture):
        signs.main(workers)
    lines = Path(__file__).with_name("signs.txt").read_text(encoding="utf8").splitlines()
    assert lines == capture.getvalue().splitlines()
    print("All",len(lines),"reported lines reproduced.")
    beta = signs.strength()
    need = {1:{"DD","-D","--","R-","RR"},2:{"DD","-D","--","RD","R-"}}
    done = set()
    for seed in range(10000,15000):
        flags,_ = signs.quick(seed,beta)
        matched = [j for j in need if flags[0]+flags[j] in need[j]]
        if matched:
            signs.check(seed,beta)
            done.add(seed)
            print("Direct triple",seed," ".join(flags))
            for j in matched:
                need[j].remove(flags[0]+flags[j])
        if not any(need.values()):
            break
    assert not any(need.values())
    print("All ten nonempty paired cells covered by",len(done),"direct triples.")


if __name__=="__main__":
    main(int(sys.argv[1]) if len(sys.argv)>1 else 4)
