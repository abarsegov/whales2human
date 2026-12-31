"""FL99. Only our fork-only clock models. No change to parent studies."""
from collections import defaultdict
from contextlib import redirect_stdout
import csv
from decimal import Decimal as D
import io
from pathlib import Path
import sys
import tempfile

sys.path.insert(0,str(Path(__file__).resolve().parent))
from joining import acquire
from forecast import check_prefix
from wearers import register, refit
from repairs import key, rebuild, run_world, tables
from cutoff import assess as block_score
from may import load_may, assess, report, scores


def parse(raw):
    return list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'),newline='')))


def partition(raw,source):
    rows = parse(raw)
    parts = defaultdict(set)
    timing = {}
    for r in rows:
        bout = int(D(r['Bout']))
        rec = r['REC']
        parts[rec].add(bout)
        t = D(r['TsTo'])
        timing[rec,bout] = min(timing.get((rec,bout),t),t)
    special = {key for key,v in parts.items() if len(v)>1}
    assert special=={'sw061b00'}
    assert len(parts['sw061b00'])==37
    count = sum(r['REC']=='sw061b00' for r in rows)
    if source:
        assert count==838
    print('source' if source else 'row repairs','multi-bout rows',count,'bouts',len(parts['sw061b00']))
    return rows,timing


def transform(raw):
    rows,timing = partition(raw,False)
    versions = dict(base=raw)
    for mode in ('numbers','both','split'):
        buf = io.StringIO(newline='')
        writer = csv.DictWriter(buf,fieldnames=list(rows[0]))
        writer.writeheader()
        for r in rows:
            out = dict(r)
            if r['REC']=='sw061b00':
                b = int(D(r['Bout']))
                if mode!='numbers':
                    out['REC'] = r['REC']+'_'+str(int(timing[r['REC'],b]))
                if mode!='split' and int(D(r['Whale']))!=1:
                    out['Whale'] = str(100*b+int(D(r['Whale'])))
            writer.writerow(out)
        versions[mode] = buf.getvalue().encode('utf-8')
        back = parse(versions[mode])
        assert len(back)==len(rows)
        mapping,inverse,renamed = {},{},{}
        for r,t in zip(rows,back):
            assert all(t[k]==v for k,v in r.items() if k not in ('REC','Whale'))
            if r['REC']!='sw061b00':
                assert r==t
                continue
            b = r['Bout']
            identity = (b,r['Whale'])
            altered = (b,t['Whale'])
            assert mapping.setdefault(identity,altered)==altered
            assert inverse.setdefault(altered,identity)==identity
            if mode!='numbers':
                assert renamed.setdefault(t['REC'],b)==b
        if mode!='numbers':
            assert len(renamed)==37
    return versions


def canonical(k):
    # Keep the recording identity except for the mechanically appended bout time.
    rec = 'sw061b00' if k[2].startswith('sw061b00_') else k[2]
    return (*k[:2],rec,*k[3:])


def analyze(up,root,raw,graph,name):
    s,study = rebuild(up,root,raw,name)
    elig = {(k.date,k.tag,k.line,k.t,k.pair[1].line,k.pair[1].t,k.cue)
            for k in study.pairs_all if k.date!='103'}
    runs = {canonical(key(k)):k.run for k in study.pairs if k.date!='103'}
    with redirect_stdout(io.StringIO()):
        ledger,_ = run_world(s,study,graph)
    pred = {canonical(k):v for k,v in ledger.items()}
    assert len(pred)==len(ledger) and pred.keys()==runs.keys()
    return elig,runs,pred


def transfer(up,root,raw,graph,may):
    s,original = rebuild(up,root,raw,'attached')
    study = s.Study(original.codas,one_clock=True)
    assert all(check_prefix(s,k)==(k.run,k.cue) for k in study.pairs_all)
    predict,g = refit(s,study,graph,set())
    parent,clips = load_may(up,root,may)
    return assess(parent,clips,predict),g


def print_delta(left,right):
    a,r,x = left
    b,t,y = right
    common = sorted(set(x)&set(y))
    n = sum(k[0]=='061' for k in common)
    altered = [k for k in common if r[k]!=t[k]]
    assert all(k[0]=='061' for k in altered)
    print('eligible lost/added',len(a-b),len(b-a),'scored lost/added',
          len(x.keys()-y.keys()),len(y.keys()-x.keys()),
          '061 changed histories',len(altered),'of',n)
    assert all(k[0]=='061' for k in (a^b)|(x.keys()^y.keys()))


def summarize(rows):
    sc = [r for r in rows if r[2]['nominal'][0] is not None]
    return tuple(round(scores([r for r in sc if r[0]==d])[0],8) for d in ('140','143'))


def main(source,retag,may,library=None):
    if library:
        sys.path.append(str(Path(library).resolve()))
    up = acquire(Path(source))
    path = Path(retag).resolve()
    graph = register(up)
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        root = Path(tmp)
        mended = tables(path,root)
        partition(mended['original'],True)
        versions = transform(mended['both'])
        for name in ('both','attached'):
            print('training roster',name)
            outcomes = {}
            for mode,raw in versions.items():
                print('boundaries',mode)
                outcomes[mode] = analyze(up,root,raw,graph,name)
                if mode=='split':
                    assert outcomes[mode]==outcomes['both']
                    print('recording-only separation identical to full separation')
                    continue
                ledger = outcomes[mode][-1]
                value,blocks,passed = block_score(mode,ledger,ledger,graph)
                block_score(mode,ledger,ledger,graph,'order','B')
                print('061 count',sum(k[0]=='061' for k in ledger),
                      'gain %+.8f'%blocks[graph['061']])
                if mode=='base':
                    expected = (465,.01560758,False) if name=='both' else (456,.02171507,True)
                    assert (len(ledger),round(value,8),passed)==expected
                if name=='attached' and mode!='base':
                    print_delta(outcomes['base'],outcomes[mode])
        pred = {}
        for mode in ('base','numbers','both'):
            print('May',mode)
            rows,g = transfer(up,root,versions[mode],graph,Path(may))
            pred[mode] = rows,g
            if mode=='base':
                assert summarize(rows)==(-.00167216,.03399252)
            elif mode=='numbers':
                assert pred['base']==pred['numbers']
                print('renaming has no effect on pooled histories')
            else:
                assert [r[:1]+r[2:] for r in rows]==[r[:1]+r[2:] for r in pred['base'][0]]
                report(rows,g)


if __name__=='__main__':
    main(*sys.argv[1:])
