"""S53 independent audit of controls, checksums, medians and same-scene rules."""
from pathlib import Path
import csv,hashlib,itertools,json,sys,statistics,time
import numpy as np
ROOT=Path(__file__).resolve().parent
NAMES=('EarlyGap','LateGap','CoreOut','CoreWithIn','WideOut','WideWithIn',
       'Gain','Delay','Drift','Smooth','Noise')
MODELS=('Original','Gain','FIR','Drift')
REGIONS=('Full','Tail')
POLICIES=('Matched','Raw')
FLAGS=('aligned','shape','explained')
GROUPS={'Remote':NAMES[:2],'Exterior':NAMES[2:6]}


def sha(n):
    return hashlib.sha256((ROOT/n).read_bytes()).hexdigest()


def read(tag):
    with (ROOT/('s53-'+tag+'.csv')).open(newline='') as f:
        return list(csv.DictReader(f))


def controls(draw,k):
    gen=np.random.default_rng(np.random.SeedSequence([26122753,draw,k]))
    x=gen.normal(size=443)
    for _ in range(8):
        x=(x[:-1]+x[1:])*.5
    return x*.06*np.sqrt(len(x))/np.linalg.norm(x)


def verify_fits(meta):
    assert meta['fits']==sha('s53-fits.npz') and meta['minimum_ratio']>1e-10
    assert len(meta['scripts'])==5
    for k,v in meta['scripts'].items():
        text=(ROOT/('s53_'+k+'.py')).read_text(encoding='utf8')
        assert hashlib.sha256(text.encode()).hexdigest()==v
    for key,val in meta['source'].items():
        assert sha(key)==val
    with np.load(ROOT/'s53-fits.npz',allow_pickle=False) as f:
        raw,res,cross=f['raw'],f['residual'],f['cross']
    for d in range(24):
        for p,v in itertools.product(range(2),repeat=2):
            assert np.max(abs(controls(d,0)-raw[d,p,9,v]))<1e-13
            assert np.max(abs(controls(d,v+1)-raw[d,p,10,v]))<1e-13
    current=np.sum(raw**2,axis=-1)
    for m in range(3):
        null=max(float(abs(a[:,:,6+m,m]).max()) for a in (res,cross))
        assert null<1e-9 and abs(null-meta['maxima'][MODELS[m+1]])<1e-13
        left=np.sum(res[:,:,:,m]**2,axis=-1)
        assert np.all(left<=current+1e-10)
        current=left


def combine(pool,items,m,flag,r):
    return set.intersection(*(pool[e,m,p,flag,r] for e in items for p in POLICIES))


def toy():
    groups=GROUPS['Exterior']
    pool={(e,'Drift',p,'shape',r):set(range(20)) for e,p,r in
          itertools.product(groups,POLICIES,REGIONS)}
    def both():
        return set.intersection(*(combine(pool,groups,'Drift','shape',r) for r in REGIONS))
    assert len(both())==20
    pool['CoreOut','Drift','Matched','shape','Tail']=set(range(1,21))
    assert len(both())==19
    print('PASS disjoint missing draws fail joint gate')


def main():
    start=time.process_time()
    ledger=json.loads((ROOT/'s53-ledger.json').read_text())
    assert len(ledger['files'])==4 and sha('s53-seal.json')==ledger['seal']
    for key,val in ledger['files'].items():
        assert sha(key)==val
    meta=json.loads((ROOT/'s53-seal.json').read_text())
    verify_fits(meta)
    with (ROOT/'s52-measures.csv').open(newline='') as f:
        old={(w['effect'],w['policy'],int(w['draw']),w['region']):w for w in csv.DictReader(f)
             if w['effect'] in NAMES[:6]}
    assert len(old)==576
    table=read('measures')
    bins={(e,m,r):[] for e,m,r in itertools.product(NAMES,MODELS,REGIONS)}
    pool={(e,m,p,flag,r):set() for e,m,p,flag,r in
          itertools.product(NAMES,MODELS,POLICIES,FLAGS,REGIONS)}
    for w in table:
        e,m,r,p,d=w['effect'],w['model'],w['region'],w['policy'],int(w['draw'])
        bins[e,m,r].append(w)
        for flag in FLAGS:
            if int(w[flag]):
                pool[e,m,p,flag,r].add(d)
        if m=='Original' and e in NAMES[:6]:
            q=old.pop((e,p,d,r))
            assert q['aligned']==w['aligned']
            for key in ('rms_B','rms_E','sync','shift','other'):
                assert abs(float(q[key])-float(w[key]))<1e-9
    assert not old
    gates=json.loads((ROOT/'s53-gates.json').read_text())
    assert gates['old_max']<1e-9
    counts={}
    summaries={(w['effect'],w['model'],w['region']):w for w in read('summary')}
    ids={(w['effect'],w['model'],int(w['draw'])):w for w in read('draws')}
    assert len(summaries)==104 and len(ids)==1248
    inventory={k:(k,) for k in NAMES}
    inventory.update(GROUPS)
    for tag,items in inventory.items():
        counts[tag]={}
        for m in MODELS:
            blocks={}
            for r in REGIONS:
                s=summaries.pop((tag,m,r))
                cells=[w for e in items for w in bins[e,m,r]]
                assert len(cells)==48*len(items)
                for name in ('retain','predict','rms','sync','shift','other'):
                    suffixes=['_B','_E'] if name in ('retain','predict','rms') else ['']
                    mid=statistics.median(float(w[name+v]) for v in suffixes for w in cells)
                    assert abs(float(s[name])-mid)<1e-9
                for flag in FLAGS:
                    blocks[flag+r]=combine(pool,items,m,flag,r)
                    assert len(blocks[flag+r])==int(s[flag])
            for flag in FLAGS:
                blocks[flag]=blocks[flag+'Full'] & blocks[flag+'Tail']
            for d in range(24):
                row=ids.pop((tag,m,d))
                for k,group in blocks.items():
                    assert int(row[k])==int(d in group)
            counts[tag][m]={k:len(a) for k,a in blocks.items()}
    assert not ids and not summaries and counts==gates['counts']
    valid=counts['Smooth']['Drift']['shape']>=20 and counts['Noise']['Drift']['shape']<=4
    assert gates['valid']==valid
    for k in GROUPS:
        a=counts[k]
        flags={m:valid and a[m]['explained']>=20 for m in MODELS[1:]}
        assert gates['decisions'][k]==dict(residual=valid and a['Drift']['shape']>=20,transfers=flags)
    print('PASS 576 old comparisons, RNG, 104 summaries, 1248 decisions and ledger. CPU',
          round(time.process_time()-start,3))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    if sys.argv[1:]==['--toy']:
        toy()
    else:
        main()
