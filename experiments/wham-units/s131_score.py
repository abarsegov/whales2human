"""S131 assignment lookup only after the observation and rank lock."""
from pathlib import Path
import sys,time
import numpy as np
from threadpoolctl import threadpool_limits
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s131_common import ROOT,read,digest,pins,output,encode,tab,index,eligible,US
from s130_lock import support,cells
from s130_score import score


def unpack():
    lock=read('s131-lock.json')
    assert lock['code']==pins() and lock['observations']==digest('s131-observations.npz')
    assert lock['ranks']==digest('s131-ranks.npy')
    assert lock['seal']==digest('s131-seal.json')
    assert read('s131-seal.json')['truth']==digest('s131-truth.json')
    truth=read('s131-truth.json')
    ids=index()
    assert np.array_equal(ids,truth['index'])
    with np.load(ROOT/'s131-observations.npz',allow_pickle=False) as z:
        ticks=z['times']
    rows=[]
    ok=True
    for d,c,r in np.ndindex(24,3,2):
        expected=np.array(truth['settings'][d][r]['samples'])*88200
        seq=[]
        details=[]
        for j in range(2):
            i=int(ids[d,c,j,r])
            for a,det in enumerate(['wh','ac']):
                v=ticks[i,a]
                t=v[v>=0]
                seq.append(t)
                slip=int(np.max(abs(t-expected))) if c<2 and len(t)==30 else None
                if c<2:
                    ok=ok and slip is not None and slip<=35*US
                details.append(dict(panel='BIN'[c],draw=d,record=r,slot=i,ms=30*j,detector=det,
                                    count=len(t),max_error_ticks=slip))
        use=eligible(seq)
        ok=ok and use==(c<2)
        rows.extend(dict(row,eligible=int(use)) for row in details)
    return ids,truth['settings'],rows,bool(ok)


def compare(x,values):
    h,v,u,d,t=values
    def both(y):
        return np.broadcast_to(y[:,:,None,:],h.shape)
    z=np.stack([-h,abs(v),abs(u),abs(d),t,np.roll(-h,15,axis=-1),both(abs(x)),both(cells(x))])
    info=support(x)
    records,results,_=score(x,z,info)
    # Every other predicate is unchanged from S130. Tail probabilities are dyadic.
    for a in results:
        a['forward_rule']*=int(a['p']<=.005)
        a['reverse_rule']*=int(a['reverse_p']<=.005)
    flags=[]
    for s in info:
        table={b['method']:b for b in results if b['upper_us']==s['upper_us']}
        assert not s['eligible'] or table['Y']['forward_rule']
        veto=any(table[key][f] for key in 'TR' for f in ('forward_rule','reverse_rule'))
        outcome='passed' if table['H']['forward_rule'] else 'failed'
        if not s['eligible']:
            outcome='unsupported'
        elif veto:
            outcome='control_stop'
        flags.append(dict(upper_us=s['upper_us'],primary=outcome))
    return info,records,results,flags


def main(check):
    start=time.process_time()
    ids,settings,detectors,ok=unpack()
    data={'s131-detectors.csv':tab(detectors)}
    rules={}
    if ok:
        data_rows=[[],[],[]]
        q=np.load(ROOT/'s131-ranks.npy',allow_pickle=False)
        for c,key in enumerate('BI'):
            x=np.array([[v['delays'][c] for v in draw] for draw in settings])*1000.
            values=q[:,ids[:,c].transpose(0,2,1),:30]
            assert values.shape==(5,24,2,2,30)
            support_rows,records,results,rules[key]=compare(x,values)
            if key=='B':
                assert all(a['pairs']==288 and a['draws']==24 for a in support_rows)
            for rows,incoming in zip(data_rows,[support_rows,records,results]):
                rows.extend(dict(panel=key,**a) for a in incoming)
        for n,rows in zip(('support','records','results'),data_rows):
            data['s131-'+n+'.csv']=tab(rows)
    gates=dict(eligible=ok,panels=rules,outer_replication=ok and rules['I'][-1]['primary']=='passed',
               unit_claim=False,field_claim=False)
    data['s131-gates.json']=encode(gates)
    for key,raw in data.items():
        output(key,raw,check)
    ledger=dict(lock=digest('s131-lock.json'),outputs={k:digest(k) for k in data})
    output('s131-ledger.json',encode(ledger),check)
    print('PASS S131 evaluation',digest('s131-ledger.json'),'eligible',ok,'CPU',round(time.process_time()-start,2))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Enable assertions')
    with threadpool_limits(1):
        main('--check' in sys.argv)
