"""Independent verifier of registered S81 summary gates; no data loading."""

ARMS = ("H", "D", "U", "B", "T")
MODES = ("K4", "V4")
BINARY = ("Match", "Swap", "Phase", "Back")
NONBINARY = ("Rank", "Reverse", "RPhase", "RBack", "Sharp", "Flat", "Burst", "Noise")
FICTITIOUS = ("Match", "Phase", "Back", "Flat", "Burst")
CASES = BINARY + NONBINARY


def check(totals, cross, actual):
    def calibration(mode):
        u = totals["U"][mode]
        return (cross["U"][mode]["calibration"] >= 20
                and u["Sharp"]["valid"] >= 20
                and u["Noise"]["available"] == 0
                and all(totals[arm][mode][case]["valid"] >= 20
                        and totals[arm][mode][case]["hit"] <= 1
                        for arm in ("B", "T") for case in BINARY))

    control = all(calibration(mode) for mode in MODES)

    def pass_order(arm):
        data = totals[arm]["V4"]
        return (cross[arm]["V4"]["order"] >= 20
                and all(data[case]["complete"] >= 20 and data[case]["ordered"] <= 1
                        for case in FICTITIOUS))

    def pass_direct(arm):
        return cross[arm]["V4"]["direct"] >= 20

    order_control = control and pass_order("U")
    direct_control = control and pass_direct("U")

    def arm_gates(arm):
        v = totals[arm]["V4"]
        c = cross[arm]["V4"]
        blind = control and c["joint"] >= 20 and all(v[case]["call"] <= 1 for case in NONBINARY)
        order = order_control and pass_order(arm)
        direct = direct_control and pass_direct(arm)
        both = order and direct and c["both"] >= 20 and cross["U"]["V4"]["both"] >= 20
        return blind, order, direct, both

    h = arm_gates("H")
    d = arm_gates("D")
    gates = dict(zip(("control", "orderControl", "directControl", "blind", "order", "direct", "both",
                      "blind_shared", "order_shared", "direct_shared", "both_shared"),
                     (control, order_control, direct_control, *h, *(x and y for x, y in zip(h, d)))))
    assert actual == gates, f"S81 gate mismatch: expected {gates!r}, received {actual!r}"
    return gates


if __name__ == "__main__":
    from copy import deepcopy

    totals = {a: {m: {c: dict(valid=24, hit=0, call=0, available=48, complete=24, ordered=0)
                       for c in CASES} for m in MODES} for a in ARMS}
    cross = {a: {m: dict(joint=20, calibration=20, order=20, direct=20, both=20)
                 for m in MODES} for a in ARMS}
    for m in MODES:
        totals["U"][m]["Noise"]["available"] = 0
    keys = ("control", "orderControl", "directControl", "blind", "order", "direct", "both",
            "blind_shared", "order_shared", "direct_shared", "both_shared")
    all_true = dict.fromkeys(keys, True)
    check(totals, cross, all_true)

    def trial(mutate, false_keys):
        t, c = deepcopy(totals), deepcopy(cross)
        mutate(t, c)
        expected = {k: k not in false_keys for k in keys}
        check(t, c, expected)
        try:
            check(t, c, all_true)
        except AssertionError:
            pass
        else:
            raise AssertionError("mismatched actual gates were accepted")

    trial(lambda t, c: c["U"]["K4"].update(calibration=19), set(keys))
    trial(lambda t, c: t["T"]["K4"]["Back"].update(valid=19), set(keys))
    trial(lambda t, c: t["B"]["V4"]["Swap"].update(hit=2), set(keys))
    trial(lambda t, c: t["U"]["K4"]["Sharp"].update(valid=19), set(keys))
    trial(lambda t, c: t["U"]["V4"]["Noise"].update(available=1), set(keys))
    trial(lambda t, c: t["H"]["V4"]["Rank"].update(call=2), {"blind", "blind_shared"})
    trial(lambda t, c: c["H"]["V4"].update(joint=19), {"blind", "blind_shared"})
    trial(lambda t, c: t["D"]["V4"]["Flat"].update(ordered=2), {"order_shared", "both_shared"})
    trial(lambda t, c: t["U"]["V4"]["Burst"].update(complete=19),
          {"orderControl", "order", "both", "order_shared", "both_shared"})
    trial(lambda t, c: c["U"]["V4"].update(direct=19),
          {"directControl", "direct", "both", "direct_shared", "both_shared"})
    trial(lambda t, c: c["U"]["V4"].update(both=19), {"both", "both_shared"})
    trial(lambda t, c: c["D"]["V4"].update(both=19), {"both_shared"})
    print("S81 synthetic gate checks passed")
