"""Replay the aggregate measurements from the pinned ADEON audio and local track file."""
import contextlib
import io
from pathlib import Path
import runpy
import sys
import tempfile


def replay(tracks, audio, cancel_source, work):
    here = Path(__file__).resolve().parent
    tiny, wide = work/"donors.npz", work/"wide.npz"
    steps = [
        ("pf01", "pf_select", tracks, audio, tiny, here),
        ("pf02", "pf_score", "main", tiny, cancel_source),
        ("pf02v", "pf_score", "main", tiny, cancel_source, "--verify"),
        ("pf03", "pf_score", "split", tiny, cancel_source),
        ("pf04", "pf_score", "shift", tiny, cancel_source),
        ("pf05", "pf_score", "decoy", tiny, cancel_source),
        ("pfwide", "pf_select", tracks, audio, wide, here, tiny),
        ("pf06", "pf_locate", "nominal", wide, cancel_source),
        ("pf06v", "pf_locate", "nominal", wide, cancel_source, "--verify"),
        ("pf07", "pf_locate", "stress", wide, cancel_source),
        ("pf08", "pf_locate", "third", wide, cancel_source),
        ("pf09", "pf_scan", "scan", wide, cancel_source),
        ("pf10", "pf_scan", "third", wide, cancel_source),
    ]
    expected = (here/"past-flanks-output.txt").read_text(encoding="utf8")
    lines = []
    results = {}
    for tag, file, *args in steps:
        cmd = str(here/(file+".py"))
        sys.argv = [cmd, *map(str, args)]
        stream = io.StringIO()
        with contextlib.redirect_stdout(stream):
            runpy.run_path(cmd, run_name="__main__")
        text = stream.getvalue().rstrip()
        if tag in {"pf02v", "pf06v"}:
            if text != results[tag[:-1]]:
                raise RuntimeError(tag+" disagrees with independent numerical calculation")
        else:
            results[tag] = text
            section = "=== "+tag+" ===\n"+text+"\n"
            if section not in expected:
                raise RuntimeError(tag+" differs from saved outputs")
            lines.append(section)
        print("verified", tag, flush=True)
    if "".join(lines) != expected:
        raise RuntimeError("combined report differs")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="past-flanks-") as temp:
        replay(*map(Path, sys.argv[1:]), Path(temp))
