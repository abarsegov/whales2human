"""Test entire key sets (including every possible anchor), not just sizes."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import headings as h
import envelope
import independent

if __name__ == "__main__":
    independent._self_test()
    envelope.self_test()
    rows = h.data()
    for group in h.DATES:
        result, _ = envelope.panel(rows, group)
        check = independent.audit(rows, group)
        assert len(result) == len(check) == 6
        for field, x, y in zip(("nominal","possible","always","stable","B","both"), result, check):
            if x != y:
                raise AssertionError((group[0], field, len(x), len(y), len(set(x)^set(y))))
        print(group[0], "six exact matches", envelope.signature(check))
