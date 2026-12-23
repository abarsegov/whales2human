"""CU-03. python -I common_outcomes.py DATA_ROOT."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common_grid import grid, fit, np, expit, BIG, ARMS


def evaluate(x,y,days,early,omit=None):
    keep = days!=omit
    x,y,days,early = x[keep],y[keep],days[keep],early[keep]
    late = y==1
    assert not np.any(early & late)
    q = x[:,10]>0
    print('omit',omit,'bins, early, late, Q early, Q late, Q early dates',
          len(y),early.sum(),late.sum(),sum(q&early),sum(q&late),len(set(days[q&early])))
    values = []
    for cols in ARMS[1:5]:
        a = x[:,[13,14,15]+cols]
        e,l = np.full((2,len(days)),np.nan)
        for d in sorted(set(days)):
            test = days==d
            tr = ~test & ~early
            e[test] = expit(a[test]@fit(a[~test],early[~test].astype(float)))
            l[test] = expit(a[test]@fit(a[tr],y[tr]))
        pp = np.column_stack([e,(1-e)*l,(1-e)*(1-l)])
        assert np.all((pp>0)&(pp<1)) and np.max(abs(pp.sum(1)-1))<1e-12
        p = pp[np.arange(len(days)),np.where(early,0,np.where(late,1,2))]
        first = np.log(np.where(early,e,1-e))
        second = np.where(early,0,np.log(np.where(late,l,1-l)))
        assert np.max(abs(np.log(p)-first-second))<1e-10
        marginal = np.log(np.where(late,pp[:,1],1-pp[:,1]))
        values.append(np.column_stack([first,second,np.log(p),marginal]))
    denom = np.array([early.sum(),late.sum(),early.sum()+late.sum(),late.sum()])
    print('cue, E per early, conditional L per late, joint per return bin, marginal L per late')
    for label,v in zip(('Q','D','P'),values[1:]):
        g = v-values[0]
        pooled = g.sum(0)/denom
        print(label,*(f'{a:.8f}' for a in pooled))
        if label=='Q':
            result = pooled
            dates,omit_one = [],[]
            for d in sorted(set(days)):
                mask = days==d
                dates.append(g[mask,0].sum())
                omit_one.append(g[~mask,0].sum()/early[~mask].sum())
                if omit is None:
                    print(d,'E L Q-E',sum(early&mask),sum(late&mask),sum(q&early&mask),
                          'total nats',*(f'{v:.6f}' for v in g[mask].sum(0)))
            print('positive early dates and deletion bounds',sum(v>0 for v in dates),
                  len(dates),min(omit_one),max(omit_one))
    return result,sum(q&early)>=50 and len(set(days[q&early]))>=5


def main(root):
    detail = []
    x,y,days,full = grid(root,detail)
    x,y,days = x[full],y[full],days[full]
    origins,early = np.array(detail,dtype=int)[full].T
    early = early.astype(bool)
    late = y==1
    q = x[:,10]>0
    assert (len(x),early.sum(),late.sum(),q.sum(),sum(q&late))==(17059,857,867,1476,69)
    a,b = set(origins[early]),set(origins[late])
    assert len(a)==sum(early) and len(b)==sum(late)
    print('distinct origins with an E or L / both',len(a|b),len(a&b))
    main_result,support = evaluate(x,y,days,early)
    drop,_ = evaluate(x,y,days,early,BIG)
    print('support',support,'pass',support and main_result[0]>=.01 and
          main_result[0]>main_result[1] and drop[0]>0)


if __name__=='__main__':
    main(Path(sys.argv[1]))
