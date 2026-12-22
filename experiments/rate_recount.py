"""Aggregate cross-check using explicit raw rotations and endpoint depths."""
import sys, math, contextlib, io
from pathlib import Path
import numpy as np, pandas as pd
code, table, archive = map(Path, sys.argv[1:])
sys.path.insert(0, str(code))
import buzz_depth_pull as p
from buzz_opening import inputs, history
with contextlib.redirect_stdout(io.StringIO()):
    tags = p.minutes(table, ['199','182','186'])
    marks, openings = inputs(archive, ['199','182','186'])
    train = p.build('199', tags, marks, openings)
    test = pd.concat([p.build(d, tags, marks, openings) for d in ['182','186']], ignore_index=True)
    pred = p.fit(train)(test)
train = train[np.isfinite(train.y)]
assert len(train)==117 and len(test)==169 and len(pred)==169
print('fit',len(train),'issued',len(test),'scored',len(pred))
x = np.stack(train.x); y = train[['y','rate']].to_numpy()
mu=x.mean(0); sd=x.std(0); sd[sd==0]=1
z=(x-mu)/sd
coef=np.linalg.lstsq(np.vstack([z, np.sqrt(30)*np.eye(z.shape[1])]), np.vstack([y-y.mean(0), np.zeros((z.shape[1],2))]), rcond=None)[0]
xt=np.stack(pred.x); fitted=y.mean(0)+(xt-mu)/sd@coef
assert np.allclose(fitted[:,0],pred.context)
expected=fitted[:,1]; assert np.allclose(np.clip(pred.rate-expected,-10,10),pred.u)
pred=pred.assign(expected=expected)
meanrate=train.rate.mean()
bykey={b.key:b for group in marks.values() for b in group}
def stale(row):
    cur=bykey[row.A]; span=(tags[cur.tag][0].us,tags[cur.tag][-1].us+p.MIN)
    candidates=[b for b in marks[cur.tag] if b.end < cur.start and b.start>=span[0] and b.end<=span[1] and math.isfinite(b.depth) and math.floor(b.depth/250)==row.band and b.key in openings and history(b,openings[b.key]) is not None]
    return openings[max(candidates,key=lambda b:(b.end,b.key)).key].rate if candidates else np.nan
pred['stale']=[stale(r) for r in pred.itertuples()]
def loss(g, rates):
    return np.mean((g.y.to_numpy()-g.context.to_numpy()-0.5*g.sign.to_numpy()*np.clip(np.asarray(rates)-g.expected.to_numpy(),-10,10))**2)
for tag,g in pred.groupby('B'):
    vals=[]
    for band,h in g.groupby('band'):
        rates=h.rate.to_numpy()
        vals.append((len(h),np.mean([loss(h,np.roll(rates,k)) for k in range(len(h))])))
    rot=sum(n*v for n,v in vals)/len(g)
    m=g[np.isfinite(g.stale)]
    print(tag,'n',len(g),'actual',round(loss(g,g.rate),2),'constant',round(loss(g,np.full(len(g),meanrate)),2),'raw_rotation',round(rot,2),'matched',len(m),'matched_actual',round(loss(m,m.rate),2) if len(m) else None,'matched_stale',round(loss(m,m.stale),2) if len(m) else None,'matched_constant',round(loss(m,np.full(len(m),meanrate)),2) if len(m) else None)

# Direct checks of the reported movements using depths on the original tracks.
byrow = {minute.row: minute.depth_first for track in tags.values() for minute in track}
for tag, rows in pred.groupby('B'):
    flips = reachable = wins = 0
    for case in rows.itertuples():
        start = byrow[case.row]
        layer = bykey[case.A].depth
        end = byrow[case.row+1]
        context = start+case.context
        updated = start+case.cue
        assert abs(end-start-case.y) < 1e-8
        def toward(q):
            return q > start if layer > start else q < start
        def nearer(q):
            return min(start, 2*layer-start) < q < max(start, 2*layer-start)
        flips += int(toward(context) != toward(updated))
        assert nearer(context) == nearer(updated)
        can = toward(context-5) != toward(context+5)
        reachable += int(can)
        wins += int(can and toward(end) != toward(context))
    print(tag,'changed, reachable, correctable',flips,reachable,wins)
    assert flips == 0
