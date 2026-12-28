"""SXR-04/05. Same date weighting and resampling as SXP, plus the frozen geometry screen."""
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from sxp_score import groups, primary, challenge, table
from sxr_geometry import inspect
from sxr_forecast import read_audit
from sxr_input import date
from sxr_audio import schedule

RESULT = "6bd16d06cfaf1add9bb0ba24a9f0370836dc44d10f8d751b16e14314d1ea1db8"


def main(mode, cal, audit, labels):
    raw = labels.read_bytes()
    assert sha256(raw).hexdigest() == RESULT
    sample = json.loads(raw)
    rec, frames = read_audit(cal, audit)
    days = {date(f) for f, n in frames.items() if schedule(n)}
    blocks = groups(days)
    assert len(sample) == len({tuple(row["key"]) for row in sample})
    assert all(r["key"][2] in schedule(frames[r["key"][0]]) for r in sample)
    print("Scored SHA256", RESULT)
    print("Scheduled dates and blocks", len(days), len(set(blocks.values())))
    print("Group cases files dates blocks S M S-M percent H-M P-F")
    if mode == "primary":
        primary(sample, blocks)
    elif mode == "challenge":
        challenge(sample, blocks, rec)
        keep = inspect(cal)
        def qualified(f):
            return rec[f][0]+f[4:7] in keep
        table("geometry", [r for r in sample if qualified(r["key"][0])], blocks)
    else:
        raise ValueError(mode)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    main(sys.argv[1], *(Path(p) for p in sys.argv[2:]))
