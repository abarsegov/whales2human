"""Verify all 36 group and omission maxima separately by mixed integer linear optimization."""
from contextlib import redirect_stdout
from pathlib import Path
from io import StringIO
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
if len(sys.argv) == 4:
    sys.path.insert(1,sys.argv.pop())
import limit
import solver


def run(*args):
    buf = StringIO()
    with redirect_stdout(buf):
        limit.main(*args,verify=solver.maximum)
    lines = buf.getvalue().splitlines()
    extra = [s for s in lines if s.startswith("second solver")]
    assert len(extra)==4
    base = [s for s in lines if s not in extra]
    expected = Path(__file__).with_name("limit.txt").read_text(encoding="utf8").splitlines()
    assert base == expected
    print(len(base),"primary lines reproduced")
    for p,s in zip(("filled","original","dropped","empty-only"),extra):
        print(p,s)


if __name__ == "__main__":
    assert __debug__
    run(*sys.argv[1:])
