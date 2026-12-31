"""FL168. Two secondary analyses use the same pre-exposure predicate."""
from pathlib import Path
import subprocess,sys,warnings
from types import ModuleType

import numpy as np
import rdata

sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit import FIELDS,INF,blob,initial

PIN = '17a427defdd6b1d084c02b253203027dbef7eb91'


def module(name,source,expect):
    src = source.replace(b'\r\n',b'\n')
    assert blob(src)==expect
    mod = ModuleType(name)
    sys.modules[name] = mod
    exec(compile(src,name+'.py','exec'),mod.__dict__)
    return mod


def study(file):
    def git(leaf):
        return subprocess.check_output(['git','show',PIN+':experiments/joint-feeding-state/'+leaf],
                                       cwd=Path(__file__).resolve().parents[2])
    gate = module('gating',file.read_bytes(),'47673c47243c2c4995532046c87d8bd1aba5e33f')
    loader = module('loader',git('loader.py'),'b068b057bb47d8dec324870a9c8f7f290f5f6a2b')
    state = module('state',git('score.py'),'0d7d70055cc5e8cefc7af7e332cf4271c03f0e5d')
    assert state.GROUPS==gate.GROUPS
    return gate,state


def changed(root,before,groups):
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        raw = rdata.read_rda(root/'Supplementary_data.Rdata')
    f = raw['mtab']
    ids = np.asarray(f.ind,str)
    clock = np.rint(np.asarray(f.datetime,float)*1000)
    base,exp = [np.asarray(raw['fitBool_'+v],float).ravel()==1 for v in ('baseline','exposures')]
    fields = np.column_stack([np.asarray(f[k],float) for k in FIELDS])
    after = dict(before)
    moved = []
    for day,prefix,tags in groups:
        if not day.startswith('2019'):
            continue
        for suffix in tags:
            name = prefix+suffix
            r = before[name]
            loc = np.flatnonzero((ids==name)&np.isfinite(clock))
            loc = loc[np.argsort(clock[loc],kind='stable')]
            t,b,e,v = clock[loc].astype(np.int64),base[loc],exp[loc],fields[loc]
            assert np.array_equal(t,r['t']) and np.array_equal(b,r['base'])
            assert np.array_equal(t<min(t[e],default=INF),r['pre'])
            lo,hi = initial(t,b,e,v)
            pre = np.zeros(len(t),bool)
            pre[lo:hi] = True
            assert np.all(r['unique'][pre])
            end = min((int(stamp) for stamp,vals in zip(t,v) if any(q>0 for q in vals)),default=INF)
            moved.append((int(sum(r['pre']&b)),int(sum(pre)),int(sum(pre!=(b&(t<end))))))
            after[name] = dict(r,pre=pre)
    assert len(moved)==9
    print('nine 2019 tags, prior qualifying bins, initial bins, discrepancies vs first positive',
          *np.sum(moved,axis=0))
    return after


def keys(d,joint):
    names = ['g','pair','t','s'] if joint else ['g','direction','t']
    k = list(zip(*(d[f] for f in names)))
    assert len(set(k))==len(k)
    return set(k)


def show(d,flag):
    if flag:
        r,p,ll = joint.aggregate(d,*joint.nested(d,.1))
        stats = [r['nll'][k] for k in ['R','J','D']]
        for k in ['R','J','D']:
            assert np.max(np.abs(p[k].sum(axis=1)-1))<1e-10
        label = 'joint R J D'
    else:
        r = gate.score(d)
        stats = [r['brier'][k] for k in 'RJCG']
        label = 'gating R J C G'
    print(label,'n groups supported',r['n'],r['groups'],r['supported'],
          *('%.9f'%x for x in stats),'relative %.9f'%r['relative_gain'],
          'status',r.get('verdict','secondary'))
    return r


def inspect(model,flag,before,after):
    raw = model.extract(before,'primary')[0]
    old = model.extract(before,'pre')[0]
    ins = model.extract(after,'primary')[0]
    for k in raw:
        if raw[k].dtype.kind=='f':
            assert np.array_equal(raw[k],ins[k],equal_nan=True)
        else:
            assert np.array_equal(raw[k],ins[k])
    if flag:
        assert len(raw['g'])==585 and len(set(raw['g']))==4
        assert np.bincount(raw['Y'][:,0]+2*raw['Y'][:,1]).tolist()==[171,109,216,89]
        assert len(old['g'])==293 and len(set(old['g']))==2
    else:
        assert len(raw['g'])==2139 and len(set(raw['g']))==7
        assert len(old['g'])==895 and len(set(old['g']))==3
    show(raw,flag)
    if not flag:
        r = show(old,flag)
        assert r['supported']==1
        assert abs(r['brier']['C']-.15442294)<1e-8 and abs(r['brier']['G']-.15465259)<1e-8
    else:
        print('joint original pre 293 on two dates, score withheld')
    new = model.extract(after,'pre')[0]
    full,prev,changed = (keys(d,flag) for d in [raw,old,new])
    assert changed<=full and prev<=changed
    assert {k for k in changed if k[0]<3}=={k for k in prev if k[0]<3}
    print('added',len(changed-prev),'including 254a',sum('254a' in k[1] for k in changed-prev),
          'by group',*np.bincount(new['g'],minlength=7))
    if len(set(new['g']))>=3:
        show(new,flag)
    else:
        print('updated pre withheld',len(new['g']),len(set(new['g'])))


if __name__=='__main__':
    file,root = map(Path,sys.argv[1:])
    gate,joint = study(root/'score.py')
    before = gate.load(root)
    ref = joint.load(root)
    for name,row in ref.items():
        for k,v in row.items():
            assert np.array_equal(v,before[name][k],equal_nan=True)
    after = changed(root,before,gate.GROUPS)
    inspect(gate,False,before,after)
    inspect(joint,True,before,after)
    print('both original primary panels unchanged, earlier pre keys identical')
