"""S79. Excluded engineering draw and artificial matrix decisions."""
import sys
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from s79_source import render,parameters,cycle,place,edges,frames,grid,origin,ARMS,CASES,SHIFTS,DEN
from s79_collect import measure,pack,compact
from s79_clean_check import verify
from s79_phase_check import verify_cycle
from s79_bands import clean_check
from s79_checks import verify_clock,verify_layout,derive_clock
from s79_predict import matrices,output,slot,unit,split,combine,quartet,MODES
from s79_score import measure as score,scene,gates,summarize
from s79_predict import geometry,extra,interval
from s79_source import curves,polarity
from s79_reference import residual,agree
from s79_bridge_check import bridge
from s79_geometry_check import reference as oracle
from s79_gram_check import reference,check_equal


def main():
    w,meta,_=render(24)
    assert verify(24,w,meta)<1.e-10
    lo,hi,err=clean_check(24,w)
    assert lo>159 and max(hi,err)<.01
    for k in SHIFTS:
        assert verify_clock(k,grid(k)) and np.array_equal(frames(k),derive_clock(k)[1])
        assert 256<(grid(k)[0]//DEN-origin(k))<(grid(k)[-1]//DEN-origin(k))<159744
    for r in range(2):
        packets=edges(24,r)
        for c in range(12):
            y=np.stack([place(w,c,r,packets,k) for k in SHIFTS])
            assert verify_layout(y,SHIFTS)==dict(different=0,worst=0.)
            for k,x in zip(SHIFTS,y):
                assert verify_cycle(*cycle(x))<1.e-10
                for t in meta[r][c+1]['samples']:
                    assert grid(k)[0]+1000*DEN<t*DEN<grid(k)[-1]-1000*DEN
                    idx=t-origin(k)
                    assert np.array_equal(x[idx-512:idx+512],w[c+1,r,t-512:t+512])
    f=np.random.default_rng(1977)
    rows=[None]*12
    buf=dict(ticks=np.zeros((12,459),np.int64),tracks=np.zeros((12,459)),
             groups=np.tile(np.arange(12).reshape(1,3,4),(576,1,1)))
    for p,k in enumerate(SHIFTS):
        for ph,x in enumerate(cycle(place(w,0,0,edges(24,0),k))):
            measure(rows,buf,4*ph+p,x,f.normal(size=(459,1280)),f.normal(size=(459,32)),
                    np.zeros(1280),grid(k),origin(k))
    for ids in buf['groups'][0]:
        compact(rows,ids)
    pack(rows,buf)
    z=output(buf)
    truth=[dict(meta[0][1],shift=0)]*12
    tracks=[matrices(buf,i) for i in range(12)]
    found={q:{a:t for a,(t,g) in tr.items()} for q,tr in enumerate(tracks)}
    for j,a in enumerate(ARMS):
        tr=[u[a] for u in tracks]
        ok,energy,gs=combine(tr)
        assert z['ready'][0,j].tolist()==ok
        assert np.allclose(energy,z['energy'][0,j])
        for m,g in enumerate(gs):
            pred,cut=slot(z,575,j,m)
            assert (pred is None and g is None) or np.array_equal(g,pred)
            assert np.array_equal(cut,split(g))
            direct=extra(z,14*575+2*j+m)
            check=oracle(g)
            gap,last=bridge(g,*check[2:])
            np.testing.assert_allclose(direct[:3],[*check[:2],gap],atol=1e-9,rtol=0)
            assert [v.tolist() for v in direct[3:]]==[*check[2:],last]
            item=score(24,'Match',0,j,0,truth,found,z,MODES[m])
            row=scene(24,'Match',a,MODES[m],[item,item])
            if a=='U':
                assert row['valid'] and row['hit'] and row['oldhit']
    signs=parameters(24,0)[1][1][:,None]
    t=np.arange(30)*3000*DEN
    x=[signs*i for i in (1,2,4,8)]
    k,v,e=quartet(x)
    assert abs(e-1)<1.e-12
    check_equal((k,v),reference(x))
    assert np.allclose(k,v) and np.array_equal(split(v),signs[:,0]*signs[0,0])
    for x in ([signs,-signs,signs,-signs],[signs]*3+[np.zeros_like(signs)]):
        k,v,e=quartet(x)
        check_equal((k,v),reference(x))
        assert v is None
    for dim in (1,4,32,1280):
        x=[f.normal(size=(30,dim)) for _ in range(4)]
        check_equal(quartet(x)[:2],reference(x))
    # A balanced quadrature across grid phases cancels the time-varying terms.
    theta=2*np.pi*np.arange(30)/30
    x=[np.column_stack((signs,np.cos(theta+h),np.sin(theta+h),np.cos(2*theta+2*h)))
       for h in np.pi*np.arange(4)/2]
    k,v,e=quartet(x)
    check_equal((k,v),reference(x))
    assert e>0 and np.linalg.norm(k-v)>.1
    assert combine([(t,signs)]*11+[(t+1121*DEN,signs)])[2]==[None,None]
    assert combine([(t,signs)]*11+[(t[:-1],signs[:-1])])[2]==[None,None]
    assert combine([(t,signs)]*11+[(t+1120*DEN,signs)])[2][1] is not None
    rank=parameters(24,0)[1][2]
    axis=np.column_stack((np.sin(theta),np.cos(theta)))
    for g in [None,np.eye(30)-1/30,np.zeros((30,30)),signs@signs.T,np.outer(rank,rank),axis@axis.T]:
        expected=oracle(g)
        stats=geometry(g)
        np.testing.assert_allclose(stats[:2],expected[:2],atol=1.e-9,rtol=0)
        assert tuple(v.tolist() for v in stats[2:])==expected[2:]
    assert len(geometry(signs@signs.T)[3])==30
    assert len(geometry(np.outer(rank,rank))[2])==30 and not len(geometry(np.outer(rank,rank))[3])
    assert geometry(axis@axis.T)[0]<1.e-10 and not len(geometry(axis@axis.T)[3])
    integration(meta)
    print('PASS S79 engineering draw 24, twelve conditions, geometry and 8064 slots')


def integration(meta):
    scenes=[]
    records=[]
    f=np.random.default_rng(771)
    # Use excluded draw 24, replicating its artificial outputs to exercise all table dimensions.
    for c,case in enumerate(CASES):
        two=[]
        for receiver in (0,1):
            info=meta[receiver][c+1]
            t=np.asarray(info['samples'],np.int64)*DEN
            z=parameters(24,receiver)[1]
            theta=np.arange(30)*2*np.pi/30
            if case in CASES[:9]:
                rank=z[2]
                flip=polarity(24,rank) if case in ('Swap','Switch') else 1
                if case in CASES[:4]:
                    v=z[1]*flip+.002*f.normal(size=30)
                elif case=='Rank':
                    v=rank
                else:
                    v=curves(rank)[0]*flip
                x=v.reshape(-1,1)
            else:
                x=f.normal(size=(len(t),5))
            g=unit((x-x.mean(axis=0))@(x-x.mean(axis=0)).T) if len(t) else None
            r,l,cand,dec=geometry(g)
            gap,final=interval(g,cand,dec)
            prev=split(g)
            def ptr(v):
                return np.arange(3)*len(v)
            flat=g.ravel() if g is not None else np.empty(0)
            save=dict(groups=np.arange(12).reshape(1,3,4),counts=np.full((1,1,3,4),len(t)),
                      ptr=ptr(flat),g=np.tile(flat,2),cuts=ptr(prev),calls=np.tile(prev,2),
                      stats=np.tile([r,l,gap],(2,1)),final=np.tile(final,2),final_ptr=ptr(final),candidate=np.tile(cand,2),candidate_ptr=ptr(cand),
                      binary=np.tile(dec,2),binary_ptr=ptr(dec))
            row=score(24,case,receiver,0,0,[info],[{'H':t}]*12,save,'V4')
            if case in ('Match','Sharp','Rank'):
                for tag in (('Rank','Sharp') if case=='Match' else (case,)):
                    assert abs(residual(g,cand,z[2],tag=='Sharp')-row['corr'+tag])<1.e-8
            if case in CASES[:9]:
                target=z[1]*(polarity(24,z[2]) if case in ('Swap','Switch') else 1)
                assert agree(cand,target)==row['correct']==30
            two.append(row)
        for a in ARMS:
            for m in MODES:
                for d in range(24):
                    rows=[dict(v,arm=a,mode=m,draw=d) for v in two]
                    if a in ('B','T') and case in CASES[:4]:
                        for row in rows:
                            row.update(call=0,hit=0)
                    records.extend(rows)
                    scenes.append(scene(d,case,a,m,rows))
    summary,pairs=summarize(scenes,records)
    assert len(pairs)==336 and summary['gates']['control'] and not summary['gates']['blind']
    assert summary['gates']['magnitudeRank'] and summary['gates']['magnitudeSharp']
    v=summary['cross']['U']['V4']
    assert v['both']==v['trueSharp']==v['trueRank']==v['calibration']==24
    assert v['binarySwapMedian']==16 and v['steepBackMedian']==30
    assert v['nullRank']==v['nullSharp']==0
    assert summary['gates']['interventionControl'] and summary['gates']['rankControl']
    assert summary['gates']['sharpControl'] and summary['gates']['both_shared']
    assert all(summary['totals']['H']['V4'][c]['call']==24 for c in CASES[4:8])
    for v in records:
        if v['case']=='Swap' and v['arm']=='H' and v['mode']=='V4' and v['receiver']==1:
            v['wrong']=28
    other,_=summarize(scenes,records)
    assert not other['gates']['binary'] and other['gates']['steep']
    assert other['cross']['H']['V4']['binarySwap']==0


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Assertions required')
    with threadpool_limits(limits=1):
        main()
