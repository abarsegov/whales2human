"""Verify raw membership, veto witnesses and retained outcome counts."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import headings as h
import independent
import sound_inputs as si
import sound_test as st
import mark_check


def run(path):
    mark_check.self_test()
    st.self_test()
    print("Synthetic matching tests passed. Both matchers share the checked XDR decoding.")
    rows = h.data()
    marks = si.events(path, rows)
    print("date class comparisons across_two_clocks_changed_sets changed_orientation guarded_outcomes mixed_orientation same_anchor_outcomes")
    checked = 0
    for group in h.DATES:
        nom, _, _, stable, _, _ = independent.audit(rows, group)
        for kind in ("RC", "BUZZ"):
            different = changed = 0
            selections = {1:set(), -1:set()}
            layers = {c: {} for c in si.CLOCKS}
            for key, a in nom.items():
                donor, focal, t = key
                directions = []
                cases = []
                for c in si.CLOCKS:
                    params = (a*100, t*100, group[-1]*100, marks[donor,kind,c], marks[focal,kind,c])
                    witness = mark_check.check(*params)
                    assert witness == st.match(*params)
                    checked += 1
                    now, before, veto = witness
                    directions.append(1 if now and not before else -1 if before and not now else 0)
                    cases.append(witness)
                    layers[c][key] = witness
                different += cases[0] != cases[1]
                changed += directions[0] != directions[1]
                if directions[0] == directions[1] != 0 and not any(v[2] for v in cases):
                    selections[directions[0]].add(key)
            rec, old = selections[1], selections[-1]
            for keys in (nom, stable):
                pos, neg, both = st.count(layers, keys)[-3:]
                assert (pos,neg,both) == (rec & keys.keys(),old & keys.keys(),(rec|old) & keys.keys())
            pos, neg = ({(b,t) for _,b,t in bucket} for bucket in (rec, old))
            shared = {(b,t) for _,b,t in (rec|old) & stable.keys()}
            print(group[0],kind,len(nom)*2,different,changed,len(pos|neg),len(pos&neg),len(shared))
    print("Exact matches on all event and potential duplicate sets:", checked)


if __name__ == "__main__":
    run(sys.argv[1])
