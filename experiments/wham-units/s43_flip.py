"""S43. Inspect transfer calls under reversal, using the identical Binary prefix."""
from pathlib import Path
import sys,json,hashlib
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s43_pairs import read,index,write,KEY,BLIND


def main():
    ledger=json.loads((ROOT/'s43-ledger.json').read_text())
    def load(name):
        f='s43-'+name+'.csv'
        assert hashlib.sha256((ROOT/f).read_bytes()).hexdigest()==ledger['outputs'][f]
        return read(f)
    truth=index(load('truth'),('draw','case','region'))
    outputs=[]
    for label,tag in [('A',''),('P','known-')]:
        tab=index(load(tag+'results'),KEY)
        for arm in BLIND:
            calls=[]
            for i in range(24):
                d=str(i)
                pre=truth[d,'Flip','Prefix']
                fut=truth[d,'Flip','Future']
                assert int(pre['orientation'])==-int(fut['orientation'])
                assert all(pre[k]==truth[d,'Binary','Prefix'][k] for k in ('samples','signs','starts','orientation'))
                for v in 'ABEF':
                    r=tab[d,'Flip',arm,v]
                    twin=tab[d,'Binary',arm,v]
                    for field in ('k','a','q','L','call','prefix_f1','prefix_fit','counts','paths'):
                        assert r[field]==twin[field]
                    if int(r['transfer']):
                        calls.append(dict(draw=d,wrong=r['q']!=pre['orientation'],triples=r['k']=='3',
                                          geometric=float(r['prefix_f1'])>=.90,
                                          future=int(r['future_fit']),prefix=int(r['prefix_fit']),
                                          call=int(r['call']),twin=int(twin['transfer'])))
            draws=set(r['draw'] for r in calls)
            assert len(draws)==int(index(load(tag+'gates'),('arm',))[arm,]['Flip'])
            outputs.append(dict(receiver=label,arm=arm,draws=len(draws),views=len(calls),
                                **{k:sum(r[k] for r in calls) for k in
                                   ('wrong','triples','geometric','future','prefix','call','twin')},
                                draw_ids=' '.join(sorted(draws,key=int))))
    write('s43-flip.csv',outputs)
    print('PASS all paired Flip prefixes and transfer counts')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    main()
