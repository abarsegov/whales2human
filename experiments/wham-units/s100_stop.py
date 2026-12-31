"""One local S100 terminal record from the original failure. No synthesis."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
ROOT=Path(__file__).resolve().parent


def sha(n):
    return hashlib.sha256((ROOT/n).read_bytes()).hexdigest()


def main():
    report='s100-layout-preflight.json'
    assert sha(report)=='c6238cfa33991b33c088c49c732cdaae8aae19dbddd470153f65313edd6ab157'
    rec=json.loads((ROOT/report).read_bytes())
    first=rec['ordinal']
    assert first==228 and rec['exception']=='AssertionError'
    absent=['preflight.json','preflight.sha256','start.json','seal.json','events.npz','blind.npz','truth.json','lock.json','ledger.json','collect.log','lock.log','score.log']
    assert not any((ROOT/('s100-'+s)).exists() for s in absent)
    assert not any(ROOT.glob('s100-chunk-*.npz'))
    raw=(ROOT/'s100-preflight.log').read_bytes().replace(b'\0',b'')
    assert raw.strip().endswith(b'AssertionError') and b'np.nextafter' in raw
    assert b'Preflight draws 18' in raw and b'Preflight draws 24' not in raw
    assert b'PASS S100 clock' in (ROOT/'s100-examples.log').read_bytes().replace(b'\0',b'')
    manifest=['s100-plan.md']+['s100_'+s+'.py' for s in ('source','common','preflight','collect','lock','score','examples')]
    public=manifest+[report,'s95_guard.py','s89_checks.py']
    private=['s100-preflight.log','s100-preflight-start.txt','s100-examples.log']
    start=float((ROOT/private[1]).read_text())
    seconds=(ROOT/report).stat().st_mtime-start
    assert 0<seconds<1500
    record=dict(stage='preflight',code='69e846fc0ba1c247b09d44054dc5121baec53489',
                utc=datetime.fromtimestamp(start,timezone.utc).isoformat(),seconds_to_report=round(seconds,3),
                reason='converted placement adjacent-value veto',exit=1,planned_pairs=288,
                completed_pairs=first,failed_pair_one_based=first+1,remaining=288-first-1,
                draw=first//12,panel='BMWARN'[(first%12)//2],rendering=first%2,
                model_rows=0,observed_scores=None,absent=absent,
                public={n:sha(n) for n in public},private={n:sha(n) for n in private})
    with (ROOT/'s100-stop.json').open('x',encoding='utf8',newline='') as f:
        json.dump(record,f,indent=2)
        f.write('\n')
    print('PASS S100 terminal record',seconds,sha('s100-stop.json'))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Use assertions')
    main()
