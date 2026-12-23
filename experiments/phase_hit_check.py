"""Direct hit-window check for CM-03; python -IB phase_hit_check.py MAY_DATA."""
from hashlib import sha256
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from two_click_transfer import recordings, DATES, HZ, LIMIT, STEP

G = 608928

def main(root):
    phase = np.arange(STEP, dtype=np.int64)
    totals = {date: np.zeros((STEP, 2), dtype='<i4') for date in sorted(set(DATES.values()))}
    exposed = {date: 0 for date in totals}
    retained = 0
    for key, frames, rows in recordings(root):
        own = [r for r in rows if r.wearer]
        other = [r for r in rows if not r.wearer]
        pulses = np.sort(np.concatenate([r.marks for r in other])) if other else np.array([], dtype=np.int64)
        # For R, directly identify each opening and its immediately following pulse.
        pairs = []
        for i in range(len(pulses)-1):
            opening = i == 0 or (int(pulses[i])-int(pulses[i-1]))*1000000 >= G*HZ
            if opening and (int(pulses[i+1])-int(pulses[i]))*1000000 < G*HZ:
                pairs.append((int(pulses[i]), int(pulses[i+1])))
        date = DATES[key[:6]]
        for j, anchor in enumerate(own):
            nxt = own[j+1].start if j+1 < len(own) else frames
            e = anchor.end
            if nxt <= e or frames-e < LIMIT:
                continue
            retained += 1
            if j+1 == len(own):
                continue
            # Exactly one cutoff per phase can satisfy C < T <= C + STEP.
            base = e+STEP+phase
            c = base + ((nxt-1-base)//STEP)*STEP
            hit = (c >= e+STEP) & (c <= e+98*STEP) & (c < nxt) & (nxt <= c+STEP)
            q = np.zeros(STEP, dtype=bool)
            for row in other:
                if len(row.marks) >= 2:
                    q |= (row.start >= c-HZ) & (row.start < c) & (row.marks[1] < c)
            r = np.zeros(STEP, dtype=bool)
            for a, b in pairs:
                r |= (a >= c-HZ) & (a < c) & (b < c)
            disagreement = hit & (q != r)
            totals[date][:,0] += hit
            totals[date][:,1] += disagreement
            exposed[date] += int(disagreement.any())
    assert retained == 174
    totals['combined'] = sum(totals.values())
    exposed['combined'] = sum(exposed.values())
    for date, a in totals.items():
        print(date, 'exposed', exposed[date], 'hits min/max', int(a[:,0].min()), int(a[:,0].max()),
              'discordant min/max', int(a[:,1].min()), int(a[:,1].max()),
              'phase-zero', *map(int,a[0]), 'sha256', sha256(a.tobytes(order='C')).hexdigest())

if __name__ == '__main__':
    main(Path(sys.argv[1]))
