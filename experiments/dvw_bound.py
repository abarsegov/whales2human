"""DVW-03. Oracle test flips with fixed DPL fits, then a different paired refit."""
import itertools
import sys

import dvw_compare
import numpy as np


def alternate(rows, original, result, score):
    days, groups, losses, coef = result
    raw = np.array([r.features for r in rows])
    target = np.array([r.targets[0] for r in rows])
    design = np.column_stack([raw, original])
    other_loss = np.full(len(rows), np.nan)
    for date, beta in coef.items():
        held = days == date
        train = (days < date) & (groups != groups[held][0])
        weight = score.weights(days[train], groups[train])
        flipped = design[held].copy()
        flipped[:, -1] = 1-original[held]
        test = np.vstack((design[held], flipped))
        # Unclipped predictions for a direct check of the change per flipped bit.
        unc = score.dpl_check.forecast(design[train], target[train], weight, test)
        one, two = np.split(unc, 2)
        assert np.max(np.abs(two-one-beta*(1-2*original[held]))) < 1e-8
        refit, _ = score.predict(design[train], target[train], weight, test)
        assert np.max(abs(refit-np.maximum(0, unc))) < 1e-8
        pred, flip = np.split(refit, 2)
        assert np.max(abs((pred-target[held])**2-losses[held, 2])) < 1e-8
        other_loss[held] = (flip-target[held])**2
    return other_loss


def enumerate_check(before, after, allow):
    idx = np.flatnonzero(allow)[:12]
    best = min(sum(after[i] if change else before[i] for i, change in zip(idx, mask))
               for mask in itertools.product((False, True), repeat=len(idx)))
    assert abs(best-np.minimum(before[idx], after[idx]).sum()) < 1e-10
    return 2**len(idx)


def report(base, folder):
    rows, held, bits, _, maps = dvw_compare.inputs(base, folder)
    import dpl_forecast as score
    bit = np.array([r.bit for r in rows])
    original = score.score(rows, bit)
    days, groups, losses, _ = original
    use = np.isfinite(losses).all(axis=1)
    assert held == {r.line for r, yes in zip(rows, use) if yes}
    main = score.average(original)
    assert max(abs(main-[.949449471, .619530223, .633325923])) < 1e-7
    score.line("repeat_history_plus_saving_pct", main)
    weight = score.weights(days[use], groups[use])
    before = weight*losses[use, 2]
    after = weight*alternate(rows, bit, original, score)[use]
    assert np.isfinite(after).all() and abs(before.sum()-main[2]) < 1e-10
    delta = np.maximum(0, before-after)
    deficit = main[2]-main[1]
    top = np.r_[0., np.cumsum(np.sort(delta)[::-1])]
    need = int(np.searchsorted(top, deficit))
    if need < len(top):
        assert top[need-1] < deficit <= top[need]
        print("fewest_anywhere", need, "max_savings_before_at_and_required",
              *(f"{a:.10f}" for a in (top[need-1], top[need], deficit)))
    else:
        print("cannot break even even with all bits")
    for key in ("main", "thin", "wide", "listed"):
        m = maps[key]
        available = np.array([m.get(r.line) in bits for r in rows])
        substituted = np.array([bits.get(m.get(r.line), r.bit) for r in rows])
        flip = bit != substituted
        assert not np.any(flip & ~available)
        observed = flip[use]
        print(key, "available_test train_only changes_test train_only", available[use].sum(),
              available[~use].sum(), observed.sum(), flip[~use].sum())
        print("allowed count beneficial max_mse_reduction best_mse saving_pct")
        masks = [("observed", observed), ("matched", available[use])]
        if key == "main":
            masks.append(("anywhere", np.ones(len(before), dtype=bool)))
        for label, allow in masks:
            gain = delta[allow].sum()
            best = before.sum()-gain
            check = np.where(allow, np.minimum(before, after), before).sum()
            assert abs(best-check) < 1e-10
            print(label, allow.sum(), (delta[allow] > 0).sum(), f"{gain:.10f}",
                  f"{best:.10f}", f"{100*(1-best/main[1]):+.7f}")
        if key == "main":
            print("enumerated_subsets", enumerate_check(before, after, observed))
            print("group disagreements contribution_to_loss max_mse_reduction")
            for g in np.unique(groups[use]):
                a = groups[use] == g
                gap = (before-weight*losses[use, 1])[a].sum()
                print(g, (a & observed).sum(), f"{gap:+.10f}", f"{delta[a & observed].sum():.10f}")
            print("loss_survives_observed_oracle", delta[observed].sum() < deficit)
        fixed_swap = np.where(observed, after, before).sum()
        print("all_observed_swapped_fixed_mse", f"{fixed_swap:.10f}")
        corrected = score.score(rows, substituted)
        assert np.array_equal(use, np.isfinite(corrected[2]).all(axis=1))
        assert original[3].keys() == corrected[3].keys()
        replay = score.average(corrected)
        assert np.max(abs(replay[:2]-main[:2])) < 1e-10
        score.line("refit", replay)


if __name__ == "__main__":
    assert __debug__
    report(*sys.argv[1:])
