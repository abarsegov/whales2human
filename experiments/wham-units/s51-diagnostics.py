"""S51 descriptive summaries of registered direct forecasts. No model fitting."""
from pathlib import Path
import hashlib,json,csv,statistics
ROOT=Path(__file__).resolve().parent
med=statistics.median
def table(name):
    with (ROOT/('s51-'+name+'.csv')).open(newline='') as f:
        return list(csv.DictReader(f))


def main():
    assert __debug__
    seal=ROOT/'s51-seal.json'
    ledger=ROOT/'s51-ledger.json'
    meta=json.loads(seal.read_text())
    ident=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    reg=json.loads(ledger.read_text())
    assert reg['seal']==ident(seal)
    assert all(ident(ROOT/name)==h for name,h in reg['files'].items())
    def extremes(field):
        v=[x[field] for x in meta['energy_error']]
        return [med(v),max(v)]
    stats={k:meta[k] for k in ('fit','maps','prior','tracks','projection_error','seconds')}
    for k in ('pulse','matched','raw'):
        stats[k]=extremes(k)
    preds=table('predictions')
    rows=table('measures')
    gates=json.loads((ROOT/'s51-gates.json').read_text())
    key=lambda r:(int(r['draw']),r['policy'],r['axis'],r['region'])
    hits={(*key(r),r['effect']):int(r['hit']) for r in rows}
    assert len(hits)==5760
    def record(r):
        gain=min(float(r['gain_'+i]) for i in 'BE')
        excess=min(float(r['excess_'+i]) for i in 'BE')
        has=min(hits[(*key(r),s)] for s in (r['source'],r['state']))
        assert int(r['forecast'])==int(gain>0 and excess>=.30)
        return gain,excess,has
    pairs=[('Solo','Local'),('Solo','Early'),('Solo','Late'),('Early','Local'),('Late','Local'),('Early','Late')]
    summary=[]
    for noise in ('Matched','Raw'):
        for axis in 'CRO':
            for src,state in pairs:
                for region in ('Full','Tail'):
                    selected=[r for r in preds if (r['policy'],r['axis'],r['source'],r['state'],r['region'])==(noise,axis,src,state,region)]
                    assert len(selected)==24 and {int(r['draw']) for r in selected}==set(range(24))
                    values=list(map(record,selected))
                    q=[float(r['q']) for r in selected if float(r['shared'])>=.01]
                    out=dict(policy=noise,axis=axis,source=src,state=state,region=region,
                             gain_B=med(float(r['gain_B']) for r in selected),
                             gain_E=med(float(r['gain_E']) for r in selected),
                             lower_gain=med(g for g,e,h in values),lower_excess=med(e for g,e,h in values),
                             q_n=len(q),q_median=med(q) if q else '',
                             positive=sum(g>0 for g,e,h in values),aligned=sum(e>=.30 for g,e,h in values),
                             both_hit=sum(h for g,e,h in values),
                             combined=sum(g>0 and e>=.30 and h for g,e,h in values))
                    summary.append(out)
    assert len(summary)==72
    diagnostics={}
    for src,tgt,axis in [(s,t,k) for s,t in pairs for k in ('C','R','O','Joint')]:
        effect=axis+'_'+src+'_'+tgt
        axes='CRO' if axis=='Joint' else axis
        sets=[]
        for d in range(24):
            sel=[record(r) for r in preds if r['axis'] in axes and (r['source'],r['state'])==(src,tgt)
                 and int(r['draw'])==d]
            assert len(sel)==len(axes)*4
            flags=[min(g for g,e,h in sel)>0,min(e for g,e,h in sel)>=.30,min(h for g,e,h in sel)>0]
            sets.append([*flags,all(flags)])
        counts=list(map(sum,zip(*sets)))
        assert counts[-1]==gates['counts'][effect]['Both']
        diagnostics[effect]=counts
    by_effect={}
    for label in gates['counts']:
        if '_' in label:
            continue
        names={'Persistence':['Local','Early','Late','Solo'],'Proximity':['LEarly','LLate'],
               'Omission':['EarlyGap','LateGap']}.get(label,[label])
        for part in ('Full','Tail','Both'):
            flags=[]
            for d in range(24):
                selected=[r for r in rows if r['effect'] in names and r['axis'] in ('R','O')
                          and (part=='Both' or r['region']==part) and int(r['draw'])==d]
                assert len(selected)==len(names)*(8 if part=='Both' else 4)
                size=min(min(float(r['rms_B']),float(r['rms_E'])) for r in selected)
                sim=min(float(r['excess']) for r in selected)
                flags.append((size>=.10,sim>=.30,size>=.10 and sim>=.30))
            breakdown=list(map(sum,zip(*flags)))
            assert breakdown[-1]==gates['counts'][label][part]
            by_effect[label+' '+part]=breakdown
    path=ROOT/'s51-forecast-summary.csv'
    v=ROOT/'s51-diagnostics.json'
    obj=dict(meta=stats,hashes=[ident(seal),ident(ledger)],parts=diagnostics,effects=by_effect)
    if path.exists() or v.exists():
        assert json.loads(v.read_text())==obj
        saved=table('forecast-summary')
        assert len(saved)==72
        assert all({k:str(v) for k,v in r.items()}==s for r,s in zip(summary,saved))
    else:
        with path.open('x',newline='') as f:
            out=csv.DictWriter(f,fieldnames=list(summary[0]),lineterminator='\n')
            out.writeheader()
            out.writerows(summary)
        with v.open('x') as f:
            json.dump(obj,f,indent=2,allow_nan=False)
    print('PASS 72 forecast summaries, 24 forecast and 39 effect decompositions')


if __name__=='__main__':
    main()
