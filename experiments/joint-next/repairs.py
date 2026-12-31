"""FL96. Compare held-wearer forecasts on four complete reconstructions."""
from contextlib import redirect_stdout
from csv import DictReader
from decimal import Decimal
from hashlib import sha256
import importlib.util
import io
from math import fsum
from pathlib import Path
from statistics import mean
import subprocess
import sys
import tempfile

sys.path.insert(0,str(Path(__file__).resolve().parent))
from joining import blob, load_dataset
from forecast import HELD, bounds, check_prefix, weights
from wearers import UNKNOWN, label, refit, register

MERGE = 'c36c23c43605028a7f9cd5c7e754fb56a58fd37a'
VERSIONS = ('original','clicks','both','attached')


def tables(path,root):
    original = path.read_bytes()
    assert sha256(original).hexdigest()=='17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
    for name,expected in [('mend.py','0a266c4e81bfeea1ca2136a8eadffd144ada5e40'),
                          ('rows.csv','7138223b62b4a8869ad4e5764afc3c8036bdc17a')]:
        raw = subprocess.check_output(['git','show',MERGE+':experiments/s19a-rows/'+name])
        assert blob(raw)==expected
        (root/name).write_bytes(raw)
    rows = list(DictReader((root/'rows.csv').read_text().splitlines()))
    extra = [len(r['clicks'].split())-1 for r in rows]
    assert len(rows)==76 and sum(x>0 for x in extra)==24
    data = {'original':original}
    for mode,key in [('clicks','58f7b080d641f9a0'),('both','8351d107d0d365eb')]:
        target = root/(mode+'.csv')
        flags = ['--clicks'] if mode=='clicks' else []
        subprocess.check_output([sys.executable,'-I','-B',root/'mend.py',path,target,*flags])
        raw = target.read_bytes()
        digest = sha256(raw).hexdigest()
        print(mode,'rows',len(raw.splitlines())-1,'sha256',digest)
        assert digest.startswith(key)
        assert len(raw.splitlines())==len(original.splitlines())+(sum(extra) if mode=='both' else 0)
        data[mode] = raw
    data['attached'] = data['both']
    return data


def rebuild(up,root,raw,name):
    for src in ('score.py','duration-risk.py'):
        (root/src).write_bytes(up.pinned('experiments/after-overlap/'+src))
    spec = importlib.util.spec_from_file_location('ingest',root/'duration-risk.py')
    risk = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(risk)
    s = risk.score
    s.censor(True)
    def source(path,filename):
        assert filename=='retagged.csv'
        return raw
    s.checked = source
    codas,_ = s.read_s19a(root)
    if name=='attached':
        kept = [c for c in codas if not (c.tag=='sw106a' and c.t>Decimal(30625))]
        print('valid late marks removed',len(codas)-len(kept))
        assert len(kept)<len(codas)
        codas = kept
    s.mark_disputed(codas)
    first = risk.deduplicate([c for c in codas if c.tag in risk.VIEWS])
    return s,s.Study(first)


def key(k):
    join = k.pair[1]
    return (k.date,k.tag,k.rec,k.line,k.t,join.line,join.t,k.cue,k.next.line,k.next.t,k.y)


def run_world(s,study,bydate):
    features = {k.line:check_prefix(s,k) for k in study.pairs_all}
    assert len(features)==len(study.pairs_all)
    cases = [k for k in study.pairs if k.date not in UNKNOWN]
    print('eligible',len(features),'known eligible',
          sum(k.date not in UNKNOWN for k in study.pairs_all),
          'scored',len(study.pairs),'known scored',len(cases))
    outer,paired = {},{}
    with redirect_stdout(io.StringIO()):
        simultaneous,_ = refit(s,study,bydate,HELD)
        for group in sorted(set(bydate.values())-{frozenset(UNKNOWN)},key=label):
            part = [k for k in cases if k.date in group]
            if not part:
                continue
            predict,_ = refit(s,study,bydate,group)
            for k in part:
                vote = dict(ref=(k.y,))
                outer[key(k)] = k.date,predict(*features[k.line]),vote
                if k.date in HELD:
                    paired[key(k)] = k.date,simultaneous(*features[k.line]),vote
    assert len(outer)==len(cases)
    return outer,paired


def summary(ledger,bydate,keep):
    rows = [ledger[k] for k in sorted(keep)]
    block_losses,gains = [],[]
    for block in sorted(set(bydate.values()),key=label):
        sub = [r for r in rows if r[0] in block]
        if not sub:
            continue
        w = weights(sub)
        errors = {m:fsum(t*(p[m]-o['ref'][0])**2 for t,(d,p,o) in zip(w,sub))
                  for m in ('rate','order','A','B')}
        delta = errors['A']-errors['B']
        assert abs(delta-bounds(sub,'ref')[0])<1e-12
        block_losses.append(errors)
        gains.append(delta)
        print(' ',label(block),len(sub),'%+.8f'%delta)
    assert len(gains)>=2
    deleted = [mean(gains[:i]+gains[i+1:]) for i in range(len(gains))]
    positive = sum(g>0 for g in gains)
    pooled = bounds(rows,'ref',pooled=True)[0]
    print('loss',*(m+' %.8f'%mean(e[m] for e in block_losses) for m in block_losses[0]))
    print('mean %+.8f'%mean(gains),'pooled %+.8f'%pooled,'positive',positive,'of',len(gains),
          'worst deletion %+.8f'%min(deleted),
          'pass',mean(gains)>=.005 and min(deleted)>0 and 4*positive>=3*len(gains))
    return mean(gains),pooled,positive


def main(source,retag):
    up,panel,_ = load_dataset((source,retag))
    bydate = register(up)
    predictions,paired = {},{}
    path = Path(retag).resolve()
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        root = Path(tmp)
        variants = tables(path,root)
        for version in VERSIONS:
            print('rebuilding',version)
            s,study = rebuild(up,root,variants[version],version)
            full,pairs = run_world(s,study,bydate)
            predictions[version],paired[version] = full,pairs
            first = predictions['original']
            print('relative to original lost',len(first.keys()-full.keys()),
                  'added',len(full.keys()-first.keys()))
            gain,pooled,pos = summary(full,bydate,full)
            if version=='original':
                assert len(full)==462 and pos==4
                assert round(gain,8)==.01390547 and round(pooled,8)==.00432730
                initial = {c['line']:(c['joiner_line'],c['reference_next'],c['y']) for c in panel}
                ref = {k for k in pairs if k[3] in initial}
                assert len(initial)==len(ref)==52
                assert all((k[5],k[8],k[-1])==initial[k[3]] for k in ref)
                assert round(bounds([pairs[k] for k in sorted(ref)],'ref')[0],8)==.01114231
                print('FL95 original full and paired reference scores verified')
    shared = set.intersection(*(set(x) for x in predictions.values()))
    print('exact common scored keys',len(shared))
    for v in VERSIONS:
        print('common',v)
        summary(predictions[v],bydate,shared)
    shared_pair = shared&ref
    print('unchanged paired reference keys',len(shared_pair))
    if {k[0] for k in shared_pair}==HELD:
        for v in VERSIONS:
            part = [paired[v][k] for k in sorted(shared_pair)]
            print('simultaneous common reference',v,'gain %+.8f'%bounds(part,'ref')[0],
                  'order-B %+.8f'%bounds(part,'ref','order','B')[0])
    else:
        print('abstain, missing date')


if __name__=='__main__':
    main(*sys.argv[1:])
