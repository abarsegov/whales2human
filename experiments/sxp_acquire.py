"""Optional downloader for SXP. Retain original filenames, verify every object."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import sys
import time
from urllib.request import Request, urlopen

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sxp_input import BASE, length, roster


def one(root, item):
    rel, size, pin = item
    path = root/Path(rel).name
    if path.exists():
        assert path.stat().st_size == size and sha256(path.read_bytes()).hexdigest() == pin, path.name
        return path
    for i in range(3):
        try:
            with urlopen(Request(BASE+rel, headers={"Accept-Encoding": "identity"}), timeout=100) as response:
                raw = response.read(size+1)
            assert len(raw) == size and sha256(raw).hexdigest() == pin, path.name
            break
        except OSError as exc:
            if i == 2 or getattr(exc, "code", None) in (401, 403, 404):
                raise
            time.sleep(2**i)
    with path.open("xb") as fp:
        fp.write(raw)
    return path


def fetch(mode, cal, dest):
    if mode not in ("first", "rest"):
        raise ValueError(mode)
    _, files = roster(cal)
    root = Path(dest)
    root.mkdir(exist_ok=True, parents=True)
    selection = sorted(files)[:1] if mode == "first" else sorted(files)[1:]
    if mode == "rest":
        assert all((root/Path(a).name).is_file() for a, _, _ in files[min(files)][2])
    with ThreadPoolExecutor(4) as pool:
        for f in selection:
            paths = list(pool.map(lambda item: one(root, item), files[f][2]))
            print(f, length(paths), sum(p.stat().st_size for p in paths), flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    fetch(*sys.argv[1:])
