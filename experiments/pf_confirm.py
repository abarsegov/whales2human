"""Recover each selected triple by exact audio and check its assigned continuation status."""
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
import soundfile as sf


def check(tracks, audio, ends):
    d = np.load(ends)
    archive = np.load(tracks)
    checked = 0
    for date in sorted(set(d["ledger"][:,2])):
        stamp = date.replace("-","")
        name, = [f for f in archive.files if "."+stamp+"T" in f and f.endswith(".flac")]
        path = audio/name
        assert sha256(path.read_bytes()).hexdigest() == archive[name+"_meta"][1]
        x, hz = sf.read(path,dtype="float32",always_2d=True)
        assert hz == 16000 and x.shape[1] == 4
        table = archive[name]
        ids = np.flatnonzero(table[:,-1] >= 0)
        samples = np.rint(table[:,0]*hz).astype(int)
        lookup = {sha256(x[samples[i]-64:samples[i]+64].tobytes()).digest():i for i in ids}
        assert len(lookup) == len(ids)
        seen = set()
        for k in np.flatnonzero(d["ledger"][:,2] == date):
            labels, times, angles = [], [], []
            for tag in "ABC":
                key = str(k)+tag
                mi = [lookup[sha256(p.tobytes()).digest()] for p in d[key+"p"]]
                assert not seen.intersection(mi)
                seen.update(mi)
                assert np.array_equal(table[mi,1:4],d[key+"u"])
                label = table[mi[-1],-1]
                marks = np.flatnonzero(table[:,-1] == label).tolist()
                j = marks.index(mi[-1])
                assert mi == marks[j-2:j+1]
                t = samples[mi[-1]]
                assert t+2*hz <= len(x)
                assert np.array_equal(x[t-1600:t+1600], d[key+"w"][0])
                assert np.array_equal(x[t-3520:t-320], d[key+"w"][1])
                after = samples[marks[j+1:]]-t
                if tag == "B":
                    assert not np.any(after <= 2*hz)
                if tag == "C":
                    assert len(after) and hz//4 <= after[0] <= 2*hz
                times.append(t)
                labels.append(label)
                angles.append(table[mi[1],1:4])
            assert labels[0] != labels[1] == labels[2]
            assert abs(times[1]-times[2]) >= 8*hz
            assert min(abs(t-times[0]) for t in times[1:]) >= 12*hz
            assert angles[1]@angles[2] >= np.cos(np.deg2rad(8))
            assert max(angles[0]@u for u in angles[1:]) <= np.cos(np.deg2rad(20))
            checked += 1
        del x
    assert checked == len(d["ledger"]) == 97
    print("matches verified from exact audio", checked, "unique donor marks", checked*9)


if __name__ == "__main__":
    check(*map(Path,sys.argv[1:]))
