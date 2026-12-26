"""Did our hourly screens of recorders kept as WAV hear 45 seconds, or the 8 seconds that load(name, 45, size) of experiments/adeon/lander.py gives for a WAV file?

    python3 wav_screen.py experiments/adeon screen.json [screen.json ...]    # wav_screen.txt

The screens are ours, {name: [clicks, kHz]}, and too large to publish. Ten hours of each with 30 clicks or more, by lot, are read again from the archive."""
import io
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, sys.argv[1])
import lander
import soundfile as sf


def clicks(name, seconds):
    head = lander.fetch(name, 43)
    assert head[:4] == b"RIFF" and head[8:12] == b"WAVE", name
    size = int.from_bytes(head[22:24], "little") * int.from_bytes(head[34:36], "little") // 8      # bytes for each moment
    with sf.SoundFile(io.BytesIO(lander.fetch(name, int(seconds * lander.FS * size) + 4000))) as f:
        assert f.samplerate == lander.FS and f.channels == 4
        x = f.read(int(seconds * lander.FS), dtype="float32").T
    assert x.shape[1] == int(seconds * lander.FS), "short file"
    return 0 if lander.quiet(x, lander.SOS)[0] else len(lander.usable(lander.detect(x, sos=lander.SOS)[0]))


for path in sys.argv[2:]:
    d = json.loads(Path(path).read_text())
    hours = sorted(k for k, v in d.items() if k.endswith(".wav") and isinstance(v, list) and v[0] >= 30)
    if not hours:
        continue
    take = random.Random(4).sample(hours, min(10, len(hours)))
    full, short = [clicks(k, 45) for k in take], [clicks(k, 8.4) for k in take]
    ours = [d[k][0] for k in take]
    print(f"{Path(hours[0]).name[:16]}, {len(hours)} WAV hours with 30 clicks or more, {len(take)} read again: as in 45 s {sum(a == b for a, b in zip(ours, full))}, as in 8.4 s {sum(a == b for a, b in zip(ours, short))}")
    for k, a, b, c in zip(take, ours, full, short):
        print(f"  {Path(k).name} screen {a}, 45 s {b}, 8.4 s {c}")
