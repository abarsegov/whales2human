"""Portable fast check of S95 digests and paired decisions. For full regeneration use s95_audit.py."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s95_audit import load,tab,pins,independent_tables


def main():
    pins()
    rows,changes,details=tab('pairs'),tab('change'),load('details')
    assert len(rows)==480 and len(changes)==240 and len(details)==120
    records=set()
    for i,v in enumerate(details):
        records.add((v['group'],v['i']))
        for k,row in enumerate(rows[4*i:4*i+4]):
            m='PMEB'[k]
            assert (row['group'],int(row['i']),row['mode'])==(v['group'],v['i'],m)
            assert int(row['failed'])==int(int(row['over_step'])+int(row['over_abs'])>0)
            assert int(row['mean_changed'])==int(v['modes'][m]['coefficients'][0][0]!=v['modes'][m]['coefficients'][1][0])
            assert (v['modes'][m]['peak_steps'] is None)==(int(row['bits'])==0)
        for j,row in enumerate(changes[2*i:2*i+2]):
            assert (row['group'],int(row['i']),int(row['k']))==(v['group'],v['i'],3*j)
            assert int(row['failed'])==int(int(row['max_steps'])>1 or int(row['over_abs'])>0)
            assert (v['modes']['P']['outputs'][j]==v['modes']['B']['outputs'][j])==(int(row['bits'])==0)
    assert len(records)==120 and len({h for v in details for h in v['native']})==240
    independent_tables(rows,changes)
    print('PASS S95 compact replay of digests, 480 paired decisions and 240 drift rows')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Use assertions')
    main()
