"""Direct check of original-gain, first-channel visibility. Same arguments as sw061b_visibility.py."""
import runpy
import sys
from pathlib import Path
from statistics import mean

import numpy as np


def detected(raw):
    slopes = np.abs(np.diff(raw))
    threshold = 12*max(1,np.median(slopes[:6000]))
    band = slopes[6000:]
    peak = int(band.argmax())
    return peak if abs(peak-3000)<=600 and band[peak]>=threshold else None


def trial(raw,pulse):
    mixed = raw.copy()
    mixed[8401:9602] += pulse
    np.clip(mixed,-32768,32767,out=mixed)
    peak = detected(mixed)
    expected = int(np.abs(np.diff(pulse)).argmax())+2401
    return peak is not None and abs(peak-expected)<=120


def run(lead,code,s19,s01,directory):
    # Share input verification and event eligibility. No #908 functions used.
    original = runpy.run_path(str(Path(__file__).with_name("sw061b_visibility.py")))
    rows,targets,unit = original["events"](lead,s19,s01)
    clips,rec = original["load_audio"](s19,directory)
    audio = {i:x[:,0].astype(np.int32) for i,x in clips.items()}
    clicks = [(t,w.line) for w in rows for t in w.clicks]
    taper = np.ones(1201)
    fade = (1-np.cos(np.linspace(0,np.pi,121)))/2
    taper[:121],taper[-121:] = fade,fade[::-1]
    bank = {}
    for w in rows:
        if w.focal!=0 or w.flag or w.line not in clips:
            continue
        if any(abs(t-w.start)<=unit//40 and (n!=w.line or t!=w.start) for t,n in clicks):
            continue
        bank[w] = np.rint(audio[w.line][59400:60601]*taper).astype(np.int32)
    results = []
    for w in targets:
        x = audio[w.line]
        choices = [p for donor,p in bank.items() if rec[donor.line]!=rec[w.line]
                   and abs(donor.start-w.start)>11*unit//10]
        if not choices:
            continue
        hits = []
        for side in (-1,1):
            count = 0
            for ms in (225,275,325,375):
                t = 60000+side*ms*120
                raw = x[t-9001:t+3001]
                if detected(raw) is None:
                    count += sum(trial(raw,p) for p in choices)
            hits.append(count)
        results.append((4*len(choices),*hits))
    total = tuple(map(sum,zip(*results)))
    avg = [mean(r[k]/r[0] for r in results) for k in (1,2)]
    print("events",len(results),"trials before after",total,"mean rates",avg)
    assert len(results)==100 and total==(32524,29829,16131)
    assert np.allclose(avg,[.9162127123,.5039858602],rtol=0,atol=1e-9)


if __name__ == "__main__":
    run(*map(Path,sys.argv[1:]))
