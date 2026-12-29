"""Optional input check. Requires the pinned #4486 commit in local git."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import importlib.util
import subprocess
import tempfile
from cases import np, F, roster

HEAD = "a5fa937f91e3f0312f0fb2a1204912e218683ad4"
SOURCE = HEAD + ":experiments/depth-companion-hour/hour.py"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=Path(__file__).resolve().parents[2])


if __name__ == "__main__":
    assert git("rev-parse", SOURCE).strip() == b"41854ece6a5c54801352bfbd1aeaccd51bbc23aa"
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "hour.py"
        path.write_bytes(git("show", SOURCE))
        spec = importlib.util.spec_from_file_location("parent", path)
        parent = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(parent)
        assert parent.F is F
        for kind, curve in (("A", None), ("B", parent.curves())):
            for split in ("development", "test"):
                reference = parent.cases(F.FILES[split][0], curve)
                rebuilt = roster(split, kind)
                for (rec, day, y, c, e), x in zip(reference, rebuilt, strict=True):
                    assert rec == x.rec and day == x.day
                    np.testing.assert_array_equal(y, x.y)
                    np.testing.assert_array_equal(c, x.c)
                    np.testing.assert_array_equal(e, x.e)
                print(kind, split, len(rebuilt), "identical ordered recording, day, target, C and E values")
