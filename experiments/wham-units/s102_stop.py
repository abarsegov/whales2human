"""Reproduce the registered S102 veto from the sealed archive. This never clears the stop."""
from pathlib import Path
import sys,json
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import s102_verify as verify


def main():
    status=json.loads((ROOT/'s102-stop.json').read_bytes())
    assert status['registered_result']=='STOP' and status['validation_claim'] is False
    assert verify.sha('s102_verify.py')==status['original_verifier_sha256']
    assert verify.sha('s102-ledger.json')==status['ledger_sha256']
    assert verify.sha('s102-noise.csv')==status['noise_sha256']
    try:
        verify.main()
    except AssertionError as problem:
        assert problem.args==(('wh192','0',2),)
        assert status['first_row']==dict(draw=0,fold=0,field='wh192',reported=0,expected=2)
        print('PASS S102 original audit STOP reproduced at wh192. No validated result.')
        return
    raise AssertionError('Expected the original independent audit to reject this table')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Use assertions')
    main()
