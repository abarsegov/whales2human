"""S42 exploratory failure audit after observing Flip calls. No model or margin changes."""
from pathlib import Path
import sys,csv,json,hashlib
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s42_pairs import read,index,write,KEY


def main():
    ledger=json.loads((ROOT/'s42-ledger.json').read_text())
    def load(name):
        f='s42-'+name+'.csv'
        assert hashlib.sha256((ROOT/f).read_bytes()).hexdigest()==ledger['outputs'][f]
        return read(f)
    truth=index(load('truth'),('draw','case','region'))
    rows=[]
    for label,tag in [('A',''),('P','known-')]:
        tab=index(load(tag+'results'),KEY)
        for i in range(24):
            d=str(i)
            pre=truth[d,'Flip','Prefix']
            fut=truth[d,'Flip','Future']
            assert int(pre['orientation'])==-int(fut['orientation'])
            assert all(pre[k]==truth[d,'Binary','Prefix'][k] for k in ('samples','signs','starts','orientation'))
            for v in 'ABEF':
                r=tab[d,'Flip','H-U',v]
                twin=tab[d,'Binary','H-U',v]
                for field in ('k','a','q','L','call','prefix_f1','prefix_fit','counts','paths'):
                    assert r[field]==twin[field]
                if not int(r['transfer']):
                    continue
                rows.append(dict(receiver=label,draw=d,view=v,width=r['k'],position=r['a'],
                                 chosen=r['q'],prefix_rule=pre['orientation'],future_rule=fut['orientation'],
                                 prefix_geometric=int(float(r['prefix_f1'])>=.90),
                                 prefix_fit=r['prefix_fit'],future_fit=r['future_fit'],prefix_call=r['call'],
                                 same_view_binary_transfer=twin['transfer'],margin=r['margin']))
        subset=[r for r in rows if r['receiver']==label]
        assert len(set(r['draw'] for r in subset))==int(index(load(tag+'gates'),('arm',))['H-U',]['Flip'])
        print(label,'views, true future polarity, prefix geometry, prefix fit, future fit, prefix cutoff, twin transfers',
              len(subset),sum(r['chosen']==r['future_rule'] for r in subset),
              *(sum(int(r[k]) for r in subset) for k in
                ('prefix_geometric','prefix_fit','future_fit','prefix_call','same_view_binary_transfer')))
    write('s42-flip.csv',rows)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    main()
