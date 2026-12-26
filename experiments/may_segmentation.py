"""MS-01 to MS-03. Crosswalk of the example in #3111 to T-404 and S04."""
from hashlib import sha256
from pathlib import Path
from statistics import median
import sys

from s04_biff import read_first_sheet

HERE = Path(__file__).resolve().parent
NAME = 'sw140b_Coda_27'
TIMES = (123.070,124.927,127.926)


def checked(root, name, manifest):
    hashes = {n:h for h,n in (line.split() for line in (HERE/manifest).read_text().splitlines())}
    path = root/name
    assert sha256(path.read_bytes()).hexdigest() == hashes['S04/'+name]
    return path


def read(root):
    rows, ipis = [], []
    for num in (7,8,11,12,13,14,25,27,28,30,31,33,36,38):
        path = checked(root,f'sw140b_Coda_{num}.xls','inputs.sha256')
        cells = read_first_sheet(path)
        for i in range(1,1+max(r for r,c in cells)):
            t = [float(v) for (r,c),v in sorted(cells.items()) if r==i and c>=4 and v!='']
            if len(t)<2:
                continue
            role = cells.get((i,1))
            ipi = cells.get((i,3))
            if role == 1 and ipi is not None:
                ipis.append(ipi)
            if num == 27:
                rows.append((i+1,role,ipi,t))
    assert len(ipis)>=10
    sig = median(ipis)
    return rows,sig,checked(root,NAME+'.flac','may-audio.sha256')


def accepted(r,sig):
    return r[1]==1 and r[2] is not None and abs(r[2]-sig)<=.10


def labels(rows,sig):
    print('sw140b signature ms',round(sig,5),'file 27 rows',len(rows))
    print('time nearest signed-ms within-5ms Excel-row mark count role IPI-ms focal-pass')
    for t in TIMES:
        for what in ('start','mark'):
            dist,number,i,r = min((abs(v-t),r[0],i,r) for r in rows
                                  for i,v in enumerate(r[3]) if what=='mark' or i==0)
            print(t,what,f'{1000*(r[3][i]-t):+.3f}',dist<=.005,number,i+1,len(r[3]),
                  int(r[1]) if r[1] is not None else 'NA',r[2],accepted(r,sig))
    print('intersecting rows, start and end in seconds')
    for num,role,ipi,t in rows:
        if t[0] <= TIMES[-1] and t[-1] >= TIMES[0]:
            print(num,f'{t[0]:.4f}',f'{t[-1]:.4f}')


def signal(rows,sig,path):
    import numpy as np
    from scipy.signal import butter, sosfiltfilt
    import soundfile as sf
    x,rate = sf.read(path)
    assert rate==60000 and x.ndim==1
    sos = butter(4,[2000,24000],fs=rate,btype='bandpass',output='sos')
    env = np.abs(sosfiltfilt(sos,x).astype(np.float32))
    centers = [round(t*rate) for r in rows if accepted(r,sig) for t in r[3]]
    peaks = [env[i-120:i+121].max() for i in centers]
    cut = .5*np.percentile(peaks,10)
    print('rate marks threshold',rate,len(peaks),f'{cut:.6f}')
    assert len(peaks)==153 and f'{cut:.3f}'=='0.208'
    return env,rate,cut


def split(env,rate,cut,gap):
    import numpy as np
    from scipy.signal import find_peaks
    hits = find_peaks(env,height=cut,distance=round(.030*rate))[0]
    return np.split(hits,np.where(np.diff(hits)>round(rate*gap))[0]+1)


def examine(groups,rate,detail):
    anchors, kept = [], []
    for t in TIMES:
        err,g,i = min((abs(v/rate-t),g,i) for g,a in enumerate(groups)
                      for i,v in enumerate(a))
        group = groups[g]
        span = (group[-1]-group[0])/rate
        passes = 3<=len(group)<=15 and span<=3
        anchors.append(g if err<=.005 else None)
        kept.append(passes)
        if detail:
            print(t,f'{(group[i]/rate-t)*1000:+.3f}',err<=.005,
                  f'{group[0]/rate:.3f}',i+1,len(group),f'{span:.3f}',passes)
            if t == TIMES[0]:
                assert (f'{group[0]/rate:.3f}',len(group),f'{span:.3f}') == ('123.070',12,'3.109')
    labels = ['-' if a is None else str(anchors.index(a)+1) for a in anchors]
    separate = None not in anchors and len(set(anchors))==3
    return ''.join(labels),separate,separate and all(kept)


if __name__=='__main__':
    root,mode = sys.argv[1:]
    rows,sig,path = read(Path(root))
    if mode=='labels':
        labels(rows,sig)
    elif mode=='audio':
        env,rate,cut = signal(rows,sig,path)
        print('time delta-ms matched group-start index size span passes')
        print('pattern distinct all-pass',*examine(split(env,rate,cut,1),rate,True))
    elif mode=='grid':
        env,rate,cut = signal(rows,sig,path)
        print('relative-threshold gap-s grouping distinct all-pass')
        for factor in (.5,1,2):
            for gap in (.75,1,1.25):
                print(factor,gap,*examine(split(env,rate,factor*cut,gap),rate,False))
    else:
        raise ValueError(mode)
