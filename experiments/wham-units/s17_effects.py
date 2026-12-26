"""Independent verification of the preregistered within-draw changes."""
from pathlib import Path
import csv
import json
from statistics import median
from hashlib import sha256
ROOT=Path(__file__).resolve().parent


def main():
    report=json.loads((ROOT/'s17-ledger.json').read_text())
    for k,n in [('table','s17-table.csv'),('seal','s17-tracks.npz')]:
        if sha256((ROOT/n).read_bytes()).hexdigest()!=report[k]:
            raise ValueError('Digest mismatch')
    with (ROOT/'s17-table.csv').open(encoding='utf8',newline='') as stream:
        rows=list(csv.DictReader(stream))
    for arm in 'HD':
        sub=report['summary'][arm]
        def group(cell,view):
            return {int(r['draw']):r for r in rows if r['arm']==arm and r['view']==view
                    and (r['geometry'],r['carrier'])==tuple(cell.split('_'))}
        for cell,views in sub['median'].items():
            for view,values in views.items():
                sample=group(cell,view)
                if len(sample)!=24 or values!=[median(float(r[k]) for r in sample.values())
                                              for k in ('r','lag','gain')]:
                    raise ValueError('Median mismatch')
        if len(sub['effects'])!=4:
            raise ValueError('Paired comparison count')
        for a,b in [('grid_old','free_old'),('grid_new','free_new'),
                    ('grid_old','grid_new'),('free_old','free_new')]:
            x,y=group(a,'difference'),group(b,'difference')
            changes=[float(y[i]['r'])-float(x[i]['r']) for i in x]
            if sub['effects'][a+' to '+b]!=[median(changes),sum(t<0 for t in changes)]:
                raise ValueError('Effect mismatch')
    print('Seals, all medians and eight paired comparisons verified')


if __name__=='__main__':
    main()
