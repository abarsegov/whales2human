"""S126 frozen placement conflict audit. Credits are computed in half points."""
from pathlib import Path
import sys,time
from math import comb
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from s112_common import ROOT,read,digest,encode,output,tab
from s125_lock import labels
from s126_lock import pins,FILES,METHODS

PANELS={'I':[3],'GS':[0,2],'G':[0],'S':[2],'C':[1]}
CHOICES='HRTU'


def cell(status,calls,y):
    # Shapes: draw by slot, and method by draw by slot.
    assert np.array_equal(status,calls[1]*calls[2])
    wrong=calls*y
    conflict=status<0
    match=status>0
    a=int(match.sum())
    b=int(conflict.sum())
    n=status.size
    old=int((match&(wrong[1]<0)).sum())
    credit=np.where(conflict,wrong+1,0)
    by=credit.sum(-1)
    cnt=conflict.sum(-1)
    assert np.array_equal(by[1]+by[2],2*cnt)
    choices=[]
    for tag,v,row in zip(METHODS,wrong,by):
        right=int((conflict&(v>0)).sum())
        miss=int((conflict&(v==0)).sum())
        err=b-right-miss
        assert row.sum()==2*right+miss
        choices.append(dict(choice=tag,correct=right,wrong=err,tied=miss,
                            score=(right+.5*miss)/b if b else None))
    h=choices[0]
    left=int((conflict&(calls[0]==calls[1])).sum())
    added=h['correct']+h['wrong']
    assert left<=added and b==added+h['tied']
    k=a+added
    err=old+h['wrong']
    summary=dict(events=n,agreed=a,agreed_errors=old,conflicts=b,unavailable=n-a-b,
                 pick_a=left,pick_b=added-left,pick_none=h['tied'],
                 coverage=a/n,accuracy=1-old/a if a else None,net=(a-2*old)/n,
                 new_coverage=k/n,new_accuracy=1-err/k if k else None,new_net=(k-2*err)/n)
    return summary,choices,by,cnt


def test(row,base,n):
    assert row.shape==base.shape==(12,)
    win=int((row>base).sum())
    lose=int((row<base).sum())
    p=sum(comb(12,j) for j in range(win,13))/4096
    gain=int(row.sum()-base.sum())
    return dict(wins=win,losses=lose,ties=12-win-lose,gain=gain/(2*n) if n else None,
                p=p,passed=int(n>=60 and 5*int(row.sum())>=6*n and 10*gain>=n and p<=.025))


def decide(tests):
    ans={}
    for mode in 'FV':
        def success(a):
            v=[x['passed'] for x in tests if x['readout']==mode and x['choice']==a]
            assert len(v)==8
            return all(v)
        ok={a:success(a) for a in CHOICES}
        controls=ok['U'] and not ok['R'] and not ok['T']
        ans[mode]=dict(choices=ok,controls=controls,primary=controls and ok['H'])
    return dict(readouts=ans,replace_consensus=False,temporal_claim=False,unit_claim=False)


def score(status,calls,y):
    overview=[]
    methods=[]
    draws=[]
    tests=[]
    for mode,st,x in zip('FV',status,calls):
        for tag,idx in [('both',np.arange(24)),('0',np.arange(12,24)),('1',np.arange(12))]:
            for panel,ids in PANELS.items():
                if tag!='both' and panel not in ['I','GS']:
                    continue
                key=dict(readout=mode,split=tag,panel=panel)
                signs=x[:,idx][:,:,ids].reshape(len(METHODS),len(idx),-1)
                group=st[idx][:,ids].reshape(len(idx),-1)
                truth=y[idx][:,ids].reshape(group.shape)
                summary,counts,by,n=cell(group,signs,truth)
                overview.append(dict(**key,**summary))
                methods.extend(dict(**key,**row) for row in counts)
                if tag=='both':
                    continue
                for d,col,k in zip(idx,by.T,n):
                    draws.append(dict(**key,draw=int(d),conflicts=int(k),
                                      **{a:int(v) for a,v in zip(METHODS,col)}))
                for a in CHOICES:
                    for ref in 'AB':
                        v=test(by[METHODS.index(a)],by[METHODS.index(ref)],int(n.sum()))
                        tests.append(dict(**key,choice=a,reference=ref,**v))
    return overview,methods,draws,tests,decide(tests)


def main(check):
    tic=time.process_time()
    lock=read('s126-lock.json')
    assert pins()=={k:lock[k] for k in ('prior','sources','code')}
    assert lock['files']=={k:digest(k) for k in FILES}
    summary,choices,draws,tests,gate=score(np.load(ROOT/FILES[2],allow_pickle=False),
                                         np.load(ROOT/FILES[1],allow_pickle=False),labels())
    tables={'s126-events.csv':tab(summary),'s126-choices.csv':tab(choices),'s126-draws.csv':tab(draws),
            's126-tests.csv':tab(tests),'s126-gates.json':encode(gate)}
    for name,buf in tables.items():
        output(name,buf,check)
    log=dict(lock=digest('s126-lock.json'),outputs={n:digest(n) for n in tables})
    output('s126-ledger.json',encode(log),check)
    print('PASS S126 evaluation',digest('s126-ledger.json'),'CPU',round(time.process_time()-tic,2))


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--check']):
        raise ValueError('Enable assertions')
    main('--check' in sys.argv)
