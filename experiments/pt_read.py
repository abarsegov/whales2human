"""PT-01. Verify the existing May sheets and the STREAMINFO of each selected recording."""
from collections import Counter
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP
from hashlib import sha256
from math import isfinite
from pathlib import Path
import sys

import s04_biff
from s04_biff import read_first_sheet

ROOT = Path(s04_biff.__file__).resolve().parent
DISPUTED = {'sw140b_Coda_27', 'sw143a_Coda_8'}


@dataclass
class Stream:
    day: int
    index: int
    name: str
    panel: str
    frames: int
    points: list


def manifest(name, extension):
    result = {}
    for line in (ROOT/name).read_text(encoding='utf8').splitlines():
        if ' S04/' in line and line.endswith(extension):
            digest, path = line.split()
            result[Path(path).name] = digest
    return result


def frames(path, digest):
    data = path.read_bytes()
    assert sha256(data).hexdigest() == digest, path.name
    assert data[:4] == b'fLaC' and data[4] & 127 == 0 and int.from_bytes(data[5:8], 'big') == 34
    fmt = int.from_bytes(data[18:26], 'big')
    rate, channels, total = fmt >> 44, 1 + ((fmt >> 41) & 7), fmt & ((1 << 36)-1)
    assert rate == 60000 and channels == 1 and total > 0
    return total


def inventory(root, verbose=False):
    all_files = manifest('join-opening-match.sha256', '.xls')
    primary = manifest('inputs.sha256', '.xls')
    audio = manifest('may-audio.sha256', '.flac')
    assert (len(all_files), len(primary), len(audio)) == (30, 27, 27)
    assert primary.items() <= all_files.items()
    reason, result = Counter(), []
    invalid, duplicates, listed = 0, 0, 0
    for idx, (name, pin) in enumerate(sorted(all_files.items()), 1):
        path = root/name
        assert sha256(path.read_bytes()).hexdigest() == pin
        cells = read_first_sheet(path)
        n = max(i for i, j in cells)
        listed += n
        if name not in primary:
            reason['alternate'] += 1
            continue
        if any(cells.get((i, 1)) not in (0, 1) for i in range(1, n+1)):
            reason['no-binary-role'] += 1
            continue
        panel = 'disputed' if path.stem in DISPUTED else 'core'
        f = path.with_suffix('.flac')
        size = frames(f, audio[f.name])
        stamps, seen = [], set()
        broken = False
        for i in range(1, n+1):
            bit = int(cells[i, 1])
            marks = [Decimal(str(x)) for (r, col), x in sorted(cells.items()) if
                     i == r and col >= 4 and isinstance(x, (float, int)) and isfinite(x)]
            if (not marks or any(b <= a for a, b in zip(marks, marks[1:]))
                    or marks[0] < 0 or marks[-1]*60000 > size):
                broken = True
                break
            vector = tuple(int((v * 1000).to_integral_value(rounding=ROUND_HALF_UP)) for v in marks)
            if (bit, vector) in seen:
                duplicates += 1
                continue
            seen.add((bit, vector))
            stamps.extend((v, bit) for v in vector)
            if (idx, i+1) in {(7, 18), (11, 62)}:
                assert bit == 1 and len(vector) >= 3
                if verbose:
                    print('mapping', idx*10000+i+1, path.stem)
        if broken:
            invalid += 1
            continue
        reason[panel] += 1
        day = {'sw140a': 20, 'sw140b': 20, 'sw143a': 23}[path.stem.split('_')[0]]
        result.append(Stream(day, idx, path.stem, panel, size, sorted(stamps)))
        if verbose:
            print(idx, day, path.stem, panel, 'frames rows marks', size, len(seen), len(stamps))
    assert listed == 847 and len(result) + invalid == 19
    if verbose:
        print('sheets', dict(reason), 'invalid', invalid, 'duplicate rows', duplicates)
        for day in [20, 23]:
            rows = [s for s in result if s.day == day and s.panel == 'core']
            print('day, files, marks, focal', day, len(rows), sum(len(s.points) for s in rows),
                  sum(bit for s in rows for _, bit in s.points))
    return result


if __name__ == '__main__':
    inventory(Path(sys.argv[1]), True)
