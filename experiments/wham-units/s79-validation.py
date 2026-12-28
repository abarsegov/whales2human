"""Independent S79 integration test. Excluded draw 24 and artificial features only."""
from pathlib import Path
import runpy,sys
import numpy as np
from threadpoolctl import threadpool_limits
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
from s79predict import split,combine,geometry,interval,MODES
from s79score import scene,measure,summarize
from s79_source import DEN,ARMS,CASES,render,parameters,curves,polarity
r=runpy.run_path(str(root/'s79-replay.py'))


def main():
    w,info,_=render(24)
    output=[]
    records=[]
    locked={}
    groups={(a,m,c):[] for a in ARMS for m in MODES for c in CASES}
    rng=np.random.default_rng(100079)
    for case,c in enumerate(CASES):
        values=[]
        for receiver in (0,1):
            meta=info[receiver][case+1]
            t=np.asarray(meta['samples'],dtype=np.int64)*DEN
            targets=parameters(24,receiver)[1]
            changed=c in ('Swap','Switch')
            q=np.asarray(info[receiver][1+changed]['labels']) if c!='Noise' else None
            foil=np.asarray(info[receiver][2-changed]['labels']) if case<8 else None
            rank=r['ranked'](24,receiver,info[receiver])
            assert np.array_equal(rank,targets[2])
            y=rng.normal(size=(len(t),4))
            if case<4:
                y[:,0]+=20*q
            elif case<8:
                y[:,0]=50*curves(rank)[0]*(polarity(24,rank) if changed else 1)
            elif c=='Rank':
                y[:,0]+=20*rank
            tracks=[(t,y+rng.normal(size=y.shape)*.05) for i in range(12)]
            flags,en,gs=combine(tracks)
            labels=[split(g) for g in gs]
            geo=[geometry(g) for g in gs]
            extra=[interval(g,geo[j][2],geo[j][3]) for j,g in enumerate(gs)]
            final=[v[1] for v in extra]
            def offsets(items):
                return np.r_[0,np.cumsum(list(map(len,items)))]
            vals=[v.ravel() if v is not None else np.empty(0) for v in gs]
            z=dict(groups=np.arange(12).reshape(1,3,4),ready=np.array(flags).reshape(1,1,4),
                   counts=np.full((1,1,3,4),len(t)),energy=np.array(en).reshape(1,1,3),
                   g=np.concatenate(vals),ptr=offsets(vals),cuts=offsets(labels),calls=np.concatenate(labels),
                   stats=np.array([[*g[:2],extra[j][0]] for j,g in enumerate(geo)]),
                   final_ptr=offsets(final),final=np.concatenate(final))
            for index,name in [(2,'candidate'),(3,'binary')]:
                seq=[g[index] for g in geo]
                z[name]=np.concatenate(seq)
                z[name+'_ptr']=offsets(seq)
            row=r['audit_group'](z,0,0,tracks,meta['samples'],c,q,foil,rank)
            for m in MODES:
                record=measure(24,c,receiver,0,0,[meta],[{'H':t}]*12,z,m)
                r['compare_fields'](row[m],record)
                row[m]=record
            values.append(row)
        for arm in ARMS:
            for m in MODES:
                for d in range(24):
                    rows=[dict(v[m],draw=d,arm=arm) for v in values]
                    if arm in ('B','T') and case<4:
                        for item in rows:
                            item.update(hit=0,call=0)
                    pair=scene(d,c,arm,m,rows)
                    alt=r['aggregate'](rows)
                    r['compare_fields'](alt,pair)
                    output.append(pair)
                    groups[arm,m,c].append(alt)
                    for v in rows:
                        records.append(v)
                        locked[d,arm,c,v['receiver'],m]=v
    report,pairs=summarize(output,records)
    r['audit_totals'](groups,report,locked,{(v['arm'],v['mode'],v['draw']):v for v in pairs})
    assert not report['gates']['blind'] and report['gates']['both_shared']
    assert report['cross']['U']['V4']['trueSharp']==24
    assert report['gates']['magnitudeRank'] and report['gates']['magnitudeSharp_shared']
    assert report['totals']['H']['V4']['Rank']['candhit']==24
    print('PASS twelve cases on excluded draw 24, intervention tests and magnitude replay')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()
