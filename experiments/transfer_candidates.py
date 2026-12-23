"""Rebuild #1647 forward candidates in the CT-01 files. No recordings redistributed."""
import csv
from importlib.util import spec_from_file_location, module_from_spec
import json
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from two_click_transfer import recordings, checked, HZ


def reconstruct(root,vocab):
    folder = HERE/'missed-codas'
    manifest = {name:sha for sha,name in
                (line.split() for line in (folder/'inputs.sha256').read_text().splitlines())}
    for name in ['DominicaCodas.csv','s19a.csv']:
        checked(vocab,name,manifest)
    spec = spec_from_file_location('missing',folder/'find.py')
    detector = module_from_spec(spec)
    spec.loader.exec_module(detector)
    weights = json.loads((folder/'weights.json').read_text())
    book = detector.rhythms(str(vocab))
    assert len(book)==270
    def metadata(name):
        with (folder/name).open(encoding='utf-8-sig') as f:
            return {r['recording']:r for r in csv.DictReader(f)}
    answers,counts = metadata('answers.csv'),metadata('recordings.csv')
    raw = detector.clicks
    peaks = []
    def remember(path):
        out = raw(path)
        peaks[:] = [out[0]]
        return out
    detector.clicks = remember
    table = {}
    for key,_,_ in recordings(root):
        path = checked(root,'S04/'+key+'.flac',manifest)
        checked(root,'S04/'+key+'.xls',manifest)
        name,back,_,listed,out = detector.search((str(path),False,book,weights[key[2:5]]))
        assert key==name and not back
        items = sorted([x for x in out if x['score']>=0 and not x['screened']],
                       key=lambda x:(x['t0'],x['t1']))
        answer = answers[key]['second_judge']
        expected = counts[key]
        n_accepted = sum(c in 'yp' for c in answer)
        print('file',key,'listed, surviving, accepted',len(listed),len(items),n_accepted,flush=True)
        for col,n in [('listed',len(listed)),('accepted',n_accepted)]:
            assert n==sum(int(expected[col+'_'+s]) for s in ('u25','25_40','40_55','o55')),key
        assert len(items)==len(answer)==int(expected['finds_judged']),key
        table[key] = []
        for x,c in zip(items,answer,strict=True):
            t = peaks[0][list(x['clicks'])]
            assert t[0]==x['t0'] and t[-1]==x['t1'] and (np.diff(t)>0).all()
            table[key].append([c in 'yp',np.rint(t*HZ).astype(int).tolist()])
    assert len(table)==17
    print('check records, candidates, accepted',len(table),sum(map(len,table.values())),
          sum(y for items in table.values() for y,_ in items))
    return table


if __name__=='__main__':
    may,vocab,dest = map(Path,sys.argv[1:])
    found = reconstruct(may,vocab)
    with dest.open('x',encoding='utf-8') as out:
        json.dump(found,out,sort_keys=True)
