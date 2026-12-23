"""ED-04 | python -IB duration_wearer.py CHECKOUT S19A_CSV S06_DIR [...]"""
from collections import Counter
from decimal import Decimal
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from duration_forward import LABELS,design,fmt,fold,load,ridge,select
from duration_earlier import paired


def identities(rows,chosen):
    expected = {'sw078a':5151,'sw085a':5151,'sw090b':5151,'sw100b':5979}
    ids = {}
    for g,(tag,_,spaced) in chosen.items():
        marks = Counter(r['IDN'].strip() for r in rows[tag] if r['Focal'] in ('1','1.0'))
        print('check IDN',g,tag,sorted(marks.items()),'decisions',len(spaced))
        values = {Decimal(v) for v in marks if v and v.lower() not in ('na','nan','unid')}
        if len(values)!=1:
            continue
        val, = values
        if val<=0 or val in (9999,65535) or val!=int(val):
            continue
        assert tag not in expected or val==expected[tag]
        ids[g] = int(val)
    return ids


def forecasts(train,test,correction):
    x = np.vstack(train)
    w = np.concatenate([np.full(len(a),1/(len(a)*len(train))) for a in train])
    if correction:
        delta = x[:,2]-x[:,1]
        adjust,b = ridge(x[:,0:1],delta,w,test[:,0:1])
        v = test[:,1]
        est = [v,v+w@delta,v+adjust]
    else:
        y = x[:,-1]
        est = [np.zeros(len(test)),np.full(len(test),w@y),test[:,2]]
        for cols in [slice(-2,-1),slice(None,-2),slice(None,-1)]:
            pred,b = ridge(x[:,cols],y,w,test[:,cols])
            est.append(pred)
    return np.array(est)


def compare(data,ids,label,correction=False):
    print('audit',label,'group wearer n',('persist mean joint' if correction else LABELS))
    scores = {}
    for subject in sorted(set(ids.values())):
        train = [v for k,v in data.items() if ids[k]!=subject]
        groups = [g for g in data if ids[g]==subject]
        combined = np.vstack([data[g] for g in groups])
        preds = forecasts(train,combined,correction)
        pos = 0
        for g in groups:
            test = data[g]
            n = len(test)
            p = preds[:,pos:pos+n]
            pos += n
            other = {k:v for k,v in data.items() if k==g or ids[k]!=ids[g]}
            alone = forecasts([v for k,v in other.items() if k!=g],test,correction)
            np.testing.assert_allclose(p,alone,atol=1e-10)
            err = abs(p-test[:,-1]).mean(axis=1)
            if not correction:
                np.testing.assert_allclose(err,fold(other,g)[0],atol=1e-10)
            print('row',label,g,subject,n,fmt(err))
            scores[g] = err
        assert pos==len(combined)
    group = np.mean(list(scores.values()),axis=0)
    per_id = []
    for subject in sorted(set(ids.values())):
        m = np.mean([scores[g] for g in data if ids[g]==subject],axis=0)
        per_id.append(m)
        print('subject',label,subject,fmt(m))
    animal = np.mean(per_id,axis=0)
    for name,e in [('group',group),('wearer',animal)]:
        print('summary',label,name,fmt(e),'gain % vs fitted and carry',
              fmt(100*(1-e[-1]/e[[-2,0 if correction else 2]])))
    return group[0 if correction else 2]


def run(rows,sensors):
    chosen = select(rows,sensors)
    ids = identities(rows,chosen)
    if len(ids)!=len(chosen) or len(set(ids.values()))<2:
        print('decision unresolved or insufficient wearers')
        return
    repeats = [g for g in chosen if list(ids.values()).count(ids[g])>1]
    print('support wearers',len(set(ids.values())),'repeat groups',len(repeats),
          'repeat decisions',sum(len(chosen[g][2]) for g in repeats))
    past_v = []
    for thin in [True,False]:
        val = compare(design(chosen,sensors,thin),ids,'primary' if thin else 'dense')
        past_v.append(val)
    for name,data in zip(['forward','earlier'],paired(chosen,sensors)):
        past_v.append(compare(data,ids,name,True))
    np.testing.assert_allclose(past_v,[.0977264,.0885640,.0977264,.1052035],atol=5.01e-8,rtol=0)
    print('check persistence and separate prediction agreement')
    print('decision',('insufficient wearer groups' if len(set(ids.values()))<5 else 'sensitivity only'))


if __name__=='__main__':
    run(*load(*map(Path,sys.argv[1:])))
