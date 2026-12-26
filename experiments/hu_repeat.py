"""Run a separate, fully disclosed benchmark on fresh public random streams."""
import argparse
from contextlib import redirect_stdout
import hashlib
import os
from pathlib import Path
import sys

for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[name] = "1"
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from hu_run import execute
import hu_report
from hu_placebo import run


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("out", type=Path, help="a new empty directory")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--stage", choices=["cal","null","D","C","L","placebo","all"], default="all")
    a=ap.parse_args()
    assert hashlib.sha256((HERE/"hu_detector.py").read_bytes()).hexdigest()==(
        "46c355d8e1f8abbca3700c3b4a0ee7985b0d772288b2f873bf238b1e72619c1f")
    key=2026122609
    hu_report.D=a.out
    if a.stage in ("all","cal"):
        a.out.mkdir()
    for stage in ("cal","null","D","C","L","placebo"):
        if a.stage not in ("all",stage):
            continue
        if stage!='placebo':
            execute(stage,a.workers,a.out,key)
        result=a.out/(stage+'.txt')
        with result.open("x",encoding="utf-8",newline="\n") as f,redirect_stdout(f):
            if stage=='placebo':
                run(key,a.workers,a.out)
            else:
                hu_report.summary(stage)
        print(result.read_text(),end="",flush=True)


if __name__=="__main__":
    main()
