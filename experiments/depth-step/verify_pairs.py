"""Compare all endpoint tests with the second implementation, including failures."""
from pathlib import Path
import contextlib
import hashlib
import io
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from dyads import run, build, HERE, report
from pair_audit import audit


def main():
    cases = build()
    other = audit(cases)
    pairs,rows,ev = run(cases)
    assert ev.keys()==other.keys()
    lines = []
    for key in sorted(ev):
        result = ev[key][0]
        assert len(result)==10 and other[key]==result,(key,other[key],result)
        lines.append("|".join(map(str,(*key,*map(int,result))))+"\n")
    print("rows",len(lines),"boolean agreements",10*len(lines),"sha256",
          hashlib.sha256("".join(lines).encode()).hexdigest())
    out=io.StringIO()
    with contextlib.redirect_stdout(out):
        report(pairs,rows,ev)
    assert out.getvalue().splitlines()==(HERE/"dyads.txt").read_text().splitlines()
    print("report lines",len(out.getvalue().splitlines()),"match")
    print("echo file minute smaller larger measured both coactive ambiguous exchanged success small+ small- large+ large-")
    for line in lines:
        print(line.strip().replace("|"," "))


if __name__=="__main__":
    main()
