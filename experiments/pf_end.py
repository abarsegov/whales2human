"""Match last marks before a gap against earlier or later continuations on the same assigned track."""
from collections import Counter
from pathlib import Path
import hashlib
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from pf_select import candidates, select, apart, FS, LENGTH
from pf_locate import weight, mix, midpoint
from pf_score import template, PIN
import pf_scan


def match(pool, track):
    times = np.rint(track[:,0]*FS).astype(int)
    code = track[:,-1].astype(int)
    gaps = {}
    for j in sorted(set(code)-{-1}):
        t = times[code == j]
        for q, dt in zip(t, np.diff(t, append=t[-1]+10*FS)):
            gaps[q] = dt
    stops = [b for b in pool if gaps[b[1]] > 2*FS]
    continuing = [c for c in pool if FS//4 <= gaps[c[1]] <= 2*FS]
    used = []
    def free(r):
        return all(abs(v-r[1]) > 8*FS for v in used)
    rows = []
    for b in stops:
        if not free(b):
            continue
        controls = sorted((c for c in continuing if c[2] == b[2] and free(c)
                           and abs(c[1]-b[1]) >= 8*FS
                           and c[4][1] @ b[4][1] >= np.cos(np.deg2rad(8))),
                          key=lambda c:(c[1]>b[1],abs(c[1]-b[1]),c[0]))
        for c in controls:
            a = next((v for v in pool if free(v) and apart(v,b,12) and apart(v,c,12)), None)
            if a is not None:
                used.extend(v[1] for v in (a,b,c))
                rows.append((a,b,c))
                break
        if len(rows) >= 12:
            break
    return rows, len(stops), len(continuing)


def build(tracks, audio, out, source):
    sys.path.insert(0, str(source.resolve()))
    import adeon_listener as ad
    manifest = source/"adeon-listener.sha256"
    assert hashlib.sha256(manifest.read_bytes()).hexdigest() == "ee7f5215a1c6d12bce6483acbab574eadf6fc68cc41eba87db31443c4e02f3e5"
    assert hashlib.sha256((source/"adeon_listener.py").read_bytes()).hexdigest() == "e43937eb6a565e5d13cdb54829a8c938fecc6e3d6b7d77e04c67a82a4a18ab27"
    digests = ad.load_sha256_map(manifest)
    data = np.load(tracks)
    ledger, pack, total = [], {}, Counter()
    print("site dev date eligibleTriples beforeGap continuing matched")
    for sp in ad.HOLDOUT_MANIFEST:
        name = sp.filename
        assert str(data[name+"_meta"][1]) == digests[name]
        x = ad.load_flac_4ch(audio/name, digests[name])
        track = data[name]
        refs = select(candidates(name,track,x)[0])
        old = {v[1] for ab in refs for v in ab}
        records, counts = candidates(name, track, x, 3)
        total.update(counts)
        rows, ends, controls = match(records, track)
        print(sp.site, sp.amar, sp.date_utc, len(records), ends, controls, len(rows), flush=True)
        for rank, abc in enumerate(rows, 1):
            i = len(ledger)
            ledger.append((sp.site, sp.amar, sp.date_utc, rank, *[int(v[1] in old) for v in abc]))
            for tag, v in zip("ABC", abc):
                key = str(i)+tag
                _, t, _, stamps, u = v
                pack[key+"u"] = u
                pack[key+"p"] = np.stack([x[s-64:s+64] for s in stamps])
                pack[key+"s"] = np.array(LENGTH[sp.amar]/sp.c_mps)
                pack[key+"w"] = np.stack([x[s-1600:s+1600] for s in (t,t-1920)])
        del x
    print("candidate dispositions", sorted(total.items()))
    for site in ("BLE","SAV"):
        q = [v for v in ledger if v[0] == site]
        print(site, "dates devices pairs reusedABC", len({v[2] for v in q}),
              sorted({v[1] for v in q}), len(q), *[sum(v[i] for v in q) for i in (4,5,6)])
    with out.open("wb") as f:
        np.savez_compressed(f, ledger=np.array(ledger,dtype=str), **pack)

def endpoints(d, ix, rank, date):
    x,y,z = [weight(d,f"{ix}{tag}") for tag in "ABC"]
    a,b,c = [template(d,f"{ix}{tag}",cancel,True) for tag in "ABC"]
    scores = []
    for ms in range(4):
        for db in (-6,0,6):
            t = midpoint(date,rank,ms,db,0)
            result = []
            for stream,vector in ((y,b),(z,c)):
                together, alone = mix(x,stream,t,ms,db,rank)[:2]
                correct = pf_scan.target(pf_scan.scan(together,a,vector,False),t)[0]
                false = pf_scan.pick(pf_scan.scan(alone,a,vector,False))[1]
                mid = cancel.decide(cancel.spectra(together[t-64:t+64]),a,vector)
                result.extend((correct, mid>0, false))
            scores.append(result)
    return np.array(scores,dtype=int)


def summary(rows, name):
    for site in ("BLE","SAV"):
        group = [r for r in rows if r[0]==site]
        dates = sorted({r[1] for r in group})
        if not dates:
            print(name,site,"no matches")
            continue
        v = np.stack([np.mean([r[2] for r in group if r[1]==day],axis=0) for day in dates])
        mean = 100*v.mean(axis=0)
        delta = 100*(v[:,0]-v[:,3])
        print(name,site,len(dates),len(group),*(f"{x:.3f}" for x in mean),
              "paired_pp",f"{delta.mean():.3f}")
        if len(dates)>1:
            omit = (delta.sum()-delta)/(len(dates)-1)
            print(name,site,"omit delta min max",f"{min(omit):.3f}",f"{max(omit):.3f}")
        if name == "primary":
            for date, item in zip(dates, v):
                print(date,*(f"{x:.3f}" for x in 100*item))


def analyze(d,mode):
    print("subset site dates matches B_scan B_mid B_false C_scan C_mid C_false paired_pp")
    rows, exact, unused, energy = [],[],[],[]
    for i,(site,dev,date,rank,aold,bold,cold) in enumerate(d["ledger"]):
        v = endpoints(d,i,int(rank),date)
        rows.append((site,date,v.mean(axis=0)))
        if mode == "challenge":
            exact.append((site,date,v[:3].mean(axis=0)))
            if int(bold) == int(cold) == 0:
                unused.append(rows[-1])
            def level(tag):
                p = d[f"{i}{tag}p"].astype(float)
                return 20*np.log10(np.linalg.norm(p[2])/np.linalg.norm(p[1]))
            energy.append((site,date,level("B"),level("C")))
    if mode == "primary":
        summary(rows,mode)
    else:
        summary(exact,"0ms")
        summary(unused,"no_reused_targets")
        for site in ("BLE","SAV"):
            q = [r for r in energy if r[0]==site]
            dates = sorted({r[1] for r in q})
            levels = np.array([np.mean([r[2:] for r in q if r[1]==date],axis=0) for date in dates])
            if dates:
                diff = levels[:,0]-levels[:,1]
                print(site,"centre vs previous dB B C B-C, days B lower, all",
                      *(f"{x:.3f}" for x in (*levels.mean(axis=0),diff.mean())),
                      (diff<0).sum(), len(diff))

if __name__ == "__main__":
    if sys.argv[1] == "build":
        build(*map(Path,sys.argv[2:]))
    else:
        mode, file, folder = sys.argv[1:]
        assert mode in ("primary", "challenge")
        assert hashlib.sha256((Path(folder)/"cancel.py").read_bytes()).hexdigest() == PIN
        sys.path.insert(0, str(Path(folder).resolve()))
        import cancel
        pf_scan.cancel = cancel
        with np.load(file) as data:
            analyze(data, mode)
