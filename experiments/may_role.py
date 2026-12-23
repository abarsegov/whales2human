"""MR-01. python -IB may_role.py CU_INPUTS MAY_INPUTS"""
from pathlib import Path
from math import log
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import two_click_transfer as ct
import may_own_cycle as check

HZ,STEP,LIMIT = ct.HZ,ct.STEP,ct.LIMIT
# The first five columns are counts. Last two are additive log score differences.
A,B,H,U,O,Q,V = range(7)


def screen(folder,files):
    sheets = check.load_s04(folder)
    assert len(sheets)==30
    flags = {}
    for rule,num in [('wearer',9),('any',21)]:
        prepared,counts = check.prepare(sheets,dup_rule=rule)
        assert counts['flagged_rows']==num
        found = {s['stem']:sorted(r['line'] for r in s['rows'] if r['flag'])
                 for s in prepared if s['stem'] in files}
        assert found.keys()==files.keys()
        flags[rule] = {k:v for k,v in found.items() if v}
        print('screen',rule,num,'retained',flags[rule],flush=True)
    return flags


def fits(root):
    x,y,_ = ct.training(root)
    return [ct.cu.fit(x[:,list(range(10))+ct.ARMS[a]],y[:,0]) for a in ['base','Q','D']]


def measure(x,y,coef,anchors,overlap):
    ans = []
    for i,b in enumerate(coef):
        logit = x[:,:10]@b[:10]
        if i:
            logit += b[10]*x[:,9+i]
        ans.append(-np.logaddexp(0,(1.-2*y)*logit))
    return np.array([anchors,len(y),y.sum(),y@(x[:,10]>0),overlap,
                     (ans[1]-ans[0]).sum(),(ans[1]-ans[2]).sum()])


def direct(file,flips,coef):
    frames,rows = file
    own,other = [],[]
    for r in rows:
        (own if r.wearer!=(r.line in flips) else other).append(r)
    anchors = overlap = 0
    x,y = [],[]
    for i,p in enumerate(own):
        nxt = own[i+1].start if i+1<len(own) else frames+1
        if nxt<=p.end:
            overlap += 1
            continue
        if p.end+LIMIT>frames:
            continue
        anchors += 1
        for k in range(1,99):
            c = p.end+k*STEP
            if nxt<=c:
                break
            x.append(ct.annotation_features(c,p,own[i-1] if i else None,own,other))
            y.append(float(nxt<=c+STEP))
    return measure(np.asarray(x).reshape(-1,13),np.array(y),coef,anchors,overlap)


class Timeline:
    def __init__(self,file,coef):
        self.frames,rows = file
        self.b = coef
        self.lines = np.array([r.line for r in rows])
        self.wear = np.array([r.wearer for r in rows])
        self.s = np.array([r.start for r in rows])
        self.e = np.array([r.end for r in rows])
        self.second = np.array([r.marks[1] if len(r.marks)>1 else self.frames+1 for r in rows])
        self.ticks = np.arange(1,99)*STEP

    def __call__(self,flips):
        is_w = self.wear.copy()
        for line in flips:
            is_w ^= self.lines==line
        s,e = self.s[is_w],self.e[is_w]
        if not len(s):
            return np.zeros(7)
        prev = np.r_[-1,np.diff(s)]
        nxt = np.r_[s[1:],self.frames+1]
        mask = (e+LIMIT<=self.frames)&(nxt>e)
        e0 = e[mask]
        # New grid and return for each retained wearer anchor.
        a,k = np.nonzero(e0[:,None]+self.ticks<nxt[mask,None])
        c = e0[a]+self.ticks[k]
        y = (nxt[mask][a]<=c+STEP).astype(float)
        age = np.log1p(self.ticks[k]/HZ)
        gap = prev[mask][a]
        valid = (3*HZ<=2*gap)&(2*gap<=16*HZ)
        err = np.where(valid,np.abs(c-s[mask][a]+9*HZ//20-gap)/HZ,4.)
        r = self.s[~is_w]
        second = self.second[~is_w]

        def counts(stream,duration,lag=0):
            return np.log1p(np.searchsorted(stream,c-lag*HZ)-np.searchsorted(stream,c-duration*HZ))

        def exposure(times):
            # Multiple overlapping outside rows are possible.
            out = np.zeros(len(times),bool)
            for start,second_mark in zip(r,second):
                if start<second_mark<=start+HZ:
                    out |= (second_mark<times)&(times<=start+HZ)
            return log(2)*out

        x = np.column_stack([np.ones(len(c)),age,age**2,err<=.5,~valid,counts(s,60),
                             counts(r,60,2),counts(s,12),(e0[a]-s[mask][a])/HZ,
                             np.minimum(4.,err),exposure(c),exposure(c-HZ)])
        return measure(x,y,self.b,mask.sum(),(nxt<=e).sum())


def row_summary(row):
    detail = [int(x) for x in row[:5]]
    return str(detail)+' '+' '.join(f'{v/row[H]:+.9f}' if row[H] else 'n/a' for v in row[Q:])


def original(files,coef):
    by_file = {}
    for key,f in files.items():
        v = Timeline(f,coef)([])
        np.testing.assert_allclose(v,direct(f,[],coef),atol=1e-9,rtol=0)
        by_file[key] = v
    total = sum(by_file.values())
    print('original A bins hits Qhits overlaps Q-base Q-D',row_summary(total))
    np.testing.assert_array_equal(total[:5],[174,3466,166,28,1])
    assert abs(total[Q]/166-.038763)<1.e-6
    assert abs((total[Q]-total[V])/166-.006998)<1.e-6
    return by_file


def extreme(tables,column,direction):
    # Exact dynamic program. For each attainable number of hits, only
    # the smallest (or largest) numerator can give that ratio extremum.
    best = {0:(np.zeros(7),{})}
    for key,(rows,subsets) in tables.items():
        local = []
        for h in np.unique(rows[:,H]):
            idx = np.flatnonzero(rows[:,H]==h)
            pick = idx[np.argmin(direction*rows[idx,column])]
            local.append((rows[pick],subsets[pick]))
        update = {}
        for before,choices in best.values():
            for score,flips in local:
                v = before+score
                n = int(v[H])
                if n not in update or direction*v[column]<direction*update[n][0][column]:
                    update[n] = v,{**choices,key:flips}
        best = update
    if 0 in best:
        return best[0]
    return min(best.values(),key=lambda pair:direction*pair[0][column]/pair[0][H])


def summarize(tables,files,coef):
    passed = support = True
    for group in ['pool']+sorted(set(ct.DATES.values())):
        section = {k:v for k,v in tables.items() if group=='pool' or group==ct.DATES[k[:6]]}
        low = sum(v.min(axis=0) for v,_ in section.values())
        high = sum(v.max(axis=0) for v,_ in section.values())
        print('range',group,'A bins hits Qhits overlaps',low[:5].astype(int),high[:5].astype(int))
        support &= low[U]>=(20 if group=='pool' else 5)
        unchanged = sum(v[0] for v,_ in section.values())
        all_changed = sum(v[-1] for v,_ in section.values())
        dropped = sum((v[0] for v,_ in section.values() if len(v)==1),start=np.zeros(7))
        print('control',group,'original',row_summary(unchanged),'all',row_summary(all_changed),
              'drop',row_summary(dropped))
        for col in (Q,V):
            for d in (1,-1):
                row,choices = extreme(section,col,d)
                rebuilt = sum(direct(files[k],p,coef) for k,p in choices.items())
                np.testing.assert_allclose(row,rebuilt,atol=1e-8,rtol=0)
                witness = {k:p for k,p in choices.items() if p}
                print('extreme',group,'Q-base' if col==Q else 'Q-D',
                      'min' if d==1 else 'max',row_summary(row),'changed',witness)
                if d==1:
                    passed &= row[H]>0 and row[col]>0
                    if group=='pool' and col==Q:
                        passed &= row[col]>=.01*row[H]
    print('decision support, scores',bool(support),bool(passed),flush=True)


def main(train,may):
    files = {key:(frames,rows) for key,frames,rows in ct.recordings(may)}
    assert len(files)==17 and sum(len(rows) for _,rows in files.values())==399
    flags = screen(may,files)
    coef = fits(train)
    plain = original(files,coef)
    for rule,marked in flags.items():
        tables = {}
        for k,f in files.items():
            lines = marked.get(k,[])
            if not lines:
                tables[k] = plain[k][None,:],[()]
                continue
            calc = Timeline(f,coef)
            assert set(lines)<=set(calc.lines)
            options = [tuple(v for i,v in enumerate(lines) if (mask>>i)&1)
                       for mask in range(1<<len(lines))]
            scores = np.array([calc(v) for v in options])
            tables[k] = scores,options
            print('file',rule,k,len(options),flush=True)
        print('assignments',rule,1<<sum(map(len,marked.values())),flush=True)
        summarize(tables,files,coef)


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
