"""Verify the expected FL106 stop, then run the frozen FL107 comparison."""
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from early import prepare,run


if __name__=='__main__':
    try:
        prepare(sys.argv[1:])
    except AssertionError as err:
        assert err.args==(('history','sw085a',1537,120),)
        print('FL106 120 s stopped at coverage as specified')
    else:
        raise RuntimeError('expected 120 s coverage failure absent')
    print('FL107 60 s comparison')
    run(sys.argv[1:],60)
