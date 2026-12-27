"""CD241-03 | Aggregate note categories only."""
from itertools import product
from pathlib import Path
import re
import sys

import coda_assignment as assign
import coda_duplicates as cd


def nf(r):
    return bool(re.search(r"\bnf[ -]?codas?\b", r[3], flags=re.I))


def plain(r):
    return r[3].lower() in ("coda", "codas")


def main(path):
    data = cd.frame(path)
    cd.read_tags(data)
    a, b = assign.fields(data)
    for name, group in zip(("A", "B"), (a, b)):
        print(name, "n nf plain", len(group), sum(map(nf, group)), sum(map(plain, group)))
    choices = [[i for i, x in enumerate(a)
                if abs(x[1] - y[1]) <= 1.5 and abs(x[0] - (y[0] + 4230)) <= 1.5]
               for y in b]
    present = [j for j, q in enumerate(choices) if q]
    complete = [tuple(zip(p, present)) for p in product(*(choices[j] for j in present))
                if len(set(p)) == len(p)]
    cd.require(len(complete) == 1 and len(present) == 16, "full assignments")
    cd.require(complete == assign.assignments(choices), "matching comparison")
    print("complete assignments by independent enumeration", len(complete))
    full = complete[0]
    strict = [(i, j) for i, j in full if len(choices[j]) == 1
              and sum(i in q for q in choices) == 1]
    cd.require(len(strict) == 14, "local pairing")
    for key, links in (("mutual", strict), ("maximum", full)):
        print(key, "pairs nf_A nf_B nf_either plain_both", len(links),
              sum(nf(a[i]) for i, j in links), sum(nf(b[j]) for i, j in links),
              sum(nf(a[i]) or nf(b[j]) for i, j in links),
              sum(plain(a[i]) and plain(b[j]) for i, j in links))
    filtered = [(a[i][2], b[j][2]) for i, j in full if plain(a[i]) and plain(b[j])]
    if len(filtered) >= 2:
        cd.require(all(min(x) > 0 for x in filtered), "positive durations")
        scores = cd.duration_ranks(filtered)
        print("plain median seconds then shifts", *(f"{x:.5f}" for x in scores))
        print("plain rank including ties", sum(x <= scores[0] for x in scores), "of", len(scores))
    else:
        print("Not enough pairs for the note exclusion check")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
