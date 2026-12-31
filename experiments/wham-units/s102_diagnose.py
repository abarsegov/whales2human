"""Post-stop forensics. The registered S102 audit remains failed."""
from pathlib import Path
import csv,io,json,sys
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import s102_verify as original

LEDGER='77b62db8b1ab045461d180a0d10a5e892617c0b3ae0115346b90a5c4383d58d2'
VERIFIER='dc2ad2c7f8b3837b3a0a47a5b9ad3174f37bc258b376f9250b30fc0b680fe127'
RAW='ef509e3503f771da6ab3b24f9c236eac2e8acfcceb39a597e12b46bf8a1ebf93'
PLACEMENTS=(0,64,128,192)
NAMES=('wh','ac')
# Actual detector-major order of the eight arrays in s102_score.py.
TRUE=[s+str(k) for s in NAMES for k in PLACEMENTS]
# Field names assigned by the original scorer at the corresponding array offsets.
WRITTEN=[s+str(k) for k in PLACEMENTS for s in NAMES]


def write(name,raw,check):
    if check:
        assert (ROOT/name).read_bytes()==raw
    else:
        with (ROOT/name).open('xb') as f:
            f.write(raw)


def check_chain():
    assert original.sha('s102-ledger.json')==LEDGER
    assert original.sha('s102_verify.py')==VERIFIER
    assert original.sha('s102-noise.csv')==RAW
    original.hashes()


def diagnostic(check):
    check_chain()
    assert len(set(TRUE))==8 and set(TRUE)==set(WRITTEN)
    physical_to_field=dict(zip(TRUE,WRITTEN))
    old=original.table('noise')
    assert len(old)==48
    index=np.asarray(original.doc('truth')['index'])
    correct=[]
    differences={name:0 for name in TRUE}
    totals={n:0 for n in NAMES}
    hits={n:0 for n in NAMES}
    affected=0
    eligible=0
    with np.load(ROOT/'s102-events.npz',allow_pickle=False) as z:
        for row,(d,r) in zip(old,np.ndindex(24,2),strict=True):
            assert int(row['draw'])==d and int(row['fold'])==r
            loc={k:index[d,4,j,r] for j,k in enumerate(PLACEMENTS)}
            times={n+str(k):z[f'{loc[k]}_{n}'] for n in NAMES for k in PLACEMENTS}
            counts={key:len(times[key]) for key in TRUE}
            for key,count in counts.items():
                assert count==int(row[physical_to_field[key]])
                differences[key]+=int(count!=int(row[key]))
                totals[key[:2]]+=count
                hits[key[:2]]+=int(count>0)
            affected+=int(any(counts[key]!=int(row[key]) for key in TRUE))
            lengths=set(counts.values())
            use=(len(lengths)==1 and min(lengths)>=10 and
                 all(max(col)-min(col)<=98784000 for col in zip(*times.values())))
            assert int(use)==int(row['eligible'])
            eligible+=int(use)
            correct.append(dict(draw=d,fold=r,eligible=int(use),**counts))
    assert int(old[0]['wh192'])==0 and correct[0]['wh192']==2
    buf=io.StringIO()
    writer=csv.DictWriter(buf,fieldnames=list(correct[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(correct)
    name='s102-noise-erratum.csv'
    write(name,buf.getvalue().encode(),check)
    # Reuse the independent comparison functions for diagnosis, exposing the
    # new table only as a temporary in-memory view. All original files stay pinned.
    reader=original.table
    def tables(key):
        return list(csv.DictReader(io.StringIO(buf.getvalue()))) if key=='noise' else reader(key)
    try:
        original.table=tables
        rows,used,stopped,counts,worst=original.compute()
        original.gates(rows,used,stopped,counts)
    finally:
        original.table=reader
    check_chain()
    state=dict(registered_status='STOPPED at independent noise audit',ledger=LEDGER,verifier=VERIFIER,
               original_noise=RAW,corrected_noise=original.sha(name),reported_slot_for_each_real_count=physical_to_field,
               cells=384,differences=differences,different_rows=affected,changed_eligibility=0,eligible=eligible,
               peaks=totals,inputs_with_peaks=hits,signal_rows_checked=len(rows),max_projection_error=worst,
               post_stop_only=True)
    write('s102-diagnosis.json',(json.dumps(state,indent=1,allow_nan=False)+'\n').encode(),check)
    print('PASS S102 forensic check only. Original stop retained.',len(rows),affected,sum(differences.values()),worst)


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise RuntimeError('Use assertions')
    with threadpool_limits(1):
        diagnostic('--check' in sys.argv)
