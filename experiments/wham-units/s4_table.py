"""Export paired synthetic development rows, with no features or waveforms."""
from pathlib import Path
import csv
import json

ROOT = Path(__file__).resolve().parent
NAMES = ('switched', 'smooth', 'randomized')
ARMS = ('H', 'D', 'spectral')
VIEWS = ('clean', 'same_three', 'earlier', 'receiver', 'added')


def read(name):
    return json.loads((ROOT/name).read_text(encoding='utf8'))


def rows():
    curve = read('s4-curvature.json')
    local = read('s4-local.json')
    if tuple(local['columns']) != NAMES:
        raise ValueError('Family order')
    for f, family in enumerate(NAMES):
        score = read(f's4-dev-{f}.json')
        if score['family'] != f or not score['diagnostic']:
            raise ValueError('Wrong primary run')
        ledger = score['ledger']
        if len(ledger['components']) != 16:
            raise ValueError('Incomplete ledger')
        for i, comp in enumerate(ledger['components']):
            if comp['number'] != i or comp['fold'] != i%4 or comp['errors']:
                raise ValueError('Invalid row')
            for v in ('clean','earlier','receiver','added'):
                digest = ledger['cache_sha256'][f'{i}:{v}']
                if local['cache_sha256'][f'{f}:{i}:{v}'] != digest:
                    raise ValueError('S4c inputs differ')
                if v == 'clean' and curve['cache_sha256'][f'{f}:{i}'] != digest:
                    raise ValueError('S4b inputs differ')
            row = dict(family=family, component=i, fold=i%4, rms=comp['rms'])
            clean = comp['views']['clean']
            for k in ('P0','P1','A','AQ','D','B0','KB0','C','KC','CS','Q','oracle'):
                row['loss_'+k] = clean['loss'][k]
            for k in ('C','Q'):
                row[k+'_reference'] = clean[k]['best']
                row[k+'_gain'] = clean[k]['gain']
                row[k+'_vote'] = int(clean[k]['vote'])
                row[k+'_rotated_gain'] = comp['views']['rotated'][k]['gain']
            for k in ('H','D','A'):
                part = comp['partitions'][k]
                row[k+'_cuts'] = part['cuts']
                row[k+'_ari'] = part.get('ari')
                row[k+'_matches'] = part.get('boundary',{}).get('matches')
            row['truth_cuts'] = comp['partitions']['H'].get('boundary',{}).get('nalt')
            for k in ARMS:
                stat = curve['rows'][k][f][i]
                row[k+'_S'] = stat['S']
                row[k+'_R'] = stat['R']
                row[k+'_pred'] = 'abstain' if stat['pred'] is None else NAMES[stat['pred']]
                for view in VIEWS:
                    row[k+'_auc_'+view] = local['auc'][k][view][i][f]
                row[k+'_phase_pair'] = local['phase_pairs'][k][i//2][f] if i%2==0 else None
            yield {k: format(v,'.10g') if type(v) is float else v for k,v in row.items()}


if __name__ == '__main__':
    data = list(rows())
    with (ROOT/'s4-table.csv').open('w', encoding='utf8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=data[0].keys(), lineterminator='\n')
        writer.writeheader()
        writer.writerows(data)
    print(len(data), 'rows,', len(data[0]), 'columns')
