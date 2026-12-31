"""Lock the comparison using only new calibration simulations."""
from pathlib import Path
import sys
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s115_score import lock

if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Assertions required')
    with threadpool_limits(1):
        lock('--check' in sys.argv)
