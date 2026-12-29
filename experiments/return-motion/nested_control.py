"""Synthetic control for the nested choice on the 245-row design."""
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nested import challenge, read_inputs, arrays, cases_at, rows


if __name__ == "__main__":
    db = read_inputs.read(*sys.argv[1:])
    data, _ = arrays(db, cases_at(db)[0])
    design = rows(data, data[3] != "244")
    assert len(design[1]) == 245
    noise = np.random.default_rng(4619).standard_normal((20, 245, 4))
    for strength in (0, 2):
        results = []
        for z in noise:
            generated = z + strength*(design[2][:, None]-.5)
            mock = (design[0], generated, *design[2:])
            results.append(challenge(mock))
        print("contrast", strength, "draws", len(results), "five successes",
              sum(v[0] for v in results), "abstaining runs", sum(v[1] for v in results))
