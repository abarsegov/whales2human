"""Post hoc correspondence check only, after the three start times aligned."""
from pathlib import Path
import sys
import numpy as np
from scipy.signal import butter, sosfiltfilt, find_peaks
import soundfile as sf
from may_segmentation import read, accepted

rows,sig,path = read(Path(sys.argv[1]))
x,sr = sf.read(path)
assert sr==60000
signal = abs(sosfiltfilt(butter(4,[2000,24000],fs=sr,btype='bandpass',output='sos'),x))
indices = np.rint([t*sr for r in rows if accepted(r,sig) for t in r[3]]).astype(int)
level = np.quantile(signal[indices[:,None]+np.arange(-120,121)].max(axis=1),.10)/2
times = find_peaks(signal,height=level,distance=1800)[0]/sr
parts = []
for t in times:
    if not parts or t-parts[-1][-1]>1:
        parts.append([])
    parts[-1].append(t)
wanted = {r[0]:r[3] for r in rows if 21<=r[0]<=23}
print('float64 threshold',f'{level:.6f}')
print('worksheet rows | counts sheet audio | within 5 ms in order | max absolute delta ms')
for section in [(21,22),(23,)]:
    reference = [t for i in section for t in wanted[i]]
    hits = min(parts,key=lambda a:abs(a[0]-reference[0]))
    if len(reference)!=len(hits):
        print(section,len(reference),len(hits),'unmatched')
        continue
    delta = abs(np.asarray(reference)-hits)*1000
    print(section,len(reference),len(hits),sum(delta<=5),f'{max(delta):.4f}')
print('time between worksheet rows, ms',*(f'{(wanted[i+1][0]-wanted[i][-1])*1000:.3f}' for i in (21,22)))
