"""CT-01 · python -IB two_click_transfer.py CU_DATA MAY_DATA."""
from hashlib import file_digest
from pathlib import Path
from math import log, log1p
import sys
import numpy as np
import xlrd
import soundfile as sf

sys.path.insert(0,str(Path(__file__).resolve().parent))
import common_grid as cu
from retained_pauses import HZ, LIMIT, pins, Row

STEP = 3*HZ//10
DATES = {'sw140a':'2018-05-20','sw140b':'2018-05-20','sw143a':'2018-05-23'}
ARMS = {'base':[], 'Q':[10], 'D':[11], 'P':[12]}


def checked(root, name, hashes):
    path = root/name
    with path.open('rb') as f:
        if file_digest(f,'sha256').hexdigest()!=hashes[name]:
            raise ValueError(name)
    return path


def recordings(root):
    # #933 screen. Check every book first, require audio only for retained books.
    books, audio = pins('inputs.sha256'), pins('may-audio.sha256')
    assert len(books)==len(audio)==27
    for name in sorted(books):
        sheet = xlrd.open_workbook(str(checked(root,name,books))).sheet_by_index(0)
        key = Path(name).stem
        if set(sheet.col_values(1)[1:]) - {0,1} or key in ('sw140b_Coda_27','sw143a_Coda_8'):
            continue
        info = sf.info(str(checked(root,name.replace('.xls','.flac'),audio)))
        assert info.samplerate==HZ==60000 and info.format=='FLAC'
        rows = []
        for i in range(1,sheet.nrows):
            samples = np.array([round(x*HZ) for x in sheet.row_values(i)[4:] if x!=''],int)
            assert 0<=samples[0]<=samples[-1]<info.frames and (np.diff(samples)>0).all()
            rows.append(Row(i+1,sheet.cell_value(i,1)==1,samples))
        yield key,info.frames,sorted(rows,key=lambda r:(r.start,r.line))


def annotation_features(c, anchor, previous, own, other):
    interval = anchor.start-previous.start if previous is not None else -1
    valid = 3*HZ<=2*interval<=16*HZ
    err = abs((c-anchor.start)+9*HZ//20-interval)/HZ if valid else 4
    def count(stream, lo, hi=0):
        return log1p(sum(c-lo*HZ<=r.start<c-hi*HZ for r in stream))
    def flags(bound):
        started = [r for r in other if bound-HZ<=r.start<bound]
        return log(2)*any(len(r.marks)>1 and r.marks[1]<bound for r in started),log(2)*bool(started)
    q,p = flags(c)
    d,_ = flags(c-HZ)
    elapsed = log1p((c-anchor.end)/HZ)
    return [1.,elapsed,elapsed**2,err<=.5,not valid,count(own,60),count(other,60,2),
            count(own,12),(anchor.end-anchor.start)/HZ,min(4,err),q,d,p]


def transfer(root):
    X, Y, files, origins, missing = [],[],[],[],[]
    clips = rows_n = anchors = overlap = short = retained = returns = 0
    for key,frames,rows in recordings(root):
        clips += 1
        rows_n += len(rows)
        own = [r for r in rows if r.wearer]
        other = [r for r in rows if not r.wearer]
        for j,p in enumerate(own):
            anchors += 1
            nxt = own[j+1].start if j+1<len(own) else frames
            e = p.end
            if nxt<=e:
                overlap += 1
                continue
            if frames-e<LIMIT:
                short += 1
                continue
            retained += 1
            returns += int(nxt<e+LIMIT)
            event = nxt if j+1<len(own) else frames+1
            for k in range(1,99):
                c = e+k*STEP
                if event<=c:
                    break
                assert e<c and c+2*STEP<=e+LIMIT<=frames
                X.append(annotation_features(c,p,own[j-1] if j else None,own,other))
                Y.append((event<=c+STEP, c+STEP<event<=c+2*STEP))
                files.append(key)
                origins.append((key,p.line))
                missing.append(nxt>=e+LIMIT)
    totals = (clips,rows_n,anchors,overlap,short,retained,returns)
    print('screen clips rows anchors overlap short retained returns',*totals)
    assert totals==(17,399,228,1,53,174,166)
    x,y = np.array(X,float),np.array(Y,float)
    for column in y.T:
        assert len(set(a for a,b in zip(origins,column) if b))==column.sum()
    assert (y.sum(1)<=1).all() and (x[:,10]<=x[:,12]).all()
    return x,y,np.array(files),np.array(missing)


def training(root):
    detail = []
    x,later,days,full = cu.grid(root,detail)
    early = np.array(detail,dtype=int)[:,1]
    assert (full.sum(),early[full].sum(),later[full].sum())==(17059,857,867)
    ticks = np.rint(np.expm1(x[:,14])/.3).astype(int)
    np.testing.assert_allclose(.3*ticks,np.expm1(x[:,14]),atol=1e-10,rtol=0)
    keep = full & (ticks<=98)
    cols = [13,14,15,0,1,2,3,5,6,7,10,11,12]
    return x[keep][:,cols],np.column_stack([early,later])[keep],days[keep]


def scores(train,y,test,z):
    ll, coefficients = {},{}
    for name,extra in ARMS.items():
        cols = list(range(10))+extra
        b = cu.fit(train[:,cols],y)
        logit = test[:,cols]@b
        ll[name] = -np.logaddexp(0, (1-2*z)*logit)
        if extra:
            coefficients[name] = b[-1]*log(2)
    return {a:ll[a]-ll['base'] for a in coefficients},coefficients


def main(cu_root,may_root):
    test,z,files,missing = transfer(may_root)
    dates = np.array([DATES[s[:6]] for s in files])
    groups = {'pooled':np.ones(len(files),bool)}
    groups.update({d:dates==d for d in sorted(set(dates))})
    support = True
    for key,m in groups.items():
        flags = (test[m,10:]>0).astype(int)
        hits = z[m].astype(int)
        print('support',key,'bins',sum(m),'no-return bins',sum(m&missing),
              'early late',*hits.sum(0),'Q D P',*flags.sum(0),
              'early Q D P',*(hits[:,0]@flags),'late Q D P',*(hits[:,1]@flags),flush=True)
        support &= hits[:,0]@flags[:,0]>=(20 if key=='pooled' else 5)
    train,y,days = training(cu_root)
    passed = bool(support)
    for omit in (None,cu.BIG):
        keep = days!=omit
        print('training omit',omit,'bins',keep.sum(),'hits',*y[keep].sum(0))
        for k,h in enumerate(['early','late']):
            g,coefs = scores(train[keep],y[keep,k],test,z[:,k])
            print('coef',h,'Q D P',*(f'{v:.8f}' for v in coefs.values()))
            for name,m in groups.items():
                count = int(z[m,k].sum())
                vals = [a[m].sum()/count for a in g.values()]
                hit = m & (z[:,k]>0)
                q = g['Q']
                print('gain',omit,h,name,'Q D P',*(f'{v:.8f}' for v in vals),
                      'Q nats hits misses no-return',
                      *(f'{q[ix].sum():.8f}' for ix in (hit,m&~hit,m&missing)))
                if k==0 and omit is None:
                    passed &= vals[0]>vals[1] and vals[0]>0 and (name!='pooled' or vals[0]>=.01)
                if k==0 and omit and name=='pooled':
                    passed &= vals[0]>0
            loo = []
            for file in sorted(set(files)):
                m = files!=file
                loo.append((g['Q'][m].sum()/z[m,k].sum(),file))
                print('delete',omit,h,file,'n',sum(~m),'targets',int(z[~m,k].sum()),
                      'gain',f'{loo[-1][0]:.9f}')
            print('range',omit,h,*min(loo),*max(loo))
            if not k and omit is None:
                passed &= min(loo)[0]>0
    print('decision support',bool(support),'pass',bool(passed))


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
