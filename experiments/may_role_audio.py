"""MR-03. python -IB may_role_audio.py CU_INPUTS MAY_INPUTS"""
from hashlib import file_digest
from pathlib import Path
from statistics import median
from math import log10
import csv
import sys
import numpy as np
import soundfile as sf

here = Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from may_role import ct,fits,original,V,H
from may_role_stress import candidates,cases,judge

TABLE = '395c0561d640fa6c7a325393b6692a56a78f8649e4f06e693c776e6e085b15fa'
DATES = sorted(set(ct.DATES.values()))


def date(key):
    return ct.DATES[key[:6]]


def load_m2(truth):
    tsv = here/'wearer-physics-rows.tsv'
    with tsv.open('rb') as f:
        assert file_digest(f,'sha256').hexdigest()==TABLE
    m2,seen = {},set()
    with tsv.open(encoding='utf8',newline='') as f:
        for r in csv.DictReader(f,delimiter='\t'):
            if r['source_id']!='S04' or r['panel']!='tag_primary':
                continue
            key = r['file_stem']
            assert r['view_id'].startswith(key+':r')
            u = key,int(r['view_id'].split(':r')[1])
            if u not in truth:
                continue
            assert u not in seen and r['tag']==key[:6] and r['date']==date(key)
            assert int(r['is_wearer'])==int(truth[u])
            seen.add(u)
            if int(r['eligible']) and r['m2_oof_p'] not in ('','NA','nan'):
                value = float(r['m2_oof_p'])
                assert 0<=value<=1
                m2[u] = value
    print('check M2 joined scored',len(seen),len(m2))
    assert len(seen)==len(truth)==399
    return m2


def levels(files,may):
    ans = {}
    pins = ct.pins('may-audio.sha256')
    for k,(frames,rows) in files.items():
        path = ct.checked(may,'S04/'+k+'.flac',pins)
        audio,fs = sf.read(str(path),dtype='float64')
        assert fs==60000 and audio.shape==(frames,)
        marks = np.sort(np.concatenate([r.marks for r in rows]))
        for r in rows:
            peaks = []
            for t in r.marks:
                if t<120 or t+120>=frames or (np.abs(marks-t)<=900).sum()!=1:
                    continue
                peaks.append(np.max(np.abs(audio[t-120:t+121])))
            ans[k,r.line] = np.array(peaks)
    return ans


def classify(raw,truth,unclipped):
    db,pred = {},{}
    for u,v in raw.items():
        if unclipped:
            v = v[v<.999]
        if len(v)>=3:
            db[u] = 20*log10(max(1e-9,median(v)))
    for d in DATES:
        samples = [[x for u,x in db.items() if truth[u]==b and date(u[0])!=d]
                   for b in (0,1)]
        if not all(samples):
            print('levels unavailable',d,unclipped)
            continue
        cut = sum(map(median,samples))/2
        print('levels',d,'unclipped',unclipped,'cut dBFS',round(cut,5))
        pred.update({u:x>=cut for u,x in db.items() if date(u[0])==d})
    return db,pred


def audit(name,pred,truth):
    ok = True
    for d in DATES:
        stats = []
        for b in (0,1):
            ids = [u for u,y in truth.items() if y==b and date(u[0])==d]
            n = sum(u in pred for u in ids)
            good = sum(u in pred and pred[u]==b for u in ids)
            stats.append((len(ids),n,good))
            ok &= n*2>=len(ids)
        ba = sum(c/b if b else 0 for a,b,c in stats)/2
        ok &= ba>=.70
        print('proxy',name,d,'total covered agree by class 0 1',stats,'BA',round(ba,6))
    return ok


def main(train,may):
    files = {key:(frames,rows) for key,frames,rows in ct.recordings(may)}
    truth = {(k,r.line):r.wearer for k,(_,rows) in files.items() for r in rows}
    m2 = load_m2(truth)
    phys = {u:v>=.5 for u,v in m2.items()}
    raw = levels(files,may)
    db,loud = classify(raw,truth,False)
    clean,quiet = classify(raw,truth,True)
    support = audit('M2',phys,truth) & audit('level',loud,truth)
    clean_ok = audit('unclipped',quiet,truth)
    def agrees(pred):
        return {u for u in pred if truth[u]==pred[u]}
    keep = {'both':agrees(loud)&agrees(phys),
            'M2':agrees(phys),'level':agrees(loud),
            'unclipped-both':agrees(quiet)&agrees(phys)}
    coef = fits(train)
    plain = original(files,coef)
    check = judge(files,coef)
    singles,pairs = candidates(files,plain,coef)
    failed,watched = {},set()
    for d in DATES:
        keys = [k for k in files if date(k)==d]
        changes,delta,ok,_,_ = cases(keys,singles,pairs)
        total = sum(plain[k] for k in keys)+delta
        assert (total[:,H]>0).all()
        score = total[:,V]/total[:,H]
        lose = (score<=0)&ok
        assert lose.sum()==(1 if d==DATES[0] else 2)
        for i in np.flatnonzero(lose):
            check(changes[i],total[i],keys)
            watched.update(changes[i])
            print('reversal',d,changes[i],f'{score[i]:+.9f}',
                  'both agree',tuple(u in keep['both'] for u in changes[i]))
        for name,protected in keep.items():
            valid = ok & np.array([not any(u in protected for u in v) for v in changes])
            idx = np.flatnonzero(valid)
            i = idx[np.argmin(score[idx])]
            check(changes[i],total[i],keys)
            failed[d,name] = int((lose&valid).sum())
            print('filter',d,name,'assignments incl baseline',len(idx),'still reversed',
                  failed[d,name],'min Q-D',f'{score[i]:+.9f}')
    for u in sorted(watched):
        print('case',u,'label',int(truth[u]),'isolated clipped',len(raw[u]),
              int(np.sum(raw[u]>=.999)),'level dBFS M2 unclipped dBFS',
              *(round(c.get(u,float('nan')),5) for c in [db,m2,clean]),
              'votes',*(str(c.get(u,'NA')) for c in [loud,phys,quiet]))
    print('decision support',bool(support),'all reversals require agreement',
          all(not failed[d,'both'] for d in DATES),'unclipped support',bool(clean_ok))


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
