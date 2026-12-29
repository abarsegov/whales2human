"""All deadlines giving distinct latest donor history boundaries in [0,75 s]."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import model as m
import primary as p


def ages(tracks):
    # Validated complete 60 s lattices. The selection at a tie holds.
    phase = {}
    for _,a,b in m.directions():
        for track in (tracks[a],tracks[b]):
            assert np.all(np.diff(track.time)==m.MIN)
        phase[b] = int((tracks[b].time[0]-tracks[a].time[0])%m.MIN)
    return phase


def periods(phase):
    right = {g for a in phase.values() for g in (a,a+m.MIN) if g<75000}
    left = 0
    for j,g in enumerate(sorted(right | {75000})):
        yield left,g,("[" if not j else "(")+f"{left/1000:g},{g/1000:g}]"
        left = g


def just_b(data):
    return {row:(d,b,t,x[8:16],y) for row,(d,b,t,x,y) in data.items()}


def show(tracks,raw):
    phase = ages(tracks)
    # The complete histories of any one direction can change by 0, 1 or
    # 2 whole minutes. Build those three shifts once per direction. All
    # rows for a recipient B have the same phase and no second donor.
    variants = [raw]+[m.select(tracks,k*m.MIN)[0] for k in (1,2)]
    guards = {}
    rates = []
    print("deadline_s n recent adapted_mse recent_mse older_mse recent% older% win_base win_old rule")
    for start,end,label in periods(phase):
        choice = {b:max(0,(end-r+m.MIN-1)//m.MIN) for b,r in phase.items()}
        group = {i:q for k,source in enumerate(variants) for i,q in source.items() if choice[q[1]]==k}
        # Preserve parent row order across all fits.
        order = {b:j for j,b in enumerate(phase)}
        data = dict(sorted(group.items(),key=lambda kv:(order[kv[1][1]],kv[1][2])))
        assert all(end <= round(q[3][-1]*1000) < end+m.MIN for q in data.values())
        for g in (0,15000,75000):
            if (start<g<=end) or (g==0 and label.startswith("[")):
                ref = m.select(tracks,g)[0]
                assert list(data)==list(ref)
                for i in data:
                    assert data[i][:3]==ref[i][:3]
                    assert all(np.array_equal(x,y) for x,y in zip(data[i][3:],ref[i][3:]))
                guards[g] = data
        loss = p.evaluate(label,data)
        rates.append(p.savings(loss.mean(0)))
    a = np.array(rates)
    print("regimes",len(a),"min max savings % recent and older",
          *(f"{x:+.6f}" for col in a.T for x in (col.min(),col.max())))
    print("15/75 and B-only all on the same three-way intersection, refitting all stages")
    x,z,w = p.matched(guards[0],guards[15000],guards[75000])
    assert all(np.array_equal(x[i][3][8:16],w[i][3][8:16]) for i in x)
    print("mode n recent adapted_mse recent_mse older_mse recent% older% win_base win_old rule")
    for name,selected in (("pre0",x),("pre15",z),("pre75",w),("B_only",just_b(w))):
        p.evaluate(name,selected,True)


if __name__ == "__main__":
    show(*m.replay())
