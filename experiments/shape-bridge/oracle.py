"""Independent bridge-opportunity verifier for one ordered wearer group."""


def enumerate_links(wearer, others, edges):
    """Return eligible edge IDs reached by each call kind."""
    result = {kind: set() for kind in ("5R1", "five", "loose")}
    ordered = sorted(wearer, key=lambda row: row[1])
    for other_id, onset, end, kind in others:
        if kind not in result:
            continue
        if any(row[1] == onset for row in ordered):
            continue
        lower = [row for row in ordered if row[1] < onset]
        upper = [row for row in ordered if row[1] > onset]
        if not lower or not upper:
            continue
        left_onset = lower[-1][1]
        right_onset = upper[0][1]
        left = [row for row in lower if row[1] == left_onset]
        right = [row for row in upper if row[1] == right_onset]
        for p_id, p_onset, p_end in left:
            for t_id, t_onset, _ in right:
                edge = (p_id, t_id)
                if edge not in edges:
                    continue
                if p_end is None or not p_end < t_onset:
                    continue
                if kind != "loose" and not (p_end < onset and end is not None and end < t_onset):
                    continue
                if kind == "loose" or (p_end < onset and end < t_onset):
                    result[kind].add(edge)
    return result


if __name__ == "__main__":
    wearer = [(1, 0.0, 0.5), (2, 1.0, None), (3, 2.0, 2.5),
              (4, 3.0, 3.5), (5, 3.0, 3.6), (6, 4.0, 4.5)]
    edges = {(1, 3), (3, 4), (3, 6), (4, 6), (5, 6)}
    others = [(10, 2.7, 2.8, "5R1"), (11, 2.7, 2.8, "five"),
              (12, 2.7, 2.8, "loose"), (13, 2.7, 2.8, "loose"),
              (14, 1.0, 1.2, "loose")]
    got = enumerate_links(wearer, others, edges)
    assert got["5R1"] == {(3, 4)}
    assert got["five"] == {(3, 4)}
    assert got["loose"] == {(3, 4)}
    assert enumerate_links([], [], set()) == {"5R1": set(), "five": set(), "loose": set()}
    print("fl238_oracle: boundary, barrier, tie, and dedup tests passed")
